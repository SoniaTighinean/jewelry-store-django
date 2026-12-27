from django.contrib.auth.models import Permission
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .models import Brand, Categorie, Furnizor, IncercareLogare, Produs, Utilizator, Vizualizare


class MagazinBijuteriiTests(TestCase):
    def setUp(self):
        self.cat_inele = Categorie.objects.create(nume="Inele", descriere="Inele elegante")
        self.cat_coliere = Categorie.objects.create(nume="Coliere", descriere="Coliere fine")
        self.brand = Brand.objects.create(
            nume="SoniBrand",
            tara_origine="Romania",
            website="https://example.com",
        )
        self.furnizor = Furnizor.objects.create(
            nume="Furnizor Test SRL",
            email="furnizor@example.com",
            telefon="0700000000",
            adresa="Str. Exemplu 1",
        )
        self.produs_inel_ieftin = Produs.objects.create(
            nume="Inel Argint",
            pret=150,
            stoc=10,
            categorie=self.cat_inele,
            brand=self.brand,
            furnizor=self.furnizor,
        )
        self.produs_inel_scump = Produs.objects.create(
            nume="Inel Aur",
            pret=900,
            stoc=5,
            categorie=self.cat_inele,
            brand=self.brand,
            furnizor=self.furnizor,
        )
        self.produs_colier = Produs.objects.create(
            nume="Colier Perle",
            pret=400,
            stoc=7,
            categorie=self.cat_coliere,
            brand=self.brand,
            furnizor=self.furnizor,
        )

    def test_inregistrare_si_confirmare_email(self):
        response = self.client.post(
            reverse('inregistrare'),
            {
                'username': 'utilizator_nou',
                'first_name': 'Ana',
                'last_name': 'Popescu',
                'email': 'ana@example.com',
                'telefon': '0712345678',
                'tara': 'Romania',
                'judet': 'Bucuresti',
                'strada': 'Str. Florilor 2',
                'cod_postal': '010101',
                'password1': 'ParolaSigura123!',
                'password2': 'ParolaSigura123!',
            },
        )
        self.assertRedirects(response, reverse('login'))

        user = Utilizator.objects.get(username='utilizator_nou')
        self.assertFalse(user.email_confirmat)
        self.assertTrue(user.cod)

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(reverse('confirma_mail', args=[user.cod]), mail.outbox[0].body)

        confirm_response = self.client.get(reverse('confirma_mail', args=[user.cod]))
        self.assertRedirects(confirm_response, reverse('login'))

        user.refresh_from_db()
        self.assertTrue(user.email_confirmat)

    def test_login_refuzat_fara_confirmare(self):
        Utilizator.objects.create_user(
            username='neconfirmat',
            email='neconfirmat@example.com',
            password='ParolaSigura123!',
            email_confirmat=False,
        )
        response = self.client.post(
            reverse('login'),
            {'username': 'neconfirmat', 'password': 'ParolaSigura123!'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertContains(response, 'confirmi adresa de email')

    def test_login_parola_gresita(self):
        Utilizator.objects.create_user(
            username='confirmat',
            email='confirmat@example.com',
            password='ParolaSigura123!',
            email_confirmat=True,
        )
        response = self.client.post(
            reverse('login'),
            {'username': 'confirmat', 'password': 'ParolaGresita!'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertEqual(IncercareLogare.objects.filter(username='confirmat').count(), 1)
        self.assertContains(response, 'User sau parola gresita')

    def test_promotii_fara_permisiune_403(self):
        user = Utilizator.objects.create_user(
            username='client_simplu',
            email='client@example.com',
            password='ParolaSigura123!',
            email_confirmat=True,
        )
        self.client.force_login(user)
        response = self.client.get(reverse('promotii'))
        self.assertEqual(response.status_code, 403)

    def test_adauga_produs_fara_permisiune_403(self):
        user = Utilizator.objects.create_user(
            username='client_simplu2',
            email='client2@example.com',
            password='ParolaSigura123!',
            email_confirmat=True,
        )
        self.client.force_login(user)
        response = self.client.get(reverse('adauga_produs'))
        self.assertEqual(response.status_code, 403)

    def test_filtrare_pret_si_categorie(self):
        response_pret = self.client.get(
            reverse('produse'),
            {'pret_min': 200, 'pret_max': 500},
        )
        self.assertEqual(response_pret.status_code, 200)
        self.assertContains(response_pret, 'Colier Perle')
        self.assertNotContains(response_pret, 'Inel Argint')
        self.assertNotContains(response_pret, 'Inel Aur')

        response_cat = self.client.get(
            reverse('produse'),
            {'categorie': self.cat_inele.id},
        )
        self.assertEqual(response_cat.status_code, 200)
        self.assertContains(response_cat, 'Inel Argint')
        self.assertContains(response_cat, 'Inel Aur')
        self.assertNotContains(response_cat, 'Colier Perle')

    def test_promotii_doar_minim_3_vizualizari(self):
        sender = Utilizator.objects.create_user(
            username='manager',
            email='manager@example.com',
            password='ParolaSigura123!',
            email_confirmat=True,
        )
        perm = Permission.objects.get(codename='add_oferta', content_type__app_label='magazin_bijuterii')
        sender.user_permissions.add(perm)

        user_eligibil = Utilizator.objects.create_user(
            username='eligibil',
            email='eligibil@example.com',
            password='ParolaSigura123!',
            email_confirmat=True,
        )
        user_neeligibil = Utilizator.objects.create_user(
            username='neeligibil',
            email='neeligibil@example.com',
            password='ParolaSigura123!',
            email_confirmat=True,
        )

        for _ in range(3):
            Vizualizare.objects.create(user=user_eligibil, produs=self.produs_inel_ieftin)
        for _ in range(2):
            Vizualizare.objects.create(user=user_neeligibil, produs=self.produs_inel_ieftin)

        self.client.force_login(sender)
        response = self.client.post(
            reverse('promotii'),
            {
                'nume': 'Promo Inele',
                'subiect': 'Reducere la inele',
                'mesaj': 'Profitati de oferta speciala la inele!',
                'procent_reducere': 20,
                'data_inceput_year': 2026,
                'data_inceput_month': 12,
                'data_inceput_day': 1,
                'data_final_year': 2026,
                'data_final_month': 12,
                'data_final_day': 31,
                'categorii': ['Inele'],
            },
        )
        self.assertRedirects(response, reverse('index'))

        recipients = [addr for msg in mail.outbox for addr in msg.to]
        self.assertIn('eligibil@example.com', recipients)
        self.assertNotIn('neeligibil@example.com', recipients)
