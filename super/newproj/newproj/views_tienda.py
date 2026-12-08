"""Zona del cliente: carrito de compras, pedidos, perfil y dashboard personal."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .dashboard import contexto_cliente
from .forms import PerfilClienteForm
from .models import Cliente, DetalleVenta, Producto, Servicio, Venta
from .views_comun import devolver_inventario

MAX_POR_LINEA = 99


def _cliente_de(usuario):
    return Cliente.objects.filter(usuario=usuario).first()


# ---------------------------------------------------------------------------
# Carrito (se guarda en la sesión: {'p:3': 2, 's:1': 1})
# ---------------------------------------------------------------------------
def _lineas(request):
    carrito = request.session.get('carrito', {})
    lineas, limpio = [], {}
    for clave, cantidad in carrito.items():
        tipo, _, pk = clave.partition(':')
        if not pk.isdigit() or tipo not in ('p', 's'):
            continue
        if tipo == 'p':
            obj = Producto.objects.filter(pk=pk, visible=True).first()
            precio = obj.precio if obj else None
            disponible = obj.cantidad if obj else 0
        else:
            obj = Servicio.objects.filter(pk=pk, visible=True).first()
            precio = obj.precio if obj else None
            disponible = None
        if obj is None or precio is None:
            continue                                # ya no existe o no se puede comprar
        cantidad = max(1, min(int(cantidad), MAX_POR_LINEA))
        aviso = ''
        if disponible is not None and cantidad > disponible:
            aviso = f'Solo hay {disponible} unidades disponibles.'
        limpio[clave] = cantidad
        lineas.append({'clave': clave, 'tipo': 'Producto' if tipo == 'p' else 'Servicio',
                       'obj': obj, 'cantidad': cantidad, 'precio': precio,
                       'subtotal': precio * cantidad, 'aviso': aviso})
    request.session['carrito'] = limpio
    return lineas


def _contar(request):
    return sum(request.session.get('carrito', {}).values())


@login_required
def carrito_ver(request):
    lineas = _lineas(request)
    return render(request, 'Tienda/carrito.html', {
        'lineas': lineas, 'total': sum(l['subtotal'] for l in lineas),
        'hay_avisos': any(l['aviso'] for l in lineas), 'titulo': 'Mi carrito'})


@login_required
@require_POST
def carrito_agregar(request):
    tipo = request.POST.get('tipo')
    pk = request.POST.get('id', '')
    cantidad = request.POST.get('cantidad', '1')
    cantidad = int(cantidad) if cantidad.isdigit() and int(cantidad) > 0 else 1
    volver = request.POST.get('volver', '/productos/')
    if not volver.startswith('/') or volver.startswith('//'):
        volver = '/productos/'
    if not pk.isdigit() or tipo not in ('producto', 'servicio'):
        messages.error(request, 'No se pudo agregar al carrito.')
        return redirect(volver)
    if tipo == 'producto':
        obj = Producto.objects.filter(pk=pk, visible=True).first()
        if obj is None or obj.cantidad < 1:
            messages.error(request, 'Ese producto no está disponible.')
            return redirect(volver)
        clave, nombre = f'p:{obj.pk}', obj.nombre
    else:
        obj = Servicio.objects.filter(pk=pk, visible=True).first()
        if obj is None or obj.precio is None:
            messages.error(request, 'Ese servicio no se puede comprar en línea. Escríbanos desde Contáctenos.')
            return redirect(volver)
        clave, nombre = f's:{obj.pk}', obj.nombre
    carrito = request.session.get('carrito', {})
    nueva = min(carrito.get(clave, 0) + cantidad, MAX_POR_LINEA)
    if tipo == 'producto' and nueva > obj.cantidad:
        nueva = obj.cantidad
        messages.warning(request, f'Solo hay {obj.cantidad} unidades de "{nombre}".')
    carrito[clave] = nueva
    request.session['carrito'] = carrito
    messages.success(request, f'"{nombre}" se agregó al carrito.')
    return redirect(volver)


@login_required
@require_POST
def carrito_actualizar(request):
    clave = request.POST.get('clave', '')
    cantidad = request.POST.get('cantidad', '')
    carrito = request.session.get('carrito', {})
    if clave in carrito:
        if cantidad.isdigit() and int(cantidad) >= 1:
            carrito[clave] = min(int(cantidad), MAX_POR_LINEA)
        else:
            messages.error(request, 'La cantidad debe ser un número mayor que cero.')
    request.session['carrito'] = carrito
    return redirect('/carrito/')


@login_required
@require_POST
def carrito_quitar(request):
    carrito = request.session.get('carrito', {})
    carrito.pop(request.POST.get('clave', ''), None)
    request.session['carrito'] = carrito
    return redirect('/carrito/')


@login_required
@require_POST
def carrito_confirmar(request):
    cliente = _cliente_de(request.user)
    if cliente is None:
        messages.error(request, 'Complete sus datos personales (documento, teléfono y dirección) para poder comprar.')
        return redirect('/mi-cuenta/perfil')
    lineas = _lineas(request)
    if not lineas:
        messages.error(request, 'Su carrito está vacío.')
        return redirect('/carrito/')
    try:
        with transaction.atomic():
            ids = [l['obj'].pk for l in lineas if l['tipo'] == 'Producto']
            productos = {p.pk: p for p in Producto.objects.select_for_update().filter(pk__in=ids)}
            venta = Venta.objects.create(
                cliente=cliente, vendedor=None, estado='Pendiente', origen='Web',
                observaciones=request.POST.get('observaciones', '').strip()[:255])
            total = 0
            for l in lineas:
                if l['tipo'] == 'Producto':
                    p = productos[l['obj'].pk]
                    if l['cantidad'] > p.cantidad:
                        raise ValueError(f'Solo hay {p.cantidad} unidades de "{p.nombre}".')
                    DetalleVenta.objects.create(venta=venta, producto=p, cantidad=l['cantidad'],
                                                precio_unitario=p.precio, subtotal=p.precio * l['cantidad'])
                    Producto.objects.filter(pk=p.pk).update(cantidad=F('cantidad') - l['cantidad'])
                    total += p.precio * l['cantidad']
                else:
                    s = l['obj']
                    DetalleVenta.objects.create(venta=venta, servicio=s, cantidad=l['cantidad'],
                                                precio_unitario=s.precio, subtotal=s.precio * l['cantidad'])
                    total += s.precio * l['cantidad']
            venta.total = total
            venta.save(update_fields=['total'])
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('/carrito/')
    request.session['carrito'] = {}
    messages.success(request, f'¡Gracias por su compra! Su pedido #{venta.pk} quedó registrado.')
    return redirect(f'/mi-cuenta/pedidos/{venta.pk}')


# ---------------------------------------------------------------------------
# Panel del cliente
# ---------------------------------------------------------------------------
@login_required
def mi_cuenta(request):
    cliente = _cliente_de(request.user)
    contexto = contexto_cliente(cliente, request.user)
    contexto.update({'cliente': cliente, 'titulo': 'Mi cuenta',
                     'datos_cliente': {'estados_grafica': contexto['estados_grafica']},
                     'productos_nuevos': Producto.objects.filter(visible=True, cantidad__gt=0).order_by('-id')[:4]})
    return render(request, 'Tienda/mi_cuenta.html', contexto)


@login_required
def mi_perfil(request):
    usuario = request.user
    cliente = _cliente_de(usuario)
    if request.method == 'POST':
        form = PerfilClienteForm(request.POST, usuario=usuario)
        if form.is_valid():
            d = form.cleaned_data
            with transaction.atomic():
                usuario.first_name, usuario.last_name, usuario.email = d['nombre'], d['apellido'], d['email']
                usuario.save(update_fields=['first_name', 'last_name', 'email'])
                if cliente is None:
                    cliente = Cliente(usuario=usuario)
                cliente.tipo_documento, cliente.documento = d['tipo_documento'], d['documento']
                cliente.nombre, cliente.apellido = d['nombre'], d['apellido']
                cliente.telefono, cliente.direccion, cliente.email = d['telefono'], d['direccion'], d['email']
                cliente.save()
            messages.success(request, 'Sus datos se actualizaron correctamente.')
            return redirect('/mi-cuenta/perfil')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = PerfilClienteForm(usuario=usuario, initial={
            'nombre': usuario.first_name, 'apellido': usuario.last_name, 'email': usuario.email,
            'tipo_documento': cliente.tipo_documento if cliente else 'CC',
            'documento': cliente.documento if cliente else '',
            'telefono': cliente.telefono if cliente else '',
            'direccion': cliente.direccion if cliente else ''})
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Mi perfil', 'volver': '/mi-cuenta/', 'boton': 'Guardar cambios'})


@login_required
def mis_pedidos(request):
    cliente = _cliente_de(request.user)
    pedidos = Venta.objects.filter(cliente=cliente) if cliente else Venta.objects.none()
    return render(request, 'Tienda/pedidos.html', {'pedidos': pedidos, 'titulo': 'Mis pedidos'})


@login_required
def pedido_detalle(request, id):
    cliente = _cliente_de(request.user)
    venta = get_object_or_404(Venta, pk=id, cliente=cliente) if cliente else None
    if venta is None:
        return redirect('/mi-cuenta/pedidos')
    return render(request, 'Tienda/pedido_detalle.html', {
        'venta': venta, 'detalles': venta.detalles.select_related('producto', 'servicio'),
        'titulo': f'Pedido #{venta.pk}'})


@login_required
@require_POST
def pedido_cancelar(request, id):
    cliente = _cliente_de(request.user)
    venta = get_object_or_404(Venta, pk=id, cliente=cliente) if cliente else None
    if venta is None:
        return redirect('/mi-cuenta/pedidos')
    with transaction.atomic():
        venta = Venta.objects.select_for_update().get(pk=venta.pk)
        if venta.estado != 'Pendiente':
            messages.error(request, 'Solo se pueden cancelar los pedidos que están pendientes.')
        else:
            devolver_inventario(venta)
            venta.estado = 'Cancelado'
            venta.save(update_fields=['estado'])
            messages.success(request, f'El pedido #{venta.pk} fue cancelado.')
    return redirect(f'/mi-cuenta/pedidos/{venta.pk}')
