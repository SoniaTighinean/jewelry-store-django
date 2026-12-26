import re
from django import forms
from django.conf import settings
from django.shortcuts import render, redirect
from django.http import HttpResponse
from urllib.parse import urlparse, parse_qs
from datetime import datetime, date, timedelta, timezone
import locale
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import IncercareLogare, Produs, Categorie , Utilizator, Vizualizare
from django.shortcuts import get_object_or_404
from django.contrib import messages
import os 
import json
import time
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from .forms import InregistrareForm, LoginForm, OfertaForm, ProdusForm

import secrets
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import mail_admins
from django.conf import settings
from django.core.mail import send_mass_mail
from django.db.models import Count
from django.http import HttpResponseForbidden


try:
    locale.setlocale(locale.LC_TIME, 'ro_RO.UTF-8')
except Exception:
    try:
        locale.setlocale(locale.LC_TIME, 'Romanian_Romania.1250')
    except Exception:
        pass

istoric_accesari=[]
accesare_log=0
accesare_info=0
accesare_index=0

def get_ip(request):
    req_headers = request.META
    str_lista_ip = request.META.get('HTTP_X_FORWARDED_FOR')
    if str_lista_ip:
        return str_lista_ip.split(',')[-1].strip()
    else:
        return request.META.get('REMOTE_ADDR')
    
class Accesare :
    nr_accesari=0

    def __init__(self,ip_client, url, data):
        self.ip_client= ip_client
        self.url= url
        self.data_stocata= data
        Accesare.nr_accesari+=1
        self.id = Accesare.nr_accesari
        
    def lista_parametri(self):
        url_parsat=urlparse(self.url)
        query_string= url_parsat.query
        
        rezultat=[]
        
        if query_string:
            perechi=query_string.split('&')
            for pereche in perechi:
                if '=' in pereche:
                    parti = pereche.split('=',1)
                    nume = parti[0]
                    valoare = parti[1]
                    rezultat.append((nume,valoare))
                else :
                    nume = pereche
                    rezultat.append((nume,None))
        
        return rezultat
    
    def url(self):
        return self.url
    
    def data(self, string_format=None):
        if string_format:
            return self.data_stocata.strftime(string_format)
        return self.data_stocata 
    
    def pagina(self) :
        url_parsat=urlparse(self.url)
        return url_parsat.path

def index(request):
    global accesare_index
    ip_client_cerut= get_ip(request)
    url_cerut=request.build_absolute_uri()
    data_curenta=datetime.now()
    
    messages.debug(request, f"Pagina Index accesată de IP: {ip_client_cerut} la {data_curenta}")
    
    accesare_noua = Accesare(ip_client=ip_client_cerut, url = url_cerut , data = data_curenta)
    
    istoric_accesari.append(accesare_noua)
    accesare_index+=1
    return render(request, 'magazin_bijuterii/index.html', {
        'user_ip' : ip_client_cerut 
    })


def afis_data(tip_data):
    acum= datetime.datetime.now()
    if tip_data == "zi":
        return acum.strftime("%A, %d %B %Y")

    elif tip_data == "timp":
        return acum.strftime("%H:%M:%S")
    
    return acum.strftime("%A, %d %B %Y, %H:%M:%S")
    
    
def info(request):
    if not request.user.groups.filter(name='Administratori_site').exists():
        return view_403(
            request,
            titlu="Acces Respins",
            mesaj_personalizat="Doar membrii grupului Administratori_site au acces aici."
        )
    global accesare_info
    ip_client_cerut= get_ip(request)
    url_cerut=request.build_absolute_uri()
    data_curenta=datetime.now()
    
    accesare_noua = Accesare(ip_client=ip_client_cerut, url = url_cerut , data = data_curenta)
    
    istoric_accesari.append(accesare_noua)
    accesare_info+=1
    data_param =request.GET.get("data")
    data_html=None
    if data_param is not None:
        data_html=afis_data(data_param)

    lista_param=accesare_noua.lista_parametri()
    nr_param=len(lista_param)

    return render(request,"magazin_bijuterii/info.html", {
        'data_html' : data_html ,
        'nr_parametri' : nr_param,
        'lista_parametri' : lista_param,
        'user_ip' : ip_client_cerut
    })

def afis_template(request):
    return render(request,"magazin_bijuterii/exemplu.html",
        {
            "titlu_tab":"Titlu fereastra",
            "titlu_articol":"Titlu afisat",
            "continut_articol":"Continut text"
        }
    )

def log(request):
    if not request.user.groups.filter(name='Administratori_site').exists():
        return view_403(
            request,
            titlu="Acces Respins",
            mesaj_personalizat="Accesul la log-uri este strict interzis userilor normali."
        )
    global accesare_log
    ip_client_cerut= get_ip(request)
    url_cerut=request.build_absolute_uri()
    data_curenta=datetime.now()
    
    accesare_noua = Accesare(ip_client=ip_client_cerut, url = url_cerut , data = data_curenta)
    
    istoric_accesari.append(accesare_noua)
    accesare_log+=1
    
    nr_ultimele= request.GET.get('ultimele')
    param_id=request.GET.getlist('iduri')
    param_tabel=request.GET.get('tabel',"")
    k=len(istoric_accesari)
    lista = istoric_accesari[:]
    eroare=""
    
    if nr_ultimele:
        try:
            n= int(nr_ultimele)
            if n > k :
                eroare=f" Exista doar {k} accesari fata de {n} accesari cerute"
            elif n> 0 :
                lista=istoric_accesari[-n:]
                
        except ValueError:
                eroare="Paramentrul trebuie sa fie un numar"
    elif param_id:
        iduri_cerute=[]
        for parametru in param_id:
            id_strs=parametru.split(',')
            for id_str in id_strs:
                try:
                    id_str=int(id_str.strip())
                    iduri_cerute.append(id_str)
                except ValueError:
                    pass
                    
        if  request.GET.get('dubluri') !='true':
            lista_fara_dubluri=[]
            for id in iduri_cerute:
                if id not in lista_fara_dubluri:
                    lista_fara_dubluri.append(id)
            iduri_cerute=lista_fara_dubluri
        
        lista_filtrata=[]
        for id in iduri_cerute:
            for accesare in istoric_accesari:
                if id==accesare.id:
                    lista_filtrata.append(accesare)
                    break
                
        lista=lista_filtrata

        
    param_accesari=request.GET.get('accesari')

    col_posibile = {
        'id': 'ID', 
        'ip': 'IP Client', 
        'url': 'URL', 
        'data': 'Data'
    }
    col_alese=[]
    if param_tabel=='tot':
        col_alese=['id', 'ip', 'url', 'data']
    else:
        for col in param_tabel.split(','):
            col=col.strip()
            if col in col_posibile:
                col_alese.append(col)

    coloane_tabel = []
    for col in col_alese:
        coloane_tabel.append((col, col_posibile[col]))
        
    accesare_pagini = {
        "Pagina index" : accesare_index,
        "Pagina info" : accesare_info,
        "Pagina log" : accesare_log
    }     
    accesari_max= max(accesare_pagini.values())
    accesari_min = min(accesare_pagini.values())
    
    cele_mai_accesate_pagini=[nume for nume,nr in accesare_pagini.items() if nr == accesari_max]
    cele_mai_putin_accesate_pagini=[nume for nume,nr in accesare_pagini.items() if nr == accesari_min]

    return render(request, "magazin_bijuterii/log.html", {
        'eroare' : eroare ,
        'param_accesari' : param_accesari,
        'lista' : lista,
        'param_tabel' : param_tabel,
        'coloane_tabel': coloane_tabel,
        'col_alese' : col_alese,
        'col_posibile' : col_posibile,
        'pagini_max' : cele_mai_accesate_pagini,
        'pagini_min' : cele_mai_putin_accesate_pagini,
        'k' : k,
        'user_ip' : ip_client_cerut
    })

def view_despre(request):
    ip_client_cerut= get_ip(request)
    return render(request,"magazin_bijuterii/despre.html", {
        'user_ip' : ip_client_cerut
        })
    
def view_in_lucru(request):
    ip_client_cerut= get_ip(request)
    return render(request,"magazin_bijuterii/in_lucru.html", {
        'user_ip' : ip_client_cerut
        })
    
from .forms import ProdusFilterForm
    
def afis_produse(request, nume_categorie=None):
    nrPagina=request.GET.get("pagina",1)
    categoria=None
    produse=Produs.objects.all()
    
    if nume_categorie:
        categoria=get_object_or_404(Categorie,nume=nume_categorie)
        produse=produse.filter(categorie=categoria)
    
    valori_initiale={'nr_produse' : 5}
    if categoria :
        valori_initiale['categorie']= categoria
        
    form=ProdusFilterForm(request.GET, initial=valori_initiale)   
    
    if categoria:
        form.fields['categorie'].widget=forms.HiddenInput() 
        form.fields['categorie'].required=False 
    
    nr_produse_pagina=5
    mesajEroare=None
    if form.is_valid():
        pret_minim = form.cleaned_data.get('pret_min')
        pret_maxim = form.cleaned_data.get('pret_max')
        nume = form.cleaned_data.get('nume')
        categorie_form = form.cleaned_data.get('categorie')
        nr_selectat = form.cleaned_data.get('nr_produse')
        data_inreg = form.cleaned_data.get('data_inregistrare')
        
        if categoria and categorie_form and categorie_form != categoria:
            mesajEroare="Tentativa de modificare a categoriei detectata!"
            produse=Produs.objects.none()
            
        if pret_minim is not None:
            produse=produse.filter(pret__gte=pret_minim)
        if pret_maxim is not None:
            produse=produse.filter(pret__lte=pret_maxim)
        if nume:
            produse=produse.filter(nume__icontains=nume)
        
        if categorie_form is not None and categoria is None:
            produse=produse.filter(categorie=categorie_form)
        if nr_selectat:
            nr_produse_pagina=nr_selectat
        if data_inreg:
            produse = produse.filter(data_adaugare__gte=data_inreg)
                
        if 'nr_produse' in form.changed_data:
            messages.info(request, "Atentie: Deoarece ați modificat paginarea, este posibil să fi sărit peste produse sau să le vedeți dublate.")
    else:
        produse=Produs.objects.none()
    
    if not produse.exists() and mesajEroare is None:
        messages.warning(request, "Nu au fost găsite produse conform filtrelor selectate. Încearcă alte criterii.")       
    sortare=request.GET.get('sort')
    if sortare == 'a':
        produse=produse.order_by('pret')
    elif sortare == 'd':
        produse=produse.order_by('-pret')
    
    paginator=Paginator(produse,nr_produse_pagina)

    try:
        obPagina=paginator.page(nrPagina)
    except PageNotAnInteger:
        obPagina=paginator.page(1)
    except EmptyPage:
        obPagina=None
        mesajEroare="Nu mai sunt produse"   

        
    return render(request, "magazin_bijuterii/produse.html",
        {
            'produse': produse,
            'nr_produse' : produse.count(),
            'pagina': obPagina, 
            'eroare': mesajEroare,
            'categoria' : categoria,
            'form': form
        }
    )
    
def detalii_produs(request, id_produs):
    produs=get_object_or_404(Produs, pk=id_produs)
    if request.user.is_authenticated:
        Vizualizare.objects.create(user=request.user, produs=produs)
        N=5
        vizualizari=Vizualizare.objects.filter(user=request.user).order_by('data_vizualizarii')
        if vizualizari.count() > N :
            numar_de_sters=vizualizari.count()-N
            id_de_sters=vizualizari[:numar_de_sters].values_list("id", flat=True)
            Vizualizare.objects.filter(id__in=id_de_sters).delete()
    return render(request, 'magazin_bijuterii/detalii_produs.html',
        {
            'produs': produs
        })

    
from django.shortcuts import render, redirect
from .forms import ContactForm

def procesare_varsta(data_nasterii):
    azi=date.today()
    varsta_ani= azi.year - data_nasterii.year - ((azi.month , azi.day) < (data_nasterii.month, data_nasterii.day))
    if data_nasterii.month < azi.month:
        varsta_luni=azi.month - data_nasterii.month  - (azi.day < data_nasterii.day)
    elif data_nasterii.month > azi.month : 
        varsta_luni= 12 - data_nasterii.month + azi.month - (azi.day < data_nasterii.day)
    else : 
        if data_nasterii.day <= azi.day :
            varsta_luni=0
        elif data_nasterii.day > azi.day: 
            varsta_luni=11
    return f" {varsta_ani} ani si {varsta_luni} luni"

def procesare_mesaj(text):
    if text:
        text=text.replace('\n',' ').replace('\r',' ')
        text=re.sub(r'\s+', ' ',text )
        
    return text
    
def majuscule(text):
    if not text:
        return ""
    lista=list(text)
    ok=True
    for i in range(len(lista)):
        c=lista[i]
        
        if c in ('.','?','!'):
            ok=True
            
        if ok and c.isalpha():
            lista[i]=c.upper()
            ok=False
            
    return "".join(lista)
    
def det_urgent(tip_mesaj, zile_asteptare):
    limite = {
        'review' : 4,
        'cerere' : 4,
        'intrebare': 2
    }
    if tip_mesaj in limite:
        if zile_asteptare==limite[tip_mesaj]:
            return True
    return False 

def contact_view(request):
    if request.method == 'POST':
        messages.debug(request, f"Date contact primite (POST): {request.POST}")
        form = ContactForm(request.POST)
        if form.is_valid():  
            data=form.cleaned_data
            mesaj = data['mesaj']
            mesaj_prelucrat=procesare_mesaj(mesaj)
            mesaj_final=majuscule(mesaj_prelucrat)
            data_nasterii=data['data_nasterii']
            varsta_formatata=procesare_varsta(data_nasterii)
            e_urget=det_urgent(data['tip_mesaj'],data['min_zile_asteptare'])
            
            ip_client=get_ip(request)
            acum=datetime.now()
            
            date_de_salvat = {
                'nume' : data['nume'],
                'prenume' : data['prenume'],
                'CNP': data['CNP'],
                'data_nasterii' : varsta_formatata,
                'email' : data['email'],
                'tip_mesaj': data['tip_mesaj'],
                'subiect': data['subiect'],
                'minim_zile_asteptare': data['min_zile_asteptare'],
                'mesaj': mesaj_final,
                'urgent' : e_urget,
                'IP' : ip_client,
                'ora_primirii': acum.strftime("%d.%m.%Y %H:%M:%S")
            } 
            
            timestamp=int(time.time())
            nume_fisier = f"mesaj_{timestamp}"
            
            if e_urget :
                nume_fisier+="_urgent"
                
            nume_fisier+=".json"
            
            folder_mesaje=os.path.join(os.path.dirname(__file__),'Mesaje')
            
            if not os.path.exists(folder_mesaje):
                os.makedirs(folder_mesaje)
                
            cale_completa=os.path.join(folder_mesaje, nume_fisier)
            
            with open(cale_completa, 'w') as f:
                json.dump(date_de_salvat, f , indent=4)
                
            return redirect('mesaj_trimis')

    else:
        form = ContactForm()
    return render(request, 'magazin_bijuterii/contact.html', {'form': form})


def adauga_produs(request):
    if not request.user.has_perm('magazin_bijuterii.add_produs'):
        return view_403(
            request, 
            titlu="Eroare adaugare produse", 
            mesaj_personalizat="Nu ai voie să adaugi bijuterii" 
        )
        
    if request.method=='POST':
        form = ProdusForm(request.POST, request.FILES)
        if form.is_valid():
            produs=form.save(commit=False)
            
            pret_achizitie = form.cleaned_data['pret_achizitie']
            adaos = form.cleaned_data['adaos_comercial']
            produs.pret = pret_achizitie * (1 + adaos / 100)
            produs.save()
            
            messages.success(request, f"Produsul {produs.nume} a fost adăugat! Preț calculat: {produs.pret} RON")
            return redirect('index')
    else:
        form = ProdusForm()
    return render(request, 'magazin_bijuterii/adauga_produs.html', {'form': form})
def confirma_mail(request, cod): 
    try:
        user=Utilizator.objects.get(cod=cod) 
        if not user.email_confirmat:
            user.email_confirmat=True 
            user.save() 
            messages.success(request, "Email confiramt cu succes!")
        else :
            messages.info(request, "Contul e deja confirmat. ")
    except Utilizator.DoesNotExist:
        messages.error(request, "Link invalid")
        
    return redirect('login')
    
def afis_succes(request):
    return render(request, 'magazin_bijuterii/mesaj_trimis.html')

def afis_inregistrare(request):
    if request.method=='POST': 
        form=InregistrareForm(request.POST) 
        if form.is_valid():
            user=form.save(commit=False) 
            user.cod=secrets.token_hex(20)
            user.email_confirmat = False
            user.save()
            
            try:
                link = f"http://127.0.0.1:8000/magazin_bijuterii/confirma_mail/{user.cod}/"
                
                context={
                    'nume' : user.last_name ,
                    'prenume' : user.first_name,
                    'username': user.username, 
                    'link' : link
                }
                
                html_content=render_to_string("magazin_bijuterii/email_confirmare.html", context)
                text_content= strip_tags(html_content)
    
                msg=EmailMultiAlternatives(
                    subject="Bun venit! Confirma contul",
                    body=text_content,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[user.email]
                )
                msg.attach_alternative(html_content, "text/html") 
                msg.send()
                messages.success(request, f"Cont creat! Verfica email {user.email} pentru confirmare")
            except Exception as e :
                subiect_err = "Eroare la inregistrare"
                mail_admins(
                    subject=subiect_err,
                    message=f"Eroare :{str(e)}",
                    html_message=f"<h1> {subiect_err} </h1> <p style='backround_color:red ; color:white'>Eroare :{str(e)}</p>"
                )
                messages.error(request, f"Eroare : {e}")
                
            return redirect('login')
    else : 
        form = InregistrareForm()
    return render(request, 'magazin_bijuterii/inregistrare.html', { 'form' : form })


def afis_login(request):
    if request.method == 'POST':
        form = LoginForm ( data= request.POST, request=request) 
        ip_curent=get_ip(request)
        username_incercat=request.POST.get('username')
        
        if form.is_valid(): 
            user=form.get_user() 
            if user.email_confirmat == False :
                messages.error(request, "Eroare: Trebuie să confirmi adresa de email înainte de logare!")
                return render(request, 'magazin_bijuterii/login.html', {'form': form})
            
            IncercareLogare.objects.filter(ip=ip_curent).delete()
            
            login(request, user) 
            
            
            request.session['date_profil']= {
                'nume': user.last_name,
                'prenume': user.first_name,
                'email': user.email,
                'telefon': str(user.telefon),
                'tara': str(user.tara),
                'judet': str(user.judet),
                'strada': str(user.strada),
                'cod_postal': str(user.cod_postal)
            }
            
            if form.cleaned_data.get('remember_me'):
                request.session.set_expiry(86400)
            else:
                request.session.set_expiry(0)
            return redirect('profil')
        else:
            IncercareLogare.objects.create(ip=ip_curent, username=username_incercat)
            doua_min = timezone.now() - timedelta(minutes=2)
            count = IncercareLogare(ip=ip_curent, timestamp__gte=doua_min).count()
            
            if count >= 3:
                subiect_sus="Logari suspecte"
                mesaj_sus = f"Userul {username_incercat} a gresit parola de {count} ori in 2 minute de pe IP {ip_curent}."
                
                mail_admins(
                    subject=subiect_sus,
                    message=mesaj_sus,
                    html_message=f"<h1 style='color:red'>{subiect_sus}</h1><p>Username: {username_incercat}<br>IP: {ip_curent}<br>Nr. incercari: {count}</p>"
                )
                messages.error("Prea multe incercari ! Administratorii au fost notificati")
            else :
                messages.error("User sau parola gresita")
    else: 
        form = LoginForm()
    return render(request, 'magazin_bijuterii/login.html', {'form' : form })

def afis_logut(request):
    logout(request)
    messages.info(request, "Te ai delogat!")
    return redirect('login')

@login_required
def afis_profil(request):
    return render(request, 'magazin_bijuterii/profil.html')

@login_required
def schimbare_parola(request):
    if request.method == 'POST':
        form=PasswordChangeForm(request.user, request.POST) 
        if form.is_valid():
            user=form.save()
            update_session_auth_hash (request, user)
            messages.success(request, "Parola schimbata cu succes!")
        return redirect('profil')
    else : 
        form = PasswordChangeForm(request.user)
    return render(request, 'magazin_bijuterii/schimbare_parola.html', {'form': form})


def adauga_oferta(request):
    if request.method == 'POST':
        form = OfertaForm(request.POST)
        if form.is_valid():
            oferta=form.save()
            categorii_alese=form.cleaned_data['categorii']
            
            mesaje_de_trimis=[]
            k=3
            
            for cat in categorii_alese:
                useri_target= Utilizator.objects.filter(vizualizare__produs__categorie__nume=cat).annotate(nr_viz=Count('vizualizare')).filter(nr_viz__gte=k).distinct()
                emailuri=[u.email for u in useri_target]
                
                if emailuri:
                    context = {
                        'subiect': oferta.subiect,
                        'reducere': oferta.procent_reducere,
                        'data_expirare': oferta.data_final,
                        'mesaj': oferta.mesaj
                    }

                    nume_fisier = f"emails/promotie_{cat}.txt"
                    
                    try:
                        continut_mail = render_to_string(nume_fisier, context)
                        
                        mesaje_de_trimis.append((
                            oferta.subiect,    
                            continut_mail,    
                            'admin@site.com',  
                            emailuri           
                        ))
                    except Exception as e:
                        print(f"Eroare la template-ul {nume_fisier}: {e}")
                    
                    if mesaje_de_trimis:
                        send_mass_mail(tuple(mesaje_de_trimis), fail_silently=False)
                        messages.success(request, f"Ofertele au fost trimise cu succes pentru {len(mesaje_de_trimis)} categorii!")
                    else:
                        messages.warning(request, "Oferta s-a salvat, dar niciun utilizator nu are minim 3 vizualizări în categoriile alese.")
                        
                    return redirect('index')
    else:
        form=OfertaForm()
        
    return render(request, 'magazin_bijuterii/promotii.html', {'form' : form})

def view_403(request, titlu="", mesaj_personalizat=""):
    nr_accesari=request.session.get('cnt_403',0)+1
    request.session['cnt_403']= nr_accesari
    
    atentionare= False
    if nr_accesari > settings.N_MAX_403:
        atentionare=True
    
    context = {
        'titlu': titlu,
        'mesaj_personalizat': mesaj_personalizat,
        'nr_accesari': nr_accesari,
        'atentionare': atentionare,
        'n_max': settings.N_MAX_403
    }
    
    return render(request, 'magazin_bijuterii/403.html', context, status=403) 

def test_403(request):
    return view_403(request, titlu="Test Interzis", mesaj_personalizat="Aceasta este o pagina de test pentru eroarea 403.")