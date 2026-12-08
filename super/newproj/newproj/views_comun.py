from django.contrib import messages
from django.db.models import ProtectedError


def eliminar_con_mensaje(request, objeto, etiqueta, motivo):
    """Elimina el registro y avisa. Si otros registros dependen de él, no lo borra.

    Devuelve True si se eliminó.
    """
    try:
        objeto.delete()
    except ProtectedError:
        messages.error(request, f'No se puede eliminar {etiqueta}: {motivo}')
        return False
    messages.success(request, f'{etiqueta[0].upper()}{etiqueta[1:]} eliminado correctamente.')
    return True


def devolver_inventario(venta):
    """Regresa al inventario los productos de una venta (al cancelarla o eliminarla)."""
    from django.db.models import F

    from .models import Producto
    for d in venta.detalles.all():
        if d.producto_id:
            Producto.objects.filter(pk=d.producto_id).update(cantidad=F('cantidad') + d.cantidad)
