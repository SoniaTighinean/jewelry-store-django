from .models import Categorie

def menu_categorii(request):
    categorii_menu=Categorie.objects.all()    
    return { 'categorii_menu': categorii_menu }

def get_ip(request):
    req_headers = request.META
    str_lista_ip = request.META.get('HTTP_X_FORWARDED_FOR')
    if str_lista_ip:
        return str_lista_ip.split(',')[-1].strip()
    else:
        return request.META.get('REMOTE_ADDR')
    
def ip_global(request):
    ip_client_cerut = get_ip(request)
    
    return {
        'user_ip' : ip_client_cerut
    }