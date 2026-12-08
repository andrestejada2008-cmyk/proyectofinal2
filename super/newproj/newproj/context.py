from django.conf import settings


def empresa(request):
    """Pone 'empresa' (nombre, logo, teléfono...) disponible en TODAS las plantillas."""
    from .roles import rol_de
    return {
        'empresa': settings.EMPRESA,
        'registro_publico': settings.PERMITIR_REGISTRO_PUBLICO,
        'rol': rol_de(request.user) if hasattr(request, 'user') else None,
        'items_carrito': sum(request.session.get('carrito', {}).values()) if hasattr(request, 'session') else 0,
    }
