"""Roles del sistema: Administrador, Empleado y Cliente.

Cada rol es un grupo de Django (tabla auth_group). Aquí se decide:
  * qué rol tiene cada usuario,
  * a qué páginas puede entrar cada rol (lo usa el middleware),
  * la tabla de permisos que se muestra en el módulo "Roles y permisos".
"""
import re

from django.contrib.auth.models import Group

ADMIN = 'Administrador'
EMPLEADO = 'Empleado'
CLIENTE = 'Cliente'
ROLES = [ADMIN, EMPLEADO, CLIENTE]

DESCRIPCION_ROL = {
    ADMIN: 'Acceso total: usuarios, roles, productos, servicios, categorías, proveedores, clientes, ventas y mensajes.',
    EMPLEADO: 'Consulta productos, gestiona servicios y clientes y atiende los pedidos y las ventas.',
    CLIENTE: 'Consulta el catálogo, compra desde el sitio, gestiona su perfil y ve sus pedidos.',
}

# (módulo, qué puede hacer cada rol)
PERMISOS_POR_MODULO = [
    ('Usuarios y roles',   'Crear, consultar, actualizar y eliminar', '—', '—'),
    ('Productos',          'Crear, consultar, actualizar y eliminar', 'Solo consultar', 'Consultar y comprar'),
    ('Servicios',          'Crear, consultar, actualizar y eliminar', 'Crear, consultar y actualizar', 'Consultar y comprar'),
    ('Categorías',         'Crear, consultar, actualizar y eliminar', 'Solo consultar', '—'),
    ('Proveedores',        'Crear, consultar, actualizar y eliminar', '—', '—'),
    ('Clientes',           'Crear, consultar, actualizar y eliminar', 'Crear, consultar y actualizar', 'Solo su propio perfil'),
    ('Ventas y pedidos',   'Todo (incluye eliminar)', 'Registrar, consultar y cambiar estado', 'Comprar y ver sus pedidos'),
    ('Mensajes de contacto', 'Consultar y eliminar', 'Consultar', '—'),
]

# Reglas de acceso: la primera que coincida con la ruta decide quién puede entrar.
REGLAS_ACCESO = [
    (r'^/(Usuarios|Proveedor|Roles)/', {ADMIN}),
    (r'^/Producto/(insertar|editar|eliminar)', {ADMIN}),
    (r'^/Producto/', {ADMIN, EMPLEADO}),
    (r'^/Categoria/(mostrar)', {ADMIN, EMPLEADO}),
    (r'^/Categoria/', {ADMIN}),
    (r'^/Servicio/eliminar', {ADMIN}),
    (r'^/Servicio/', {ADMIN, EMPLEADO}),
    (r'^/Cliente/eliminar', {ADMIN}),
    (r'^/Cliente/', {ADMIN, EMPLEADO}),
    (r'^/Venta/eliminar', {ADMIN}),
    (r'^/Venta/', {ADMIN, EMPLEADO}),
    (r'^/Contacto/eliminar', {ADMIN}),
    (r'^/Contacto/', {ADMIN, EMPLEADO}),
    (r'^/panel/', {ADMIN, EMPLEADO}),
    (r'^/mi-cuenta/', {CLIENTE}),
    (r'^/carrito/', {CLIENTE}),
]
_REGLAS = [(re.compile(patron), roles) for patron, roles in REGLAS_ACCESO]


def rol_de(usuario):
    """Devuelve el rol del usuario (o None si no ha iniciado sesión)."""
    if not usuario.is_authenticated:
        return None
    if usuario.is_superuser:
        return ADMIN
    nombres = set(usuario.groups.values_list('name', flat=True))
    for rol in ROLES:
        if rol in nombres:
            return rol
    # Usuarios antiguos sin grupo: los que tenían acceso al panel eran administradores
    return ADMIN if usuario.is_staff else CLIENTE


def es_personal(usuario):
    """True si es administrador o empleado (puede entrar al panel de gestión)."""
    return bool(usuario.is_authenticated and usuario.is_active and rol_de(usuario) in (ADMIN, EMPLEADO))


def es_cliente(usuario):
    return bool(usuario.is_authenticated and usuario.is_active and rol_de(usuario) == CLIENTE)


def asignar_rol(usuario, rol):
    """Deja al usuario con UN solo rol y ajusta is_staff (acceso al panel)."""
    grupo, _ = Group.objects.get_or_create(name=rol)
    usuario.groups.remove(*Group.objects.filter(name__in=ROLES))
    usuario.groups.add(grupo)
    quiere_staff = rol in (ADMIN, EMPLEADO)
    if usuario.is_staff != quiere_staff:
        usuario.is_staff = quiere_staff
        usuario.save(update_fields=['is_staff'])


def pagina_inicio(usuario):
    """Página a la que va cada rol después de iniciar sesión."""
    return '/panel/' if es_personal(usuario) else '/mi-cuenta/'


def roles_permitidos(ruta):
    """Roles que pueden entrar a la ruta, o None si la ruta no está restringida."""
    for patron, roles in _REGLAS:
        if patron.match(ruta):
            return roles
    return None
