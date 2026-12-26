from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("info/", views.info, name="info"),
    path("exemplu/", views.afis_template, name="exemplu"),  
    path("log/" ,views.log, name="log"),
    path("despre/", views.view_despre, name="despre" ),
    path("produse/", views.afis_produse, name="produse" ),
    path("cos/", views.view_in_lucru, name="cos" ),
    path("contact/", views.contact_view, name="contact"),
    path("servicii/", views.view_in_lucru, name="servicii"),
    path("colectii/", views.view_in_lucru, name="colectii"),
    path("produse/<int:id_produs>/", views.detalii_produs, name="detalii_produs" ),
    path("categorii/<str:nume_categorie>/", views.afis_produse, name="categorii"),
    path("mesaj_trimis/" ,views.afis_succes, name="mesaj_trimis"),
    path('inregistrare/', views.afis_inregistrare , name='inregistrare'),
    path('login/', views.afis_login, name='login'),
    path('logout/', views.afis_logut, name='logout'),
    path('profil/', views.afis_profil, name='profil'),
    path('profil/schimbare-parola/', views.schimbare_parola, name='schimbare_parola'),
    path('confirma_mail/<str:cod>/', views.confirma_mail, name='confirma_mail'),
    path('interzis/', views.test_403, name='interzis'),
    path('promotii/', views.adauga_oferta, name='promotii'),
    path('adauga_produs/', views.adauga_produs, name='adauga_produs'),
]