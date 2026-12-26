from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
import re

def valid_telefon(value):
    if not re.match(r'^07\d{8}$',value):
        raise ValidationError('Numărul de telefon trebuie să înceapă cu 07 și să aibă exact 10 cifre.')

def valid_fara_cifre(value):
    if any(char.isdigit() for char in value):
        raise ValidationError('Acest câmp nu poate conține cifre.')

def valid_cod(value):
    if not re.match(r'^\d{6}$', value):
        raise ValidationError('Codul poștal trebuie să fie format din exact 6 cifre.')

class Utilizator(AbstractUser):
    telefon = models.CharField(max_length=10, validators=[valid_telefon], help_text="Format: 07xxxxxxxx",blank=True, null=True)
    tara = models.CharField(max_length=50, validators=[valid_fara_cifre],blank=True, null=True)
    judet = models.CharField(max_length=50, validators=[valid_fara_cifre],blank=True, null=True)
    strada = models.CharField(max_length=100, blank=True, null=True)
    cod_postal = models.CharField(max_length=6, validators=[valid_cod],blank=True, null=True)
    cod = models.CharField(max_length=100,null= True, blank=True)
    email_confirmat=models.BooleanField(null=False, default=False )
    
    def __str__(self):
        return self.username
    
class Categorie(models.Model):
    nume=models.CharField(max_length=100, unique=True)
    descriere=models.CharField(max_length=100, null=True, blank=True)
    icon=models.CharField(max_length=100, default='fa-solid fa-gem')
    def __str__(self):
        return self.nume
    
class Brand(models.Model):
    nume=models.CharField(max_length=100, unique=True)
    tara_origine=models.CharField(max_length=100)
    website=models.URLField(max_length=100)
    
    def __str__(self):
        return self.nume
    
TIPURI_MATERIALE = [
    ('M', 'Metal'),
    ('PP', 'Piatra Pretioasa'),
    ('PR', 'Piatra Semipretioasa'),
    ('A', 'Altele'),
]
class Material(models.Model):
    nume=models.CharField(max_length=100)
    tip=models.CharField(max_length=2, choices=TIPURI_MATERIALE)
    culoare=models.CharField(max_length=100)
    disponibil=models.BooleanField(default=False)
    
    def __str__(self):
        return self.nume
    
class Furnizor(models.Model):
    nume=models.CharField(max_length=100)
    email=models.EmailField(max_length=100)
    telefon=models.CharField(max_length=100)
    adresa=models.CharField(max_length=100, null=True, blank=True)
    
    def __str__(self):
        return self.nume
    
class Oferta(models.Model):
    nume=models.CharField(max_length=100)
    procent_reducere=models.IntegerField()
    data_inceput=models.DateTimeField()
    data_final=models.DateTimeField()
    data_crearii = models.DateTimeField(auto_now_add=True)
    
    subiect = models.CharField(max_length=100, default="Oferta Generica", help_text="Subiectul email-ului") 
    mesaj = models.TextField(default="Aceasta este o oferta veche.",help_text="Mesajul email-ului") 
    def __str__(self):
        return self.nume
    
class Produs(models.Model):
    nume=models.CharField(max_length=100)
    pret=models.DecimalField(max_digits=10, decimal_places=2)
    stoc=models.IntegerField()
    marime=models.CharField(max_length=10, blank=True)
    descriere=models.TextField(blank=True)
    
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE)
    furnizor = models.ForeignKey(Furnizor, on_delete=models.CASCADE)
    oferta = models.ForeignKey(Oferta, on_delete=models.SET_NULL, null=True, blank=True)
    materiale = models.ManyToManyField(Material, blank=True)
    imagine = models.ImageField(upload_to='produse/', null=True, blank=True)
    data_adaugare = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.nume} - {self.pret} RON - {self.categorie}"
    

class IncercareLogare(models.Model):
    ip=models.GenericIPAddressField() 
    username=models.CharField(max_length=100) 
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self): 
        
        return f"{self.ip} - {self.username} - {self.timestamp}"
    
class Vizualizare(models.Model):
    user = models.ForeignKey(Utilizator, on_delete=models.CASCADE)
    produs = models.ForeignKey(Produs, on_delete=models.CASCADE)
    data_vizualizarii = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.produs.nume}"
    
    
