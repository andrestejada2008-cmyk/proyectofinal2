from django.contrib import messages
from django.shortcuts import redirect

from .roles import es_personal, pagina_inicio, rol_de, roles_permitidos


class AccesoPanelMiddleware:
    """Cada rol solo entra a sus módulos (ver roles.py -> REGLAS_ACCESO)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        usuario = request.user
        if usuario.is_authenticated:
            permitidos = roles_permitidos(request.path)
            if permitidos is not None and rol_de(usuario) not in permitidos:
                messages.error(request, 'No tiene permiso para entrar a ese módulo.')
                return redirect(pagina_inicio(usuario))
        return self.get_response(request)


class SinCacheMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        respuesta = self.get_response(request)
        if not request.path.startswith('/static/'):
            respuesta['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0, private'
            respuesta['Pragma'] = 'no-cache'
            respuesta['Expires'] = '0'
        return respuesta
