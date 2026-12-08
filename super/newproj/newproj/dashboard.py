"""Datos de los dashboards (panel del administrador, del empleado y del cliente)."""
import datetime

from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from .models import Cliente, DetalleVenta, MensajeContacto, Producto, Servicio, Venta
from .roles import ADMIN, CLIENTE, EMPLEADO, ROLES, rol_de

DIAS = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']


def _ventas_validas():
    """Ventas que cuentan para los totales (las canceladas no)."""
    return Venta.objects.exclude(estado='Cancelado')


def contexto_panel(usuario, rol):
    hoy = timezone.now()
    inicio_mes = hoy.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    inicio_hoy = hoy.replace(hour=0, minute=0, second=0, microsecond=0)
    ventas_mes = _ventas_validas().filter(fecha__gte=inicio_mes)
    ventas_hoy = _ventas_validas().filter(fecha__gte=inicio_hoy)
    contexto = {
        'total_productos': Producto.objects.count(),
        'total_servicios': Servicio.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'total_ventas_mes': ventas_mes.count(),
        'valor_ventas_mes': ventas_mes.aggregate(t=Sum('total'))['t'] or 0,
        'total_ventas_hoy': ventas_hoy.count(),
        'valor_ventas_hoy': ventas_hoy.aggregate(t=Sum('total'))['t'] or 0,
        'mensajes_nuevos': MensajeContacto.objects.count(),
        'pedidos_pendientes': Venta.objects.filter(estado='Pendiente').count(),
        'ultimas_ventas': Venta.objects.select_related('cliente')[:5],
        'pedidos_por_atender': Venta.objects.filter(
            estado__in=['Pendiente', 'Confirmado', 'En preparación']
        ).select_related('cliente').order_by('fecha')[:6],
        'poco_stock': Producto.objects.filter(cantidad__lte=5).order_by('cantidad')[:5],
    }
    if rol == ADMIN:
        contexto['total_usuarios'] = User.objects.count()
    return contexto


def datos_graficas(rol):
    """Datos que dibuja dashboard.js: ventas de los últimos 7 días, ventas por estado y más vendidos."""
    hoy = datetime.date.today()
    desde = hoy - datetime.timedelta(days=6)
    por_dia = {
        fila['dia']: fila['total'] or 0
        for fila in _ventas_validas().filter(fecha__date__gte=desde)
        .annotate(dia=TruncDate('fecha')).values('dia').annotate(total=Sum('total'))
    }
    dias = [desde + datetime.timedelta(days=i) for i in range(7)]
    datos = {
        'ventas_dias': {
            'etiquetas': [f'{DIAS[d.weekday()]} {d.day}' for d in dias],
            'valores': [por_dia.get(d, 0) for d in dias],
        },
    }
    estados = {fila['estado']: fila['n'] for fila in
               Venta.objects.values('estado').annotate(n=Count('id'))}
    datos['ventas_estado'] = {
        'etiquetas': [e for e, _ in Venta.ESTADOS if estados.get(e)],
        'valores': [estados[e] for e, _ in Venta.ESTADOS if estados.get(e)],
    }
    top = (DetalleVenta.objects.exclude(venta__estado='Cancelado').filter(producto__isnull=False)
           .values('producto__nombre').annotate(vendidas=Sum('cantidad')).order_by('-vendidas')[:5])
    datos['top_productos'] = {
        'etiquetas': [fila['producto__nombre'] for fila in top],
        'valores': [fila['vendidas'] for fila in top],
    }
    if rol == ADMIN:
        conteo = {r: 0 for r in ROLES}
        for u in User.objects.all():
            conteo[rol_de(u)] += 1
        datos['usuarios_rol'] = {'etiquetas': list(conteo), 'valores': list(conteo.values())}
    return datos


def contexto_cliente(cliente, usuario):
    """Resumen del cliente: sus pedidos, lo gastado y el último pedido."""
    pedidos = Venta.objects.filter(cliente=cliente) if cliente else Venta.objects.none()
    validos = pedidos.exclude(estado='Cancelado')
    por_estado = {fila['estado']: fila['n'] for fila in
                  pedidos.values('estado').annotate(n=Count('id'))}
    return {
        'total_pedidos': pedidos.count(),
        'pedidos_activos': pedidos.filter(estado__in=['Pendiente', 'Confirmado', 'En preparación']).count(),
        'total_gastado': validos.aggregate(t=Sum('total'))['t'] or 0,
        'ultimos_pedidos': pedidos.order_by('-fecha')[:5],
        'por_estado': por_estado,
        'estados_grafica': {
            'etiquetas': [e for e, _ in Venta.ESTADOS if por_estado.get(e)],
            'valores': [por_estado[e] for e, _ in Venta.ESTADOS if por_estado.get(e)],
        },
    }
