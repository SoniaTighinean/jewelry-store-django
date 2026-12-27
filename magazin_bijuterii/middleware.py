from django.shortcuts import redirect


class RootRedirectMiddleware:
    """Dacă calea este '/' redirecționează către /magazin_bijuterii/."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/":
            return redirect("/magazin_bijuterii/", permanent=False)
        return self.get_response(request)
