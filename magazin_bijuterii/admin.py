from django.contrib import admin
from .models import Categorie,Brand, Material, Furnizor, Oferta, Produs, Utilizator

class CategorieAdmin(admin.ModelAdmin):
    search_fields = ('nume','descriere')

class BrandAdmin(admin.ModelAdmin):
    search_fields = ('nume', 'tara_origine')

class MaterialAdmin(admin.ModelAdmin):
    search_fields = ('nume','tip')

class FurnizorAdmin(admin.ModelAdmin):
    search_fields = ('nume',)


admin.site.register(Categorie, CategorieAdmin)
admin.site.register(Brand, BrandAdmin)
admin.site.register(Material, MaterialAdmin)
admin.site.register(Furnizor, FurnizorAdmin)



class ProdusAdmin(admin.ModelAdmin):
    list_display = ('nume', 'pret', 'stoc')
    search_fields = ('nume', 'descriere')
    ordering=('pret',)
    readonly_fields = ('data_adaugare',)
    
    list_filter=('categorie', 'brand') 
    list_per_page= 5 
    
    fieldsets = (
        ('Informatii de Baza', {
            'fields' : ('nume', 'pret', 'stoc', 'categorie' ,'brand', 'furnizor')
        }), 
        ('Detalii Suplimentare', {
            'classes' : ('collapse',),
            'fields' : ('descriere', 'marime', 'oferta', 'materiale','imagine','data_adaugare' )
        })
    )

admin.site.register(Produs, ProdusAdmin)

from django.contrib import admin
from .models import Vizualizare, Oferta # Asigura-te ca ai importat modelele

# 1. Configurare pentru VIZUALIZARI (Esențial pentru testare)
class VizualizareAdmin(admin.ModelAdmin):
    # Ce coloane sa apara in tabel
    list_display = ('user', 'produs', 'data_vizualizarii')
    
    # Filtre in dreapta (foarte util ca sa filtrezi dupa User si sa numeri intrarile)
    list_filter = ('user', 'produs')
    
    # Bara de cautare (dupa username sau nume produs)
    search_fields = ('user__username', 'produs__nume')

admin.site.register(Vizualizare, VizualizareAdmin)


# 2. Configurare pentru OFERTA (Optional, dar util)
class OfertaAdmin(admin.ModelAdmin):
    list_display = ('nume', 'subiect', 'data_crearii')

admin.site.register(Oferta, OfertaAdmin)

from django.contrib.auth.admin import UserAdmin

class UtilizatorAdmin(UserAdmin):
    model = Utilizator
    
    # Aici definim ce campuri apar in formularul de editare din Admin
    # 'fieldsets' controleaza sectiunile din pagina utilizatorului
    fieldsets = UserAdmin.fieldsets + (
        ('Informații Suplimentare', {
            'fields': ('telefon', 'tara', 'judet', 'strada', 'cod_postal'),
        }),
    )
    
admin.site.register(Utilizator, UtilizatorAdmin)

admin.site.site_header = "Administrare SoniGems "
admin.site.site_title = "SoniGems Admin Portal "
admin.site.index_title = "Bun venit în panoul de administrare SoniGems"