"""Módulo de ventas: una venta tiene un cliente y uno o varios productos."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import VentaForm
from .models import DetalleVenta, Producto, Venta
from .views_comun import devolver_inventario


class StockError(Exception):
    """Se lanza cuando se pide más cantidad de la que hay en inventario."""


def _leer_items(request):
    """Lee las filas del formulario (producto[] y cantidad[]) y las agrupa.

    Devuelve (items_para_mostrar, cantidades, errores) donde
    cantidades = {id_producto: cantidad_total}.
    """
    ids = request.POST.getlist('producto')
    cants = request.POST.getlist('cantidad')
    items, cantidades, errores = [], {}, []
    for numero, (pid, cant) in enumerate(zip(ids, cants), start=1):
        pid, cant = pid.strip(), cant.strip()
        if not pid and not cant:
            continue                                   # fila vacía
        items.append({'producto': pid, 'cantidad': cant})
        if not pid.isdigit() or not Producto.objects.filter(pk=pid).exists():
            errores.append(f'Fila {numero}: seleccione un producto.')
            continue
        if not cant.isdigit() or int(cant) < 1:
            errores.append(f'Fila {numero}: la cantidad debe ser un número mayor que cero.')
            continue
        cantidades[int(pid)] = cantidades.get(int(pid), 0) + int(cant)
    if not items:
        errores.append('Agregue al menos un producto a la venta.')
    return items, cantidades, errores


def _productos_disponibles():
    return Producto.objects.filter(cantidad__gt=0).order_by('nombre')


@login_required
def Venmostrar(request):
    ventas = Venta.objects.select_related('cliente', 'vendedor')
    return render(request, 'Venta/mostrar.html', {'mostrar': ventas})


@login_required
def Veninsertar(request):
    items = []
    if request.method == 'POST':
        form = VentaForm(request.POST)
        items, cantidades, errores = _leer_items(request)
        if form.is_valid() and not errores:
            try:
                with transaction.atomic():
                    # Se bloquean los productos para que dos ventas a la vez no dañen el inventario
                    productos = {p.pk: p for p in
                                 Producto.objects.select_for_update().filter(pk__in=cantidades)}
                    venta = Venta.objects.create(
                        cliente=form.cleaned_data['cliente'], vendedor=request.user,
                        observaciones=form.cleaned_data['observaciones'])
                    total = 0
                    for pid, cant in cantidades.items():
                        p = productos[pid]
                        if cant > p.cantidad:
                            raise StockError(
                                f'Solo hay {p.cantidad} unidades de "{p.nombre}" (pidió {cant}).')
                        subtotal = p.precio * cant
                        DetalleVenta.objects.create(venta=venta, producto=p, cantidad=cant,
                                                    precio_unitario=p.precio, subtotal=subtotal)
                        Producto.objects.filter(pk=pid).update(cantidad=F('cantidad') - cant)
                        total += subtotal
                    venta.total = total
                    venta.save(update_fields=['total'])
                messages.success(request, f'Venta #{venta.pk} registrada correctamente.')
                return redirect(f'/Venta/detalle/{venta.pk}')
            except StockError as e:
                errores.append(str(e))
        for e in errores:
            messages.error(request, e)
        if not errores:
            messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = VentaForm()
    return render(request, 'Venta/formulario.html', {
        'form': form, 'productos': _productos_disponibles(), 'items': items,
        'titulo': 'Registrar venta'})


@login_required
def Vendetalle(request, id):
    venta = get_object_or_404(Venta.objects.select_related('cliente', 'vendedor'), pk=id)
    return render(request, 'Venta/detalle.html', {
        'venta': venta, 'detalles': venta.detalles.select_related('producto', 'servicio'),
        'estados': Venta.ESTADOS})


@login_required
def Veneditar(request, id):
    """Solo se pueden corregir el cliente y las observaciones.
    Para cambiar productos se elimina la venta (el inventario se devuelve) y se crea otra."""
    venta = get_object_or_404(Venta, pk=id)
    if request.method == 'POST':
        form = VentaForm(request.POST)
        if form.is_valid():
            venta.cliente = form.cleaned_data['cliente']
            venta.observaciones = form.cleaned_data['observaciones']
            venta.save(update_fields=['cliente', 'observaciones'])
            messages.success(request, 'Venta actualizada correctamente.')
            return redirect(f'/Venta/detalle/{venta.pk}')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = VentaForm(initial={'cliente': venta.cliente_id,
                                  'observaciones': venta.observaciones})
    return render(request, 'Venta/formulario.html', {
        'form': form, 'venta': venta, 'detalles': venta.detalles.select_related('producto', 'servicio'),
        'titulo': f'Actualizar venta #{venta.pk}'})


@login_required
@require_POST
def Veneliminar(request):
    venta = get_object_or_404(Venta, pk=request.POST.get('id'))
    with transaction.atomic():
        if venta.estado != 'Cancelado':                      # si estaba cancelada ya se devolvió
            devolver_inventario(venta)
        numero = venta.pk
        venta.delete()
    messages.success(request, f'Venta #{numero} eliminada. El inventario fue devuelto.')
    return redirect('/Venta/mostrar')


@login_required
@require_POST
def Venestado(request):
    """Cambia el estado de un pedido o venta. Cancelar devuelve el inventario."""
    with transaction.atomic():
        venta = get_object_or_404(Venta.objects.select_for_update(), pk=request.POST.get('id'))
        nuevo = request.POST.get('estado', '')
        if nuevo not in dict(Venta.ESTADOS):
            messages.error(request, 'Estado no válido.')
        elif venta.estado == 'Cancelado':
            messages.error(request, 'Una venta cancelada ya no se puede modificar.')
        elif nuevo != venta.estado:
            if nuevo == 'Cancelado':
                devolver_inventario(venta)
            venta.estado = nuevo
            venta.save(update_fields=['estado'])
            messages.success(request, f'La venta #{venta.pk} ahora está "{nuevo}".')
    return redirect(f'/Venta/detalle/{venta.pk}')
