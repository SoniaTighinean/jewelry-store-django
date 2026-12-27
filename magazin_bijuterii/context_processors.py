from .models import Categorie

def menu_categorii(request):
    categorii_menu = Categorie.objects.all()
    return {'categorii_menu': categorii_menu}
