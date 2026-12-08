"""Carga datos de ejemplo de la papelería.

    python manage.py cargar_demo             -> agrega los datos de ejemplo
    python manage.py cargar_demo --limpiar   -> borra antes los datos de ejemplo viejos y vuelve a cargar

Se puede ejecutar varias veces sin duplicar registros.
"""
import glob
import os
import textwrap
from xml.sax.saxutils import escape

import datetime

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db.models import F, ProtectedError

from newproj.models import (Categoria, Cliente, DetalleVenta, Producto, Proveedor, Servicio,
                            Venta)
from newproj.roles import ADMIN, CLIENTE, EMPLEADO, asignar_rol

COLORES = ['#1e3a5f', '#2c4f7c', '#c2872b', '#142a47', '#3b638f', '#a87122', '#24476f', '#8a5a14']

PROVEEDORES = [
    ('900123456', 'Distribuidora Papelera del Norte', 'Carrera 50 # 30-20, Medellín',
     'ventas@papeleradelnorte.com', 'Útiles escolares y de oficina al por mayor'),
    ('900654321', 'Útiles y Más S.A.S.', 'Calle 10 # 40-15, Itagüí',
     'pedidos@utilesymas.com', 'Marcadores, colores y arte'),
]

# (nombre, precio, cantidad, descripcion, nit del proveedor)
PRODUCTOS = [
    ('Cuaderno argollado 100 hojas', 8500, 60, 'Cuaderno argollado cuadriculado con tapa dura.', '900123456'),
    ('Resma papel carta 500 hojas', 19900, 40, 'Papel blanco tamaño carta de 75 g, ideal para impresión.', '900123456'),
    ('Caja de esferos x12', 14500, 35, 'Esferos de tinta azul de punto medio, caja de 12 unidades.', '900123456'),
    ('Carpeta legajadora oficio', 6800, 50, 'Carpeta legajadora tamaño oficio con gancho metálico.', '900123456'),
    ('Lápices de colores x24', 16900, 28, 'Estuche de 24 lápices de colores de alta pigmentación.', '900654321'),
    ('Marcadores permanentes x6', 12900, 30, 'Set de 6 marcadores de colores surtidos de punta redonda.', '900654321'),
    ('Tijeras escolares', 4500, 45, 'Tijeras con punta redondeada y mango ergonómico.', '900654321'),
    ('Pegante en barra 40 g', 3900, 70, 'Pegante en barra no tóxico, fácil de aplicar.', '900654321'),
]

SERVICIOS = [
    ('Fotocopias e impresiones', 'Copias e impresiones en blanco y negro o a color, en el momento y con buena calidad.', 100),
    ('Anillado y empastado', 'Anillamos y empastamos trabajos, tesis y documentos para que se vean impecables.', 3500),
    ('Plastificado de documentos', 'Protegemos carnés, diplomas y documentos con plastificado en varios tamaños.', 2500),
    ('Tarjetas e invitaciones', 'Diseño e impresión de tarjetas de presentación, invitaciones y afiches.', 25000),
]

CLIENTES = [
    ('1001001001', 'María', 'Gómez', '3001112233', 'maria@correo.com', 'Calle 1 # 2-3'),
    ('1002002002', 'Carlos', 'Pérez', '3104445566', 'carlos@correo.com', 'Carrera 4 # 5-6'),
    ('1003003003', 'Laura', 'Restrepo', '3157778899', 'laura@correo.com', 'Avenida 7 # 8-9'),
]

CATEGORIAS = [
    ('Escolar', 'Cuadernos y útiles para estudiar'),
    ('Oficina', 'Papelería para la oficina y el hogar'),
    ('Arte y manualidades', 'Colores, marcadores y pegantes'),
    ('Copistería', 'Fotocopias, impresiones y acabados'),
    ('Diseño', 'Tarjetas, invitaciones y afiches'),
]
CAT_PRODUCTOS = ['Escolar', 'Oficina', 'Oficina', 'Oficina', 'Arte y manualidades',
                 'Arte y manualidades', 'Escolar', 'Arte y manualidades']      # mismo orden que PRODUCTOS
CAT_SERVICIOS = ['Copistería', 'Copistería', 'Copistería', 'Diseño']           # mismo orden que SERVICIOS

CLAVE_DEMO = 'Demo#Clave2026'
# (usuario, nombre, apellido, correo, rol)
USUARIOS_DEMO = [
    ('admin_demo', 'Andrés', 'Admin', 'admin@puntocreativo.com', ADMIN),
    ('empleado_demo', 'Elena', 'Rojas', 'empleado@puntocreativo.com', EMPLEADO),
    ('cliente_demo', 'Camilo', 'Torres', 'cliente@puntocreativo.com', CLIENTE),
]

# Pedidos de ejemplo: (días atrás, documento del cliente, estado, origen, [(nombre producto o servicio, cantidad)])
VENTAS_DEMO = [
    (6, '1001001001', 'Entregado', 'Mostrador', [('Cuaderno argollado 100 hojas', 3), ('Caja de esferos x12', 1)]),
    (5, '1002002002', 'Entregado', 'Mostrador', [('Resma papel carta 500 hojas', 2)]),
    (4, '1004004004', 'Entregado', 'Web', [('Lápices de colores x24', 1), ('Tijeras escolares', 2)]),
    (3, '1003003003', 'Entregado', 'Mostrador', [('Marcadores permanentes x6', 2), ('Pegante en barra 40 g', 3)]),
    (2, '1004004004', 'En preparación', 'Web', [('Anillado y empastado', 2), ('Carpeta legajadora oficio', 4)]),
    (1, '1001001001', 'Confirmado', 'Web', [('Cuaderno argollado 100 hojas', 2)]),
    (0, '1004004004', 'Pendiente', 'Web', [('Caja de esferos x12', 2), ('Fotocopias e impresiones', 50)]),
    (0, '1002002002', 'Cancelado', 'Web', [('Tijeras escolares', 1)]),
]

# Nombres de los datos de ejemplo de la versión anterior (para --limpiar)
VIEJOS_PRODUCTOS = ['Producto Uno', 'Producto Dos', 'Producto Tres', 'Producto Cuatro']
VIEJOS_SERVICIOS = ['Asesoría personalizada', 'Instalación y montaje', 'Soporte y garantía']


def crear_svg(carpeta, archivo, texto, color):
    """Imagen de ejemplo (SVG) con el nombre del producto o servicio."""
    destino = os.path.join(settings.MEDIA_ROOT, carpeta)
    os.makedirs(destino, exist_ok=True)
    lineas = textwrap.wrap(texto, 18)[:3]
    y0 = 200 - (len(lineas) - 1) * 24
    tspans = ''.join(
        f'<text x="300" y="{y0 + i * 48}" font-family="Arial, sans-serif" font-size="38" '
        f'font-weight="bold" fill="#ffffff" text-anchor="middle">{escape(l)}</text>'
        for i, l in enumerate(lineas))
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 600 400">'
        f'<rect width="600" height="400" fill="{color}"/>'
        '<circle cx="480" cy="80" r="120" fill="#ffffff" opacity=".12"/>'
        '<circle cx="80" cy="350" r="150" fill="#ffffff" opacity=".10"/>'
        f'{tspans}</svg>')
    with open(os.path.join(destino, archivo), 'w', encoding='utf-8') as f:
        f.write(svg)
    return archivo


class Command(BaseCommand):
    help = 'Carga los datos de ejemplo de la papelería.'

    def add_arguments(self, parser):
        parser.add_argument('--limpiar', action='store_true',
                            help='Borra antes los datos de ejemplo anteriores.')

    def limpiar(self):
        borrados = 0
        for p in Producto.objects.filter(nombre__in=VIEJOS_PRODUCTOS + [x[0] for x in PRODUCTOS]):
            try:
                p.delete()
                borrados += 1
            except ProtectedError:
                self.stdout.write(f'  (no se borró "{p.nombre}" porque ya tiene ventas)')
        for s in Servicio.objects.filter(nombre__in=VIEJOS_SERVICIOS + [x[0] for x in SERVICIOS]):
            s.delete()
            borrados += 1
        try:
            Proveedor.objects.filter(nit='900123456', nombre='Distribuidora Central').delete()
        except ProtectedError:
            pass
        for ruta in glob.glob(os.path.join(settings.MEDIA_ROOT, '*', 'demo-*.svg')):
            os.remove(ruta)
        self.stdout.write(f'Datos de ejemplo anteriores borrados ({borrados} registros).')

    def handle(self, *args, **opciones):
        if opciones['limpiar']:
            self.limpiar()

        categorias = {n: Categoria.objects.get_or_create(nombre=n, defaults={'descripcion': d})[0]
                      for n, d in CATEGORIAS}

        proveedores = {}
        for nit, nombre, direccion, email, obs in PROVEEDORES:
            prov, _ = Proveedor.objects.get_or_create(nit=nit, defaults={
                'nombre': nombre, 'direccion': direccion, 'email': email,
                'observaciones': obs, 'estado': 'Activo'})
            proveedores[nit] = prov

        for i, (nombre, precio, cantidad, desc, nit) in enumerate(PRODUCTOS):
            if not Producto.objects.filter(nombre=nombre).exists():
                foto = crear_svg('productos', f'demo-producto-{i + 1}.svg', nombre, COLORES[i % 8])
                Producto.objects.create(nombre=nombre, precio=precio, cantidad=cantidad,
                                        descripcion=desc, foto=foto, proveedor=proveedores[nit])
            Producto.objects.filter(nombre=nombre, categoria__isnull=True).update(
                categoria=categorias[CAT_PRODUCTOS[i]])

        for i, (nombre, desc, precio) in enumerate(SERVICIOS):
            if not Servicio.objects.filter(nombre=nombre).exists():
                foto = crear_svg('servicios', f'demo-servicio-{i + 1}.svg', nombre, COLORES[(i + 2) % 8])
                Servicio.objects.create(nombre=nombre, descripcion=desc, precio=precio, foto=foto)
            Servicio.objects.filter(nombre=nombre, categoria__isnull=True).update(
                categoria=categorias[CAT_SERVICIOS[i]])

        for doc, nom, ape, tel, mail, dire in CLIENTES:
            Cliente.objects.get_or_create(documento=doc, defaults={
                'nombre': nom, 'apellido': ape, 'telefono': tel, 'email': mail, 'direccion': dire})

        # Un usuario de ejemplo por rol (el cliente tiene además su ficha de cliente)
        for usuario, nombre, apellido, correo, rol in USUARIOS_DEMO:
            u, creado = User.objects.get_or_create(username=usuario, defaults={
                'first_name': nombre, 'last_name': apellido, 'email': correo})
            if creado:
                u.set_password(CLAVE_DEMO)
                u.save()
            asignar_rol(u, rol)
            if rol == CLIENTE:
                Cliente.objects.get_or_create(documento='1004004004', defaults={
                    'usuario': u, 'tipo_documento': 'CC', 'nombre': nombre, 'apellido': apellido,
                    'telefono': '3201234567', 'email': correo, 'direccion': 'Calle 9 # 10-11'})

        # Ventas y pedidos de ejemplo (solo si todavía no hay ninguno), para que los dashboards tengan datos
        if not Venta.objects.exists():
            empleado = User.objects.filter(username='empleado_demo').first()
            for dias, doc, estado, origen, items in VENTAS_DEMO:
                cliente = Cliente.objects.filter(documento=doc).first()
                if cliente is None:
                    continue
                fecha = datetime.datetime.now().replace(hour=10, minute=30, second=0, microsecond=0) \
                    - datetime.timedelta(days=dias)
                venta = Venta.objects.create(
                    cliente=cliente, fecha=fecha, estado=estado, origen=origen,
                    vendedor=empleado if origen == 'Mostrador' else None)
                total = 0
                for nombre, cantidad in items:
                    producto = Producto.objects.filter(nombre=nombre).first()
                    servicio = None if producto else Servicio.objects.filter(nombre=nombre).first()
                    item = producto or servicio
                    if item is None or item.precio is None:
                        continue
                    DetalleVenta.objects.create(venta=venta, producto=producto, servicio=servicio,
                                                cantidad=cantidad, precio_unitario=item.precio,
                                                subtotal=item.precio * cantidad)
                    if producto and estado != 'Cancelado':
                        Producto.objects.filter(pk=producto.pk).update(cantidad=F('cantidad') - cantidad)
                    total += item.precio * cantidad
                venta.total = total
                venta.save(update_fields=['total'])

        self.stdout.write(self.style.SUCCESS('Datos de ejemplo de la papelería cargados correctamente.'))
        self.stdout.write(f'Usuarios de ejemplo (clave de todos: {CLAVE_DEMO}): '
                          + ', '.join(u[0] for u in USUARIOS_DEMO))
