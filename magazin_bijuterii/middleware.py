from django.shortcuts import redirect


class Procesare:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.proprietate_noua = 17
        response = self.get_response(request)

        response['header_nou'] = 'valoare'
        if response.has_header('Content-Type') and 'text/html' in response['Content-Type']:
            content = response.content.decode('utf-8')
            response['Content-Length'] = len(response.content)

        return response


class RootRedirectMiddleware:
    """Dacă calea este '/' redirecționează către /magazin_bijuterii/."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/":
            return redirect("/magazin_bijuterii/", permanent=False)
        return self.get_response(request)
