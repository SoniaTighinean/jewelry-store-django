from django import forms
from .models import Categorie, Produs, Oferta
from datetime import datetime, date
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Utilizator
from django.core.mail import mail_admins
from django.forms import SelectDateWidget

class ProdusFilterForm(forms.Form):
    nume=forms.CharField(required=False, label="Nume Produs")
    pret_min=forms.DecimalField(required=False, label="Pret Minim")
    pret_max=forms.DecimalField(required=False, label="Pret Maxim")
    categorie=forms.ModelChoiceField(required=False, label="Categorie", queryset=Categorie.objects.all())
    nr_produse=forms.IntegerField(required=False, label="Numar Produse Pagina", initial=5)
    data_inregistrare=forms.DateField(required=False, widget=forms.DateInput(attrs={'type' : 'date'}), label="Data inregistrare (dupa)")
    
    def clean(self):
        cleaned_data=super().clean() 
        pret_min = self.cleaned_data.get('pret_min') 
        pret_max=self.cleaned_data.get('pret_max') 
        if  pret_min is not None and pret_max is not None and pret_min > pret_max:
            raise forms.ValidationError("Pretul minim e mai mare ca pretul maxim")
        if (pret_min is not None and pret_min<0) or (pret_max is not None and pret_max<0) :
            raise forms.ValidationError("Pretul nu poate fi negativ")
    
        return cleaned_data
    
    def clean_nume(self):
        nume=self.cleaned_data.get('nume')
        if nume and not nume.replace(' ','').isalpha():
            raise ValidationError("Numele poate contine doar litere!")
        return nume
    
    def clean_nr_produse(self):
        nr=self.cleaned_data.get('nr_produse')
        if nr and nr> 50:
            raise ValidationError("Nu poti afisa mai mult de 50 de produse ")
        return nr

def valid_fara_link(text):
    if text:
        cuvinte=text.split()
        for cuvant in cuvinte:
            if "http://" in cuvant or "https://" in cuvant:
                raise ValidationError("Mesajul nu poate contine linkuri")
            
def valid_text(text):
    if text:
        for c in text:
            if not(c in [' ','-'] or c.isalpha()):
                raise ValidationError("textul e format doar din spatii, cratima si litere")
        if text[0].islower():
            raise ValidationError("Textul trebuie sa inceapa cu litera mare.")

def valid_nume(text):
    if text :
        for i in range(1,len(text)-1):
            if text[i] in (' ','-'):
                if text[i+1].islower():
                    raise ValidationError("Dupa spatiu sau cratima aveti litera mare")

def valid_varsta(data):
    if data:
        azi = date.today()
        varsta = azi.year - data.year - ((azi.month, azi.day) < (data.month, data.day))
        
        if varsta < 18 :
            raise ValidationError("Trebuie sa fie major.")      


class ContactForm(forms.Form):
    optiuni_mesaj=[('neselectat','neselectat'), ('reclamatie','reclamatie'), ('intrebare','intrebare'),('review','review'),('cerere','cerere'),('programare','programare')]   
    nume = forms.CharField(max_length=10, label='Nume', required=True,validators=[valid_text,valid_nume])
    prenume=forms.CharField(max_length=10, label='Prenume', required=False,validators=[valid_text,valid_nume])
    CNP=forms.CharField(min_length=13,max_length=13,label='CNP',required=False)
    data_nasterii=forms.DateField(widget=forms.DateInput(attrs={'type':'date'}),label='Data Nasterii',required=True, validators=[valid_varsta])
    email = forms.EmailField(label='Email', required=True)
    confirmare_email=forms.EmailField(label='Confirmare Email', required=True)
    tip_mesaj=forms.ChoiceField(label='Tip mesaj',choices=optiuni_mesaj,initial='neselectat', required=True)
    subiect=forms.CharField(max_length=100,label='Subiect',required=True,validators=[valid_fara_link,valid_text])
    min_zile_asteptare=forms.IntegerField(label='Minim zile asteptare', required=True, help_text="Pentru review-uri/cereri minimul de zile de asteptare trebuie setat de la 4 incolo iar pentru cereri/intrebari de la 2 incolo. Maximul e 30.")
    mesaj = forms.CharField(widget=forms.Textarea, label='Mesaj si Semnatura', required=True,validators=[valid_fara_link])


    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        confirm_email = cleaned_data.get("confirmare_email")
        if email and confirm_email and email != confirm_email:
            raise forms.ValidationError("Adresele de email nu coincid.")
        tip_mesaj=cleaned_data.get("tip_mesaj")
        min_zile_asteptare=cleaned_data.get("min_zile_asteptare")
        if  min_zile_asteptare is not None and (tip_mesaj=='review' or tip_mesaj=='cerere') and min_zile_asteptare < 4 :
            raise forms.ValidationError("minimul de zile de asteptare trebuie setat de la 4 incolo")
        if  min_zile_asteptare is not None and (tip_mesaj=='intrebare' or tip_mesaj=='cerere') and min_zile_asteptare < 2 :
            raise forms.ValidationError(" minimul de zile de asteptare trebuie setat de la 2 incolo")
        if  min_zile_asteptare is not None and min_zile_asteptare >30:
            raise forms.ValidationError("Maximul e 30")
        
        mesaj=cleaned_data.get('mesaj')
        nume=cleaned_data.get('nume')
        if mesaj and nume:
            if not mesaj.endswith(nume):
                raise forms.ValidationError("La final trebuie semnatura")
            
        CNP = cleaned_data.get('CNP')
        data_nasterii = cleaned_data.get('data_nasterii')
        if CNP and data_nasterii:
            if CNP[0] in ('1','2'):
                an_cnp=1900
            else :
                an_cnp=2000
                
            try:
                an_cnp=an_cnp + int(CNP[1:3])
                luna_cnp=int(CNP[3:5])
                zi_cnp=int(CNP[5:7])
                if an_cnp != data_nasterii.year or luna_cnp!=data_nasterii.month or zi_cnp!=data_nasterii.day:
                    raise forms.ValidationError("Data nastrii nu corespunde CNP ului")
            except ValueError:
                pass
            
        
        return cleaned_data
    
    def clean_mesaj(self):
        mesaj=self.cleaned_data.get("mesaj")
        if mesaj:
            lista=mesaj.split()
            nr_cuvinte=len(lista)
            if nr_cuvinte<5 or nr_cuvinte>100:
                raise forms.ValidationError("Mesajul trebuie sa contina intre 5 si 100 cuvinte")
            for cuvant in lista:
                if len(cuvant)>15:
                    raise forms.ValidationError("Lungimea unui cuvant in mesaj nu depaseste 15 caractere")
        return mesaj
    def clean_CNP(self):
        CNP=self.cleaned_data.get("CNP")
        if CNP:
            if not CNP.isdigit() or len(CNP)!=13:
                raise forms.ValidationError(" CNP-ul trebuie sa contina 13 cifre.")
            data=CNP[1:7]
            if not CNP.startswith(('1','2','5','6')) :
                raise forms.ValidationError(" Invalid")
            
            if CNP[0] in ('1','2'):
                secol=19
            else:
                secol=20
            
            try:
                datetime.strptime(str(secol)+data, "%Y%m%d")
            except ValueError:
                raise forms.ValidationError("Data nașterii din CNP este invalidă.")
        return CNP
    
    def clean_email(self):
        email=self.cleaned_data.get("email")
        if email:
            if email.endswith(('guerillamail.com','yopmail.com')):
                raise forms.ValidationError("e-mailul nu este unul temporar")
        return email
    

class InregistrareForm(UserCreationForm):
    class Meta:
        model = Utilizator 
        fields = ['username', 'first_name', 'last_name', 'email', 'telefon', 'tara', 'judet', 'strada', 'cod_postal']
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        email = self.cleaned_data.get('email')
        
        if 'admin' in username.lower():
            subiect = "Cineva incearca sa ne preia site-ul"
            mesaj = f"Tentativa de inregistrare cu userul: {username}. Email declarat: {email}"
        
            mail_admins(
                subject=subiect,
                message=mesaj,
                html_message=f"<h1 style='color:red'>{subiect}</h1><p>{mesaj}</p>"
                )
            raise forms.ValidationError("Nu ai voie sa folosesti cuvantul admin in nume")
        return username

def valideaza_pozitiv(value):
    if value <= 0:
        raise ValidationError("Valoarea trebuie sa fie strict pozitiva!")

def valideaza_fara_simboluri(value):
    simboluri = ['@', '#', '$', '%']
    for s in simboluri:
        if s in value:
            raise ValidationError(f"Simbolul '{s}' nu este permis în nume.")

class ProdusForm(forms.ModelForm):
    pret_achizitie=forms.FloatField(label="Pret achizitie",help_text="Prețul cu care a fost cumpărat de la furnizor.",validators=[valideaza_pozitiv],error_messages={'invalid': 'Introduceți un număr valid.'})
    adaos_comercial=forms.IntegerField(label="Adaos Comercial",help_text="Procentul de profit.",min_value=0,error_messages={'min_value': 'Adaosul nu poate fi negativ.'})
    nume = forms.CharField(label="Nume ",validators=[valid_text, valideaza_fara_simboluri], error_messages={'required': 'Numele produsului este obligatoriu!'})

    class Meta:
        model=Produs
        fields = ['nume', 'descriere', 'categorie', 'imagine','stoc','brand','furnizor']
        
        labels = {
            'descriere': 'Descriere Detaliată a Bijuteriei',
            'imagine': 'Fotografie Produs'
        }
        
        help_texts = {
            'categorie': 'Selectați categoria din care face parte.',
            'imagine': 'Încărcați o imagine clară (jpg/png).'
        }
        
    def clean_adaos_comercial(self):
        adaos=self.cleaned_data.get('adaos_comercial')
        if adaos and adaos > 300:
            raise ValidationError("Adaosul comercial este prea mare! Maxim admis: 300%.")
        return adaos
    
    def clean_descriere(self):
        descriere = self.cleaned_data.get('descriere')
        if descriere:
            if len(descriere) < 10:
                raise ValidationError("Descrierea este prea scurtă (minim 10 caractere).")
            valid_fara_link(descriere)
        return descriere
    def clean_pret_achizitie(self):
        pret = self.cleaned_data.get('pret_achizitie')
        if pret and pret > 100000:
            raise ValidationError("Prețul de achiziție prea mare.")
        return pret
    
    def clean(self):
        cleaned_data=super().clean()
        pret_achizitie = cleaned_data.get("pret_achizitie")
        adaos = cleaned_data.get("adaos_comercial")
        descriere = cleaned_data.get("descriere")
        
        if pret_achizitie and adaos:
            pret_estimat = pret_achizitie * (1 + adaos / 100)
            
            if pret_estimat > 5000 and descriere and len(descriere) < 50:
                raise ValidationError("Eroare Globală: Pentru produse scumpe (peste 5000 RON), descrierea trebuie să aibă minim 50 de caractere.")
        
        return cleaned_data
        
        

class LoginForm(AuthenticationForm):
    remember_me= forms.BooleanField(required=False, label= "Pastreaza-ma logat o zi")        
    
class OfertaForm(forms.ModelForm):
    CATEGORII_CHOICES = [
        ('Seturi Bijuterii', 'Seturi Bijuterii'),
        ('Brățări', 'Brățări'),
        ('Coliere', 'Coliere'),
        ('Cercei', 'Cercei'),
        ('Inele', 'Inele')
    ]
    
    categorii=forms.MultipleChoiceField(choices=CATEGORII_CHOICES, widget=forms.CheckboxSelectMultiple, label="Alege categoriile vizate pentru mail")
    
    class Meta:
        model=Oferta 
        fields = ['nume', 'subiect', 'mesaj', 'procent_reducere', 'data_inceput', 'data_final']
        
        widgets = {
            'data_inceput': SelectDateWidget(),
            'data_final': SelectDateWidget(),
            'mesaj': forms.Textarea(attrs={'rows': 4}),
        }