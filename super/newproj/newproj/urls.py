"""Rutas del proyecto."""
from django.urls import path

from . import (views_categorias, views_clientes, views_mensajes, views_productos,
               views_proveedores, views_servicios, views_sitio, views_tienda, views_usuarios,
               views_ventas)

urlpatterns = [
    # ----- Sitio web público -----
    path('', views_sitio.inicio),
    path('quienes-somos/', views_sitio.quienes_somos),
    path('servicios/', views_sitio.servicios),
    path('productos/', views_sitio.productos),
    path('contacto/', views_sitio.contacto),
    path('terminos/', views_sitio.terminos),

    # ----- Login / usuarios -----
    path('User/login', views_usuarios.logint),
    path('User/registro', views_usuarios.Registeruse),
    path('User/verificar', views_usuarios.verificar_disponibilidad),
    path('User/salir', views_usuarios.logoutuser),
    path('User/olvide', views_usuarios.OlvideClave.as_view()),
    path('User/olvide/enviado', views_usuarios.OlvideClaveEnviado.as_view()),
    path('User/restablecer/listo', views_usuarios.RestablecerClaveListo.as_view()),
    path('User/restablecer/<uidb64>/<token>', views_usuarios.RestablecerClave.as_view()),
    path('panel/', views_usuarios.panel),
    path('panel/datos', views_usuarios.panel_datos),
    path('Usuarios/mostrar', views_usuarios.Usumostrar),
    path('Usuarios/insertar', views_usuarios.Usuinsertar),
    path('Usuarios/editar/<int:id>', views_usuarios.Usueditar),
    path('Usuarios/eliminar', views_usuarios.Usueliminar),

    # ----- Proveedores -----
    path('Proveedor/mostrar', views_proveedores.Promostrar),
    path('Proveedor/insertar', views_proveedores.Proinsertar),
    path('Proveedor/editar/<int:id>', views_proveedores.Proeditar),
    path('Proveedor/eliminar', views_proveedores.Proeliminar),

    # ----- Productos -----
    path('Producto/mostrar', views_productos.Produmostrar),
    path('Producto/insertar', views_productos.Produinsertar),
    path('Producto/editar/<int:id>', views_productos.Produeditar),
    path('Producto/eliminar', views_productos.Produeliminar),
    path('Producto/api', views_productos.Produdetalle),

    # ----- Servicios -----
    path('Servicio/mostrar', views_servicios.Sermostrar),
    path('Servicio/insertar', views_servicios.Serinsertar),
    path('Servicio/editar/<int:id>', views_servicios.Sereditar),
    path('Servicio/eliminar', views_servicios.Sereliminar),

    # ----- Clientes -----
    path('Cliente/mostrar', views_clientes.Climostrar),
    path('Cliente/insertar', views_clientes.Cliinsertar),
    path('Cliente/editar/<int:id>', views_clientes.Clieditar),
    path('Cliente/eliminar', views_clientes.Clieliminar),

    # ----- Ventas -----
    path('Venta/mostrar', views_ventas.Venmostrar),
    path('Venta/insertar', views_ventas.Veninsertar),
    path('Venta/detalle/<int:id>', views_ventas.Vendetalle),
    path('Venta/editar/<int:id>', views_ventas.Veneditar),
    path('Venta/eliminar', views_ventas.Veneliminar),
    path('Venta/estado', views_ventas.Venestado),

    # ----- Categorías y roles -----
    path('Categoria/mostrar', views_categorias.Catmostrar),
    path('Categoria/insertar', views_categorias.Catinsertar),
    path('Categoria/editar/<int:id>', views_categorias.Cateditar),
    path('Categoria/eliminar', views_categorias.Cateliminar),
    path('Roles/mostrar', views_categorias.Rolmostrar),

    # ----- Zona del cliente: carrito, pedidos y perfil -----
    path('carrito/', views_tienda.carrito_ver),
    path('carrito/agregar', views_tienda.carrito_agregar),
    path('carrito/actualizar', views_tienda.carrito_actualizar),
    path('carrito/quitar', views_tienda.carrito_quitar),
    path('carrito/confirmar', views_tienda.carrito_confirmar),
    path('mi-cuenta/', views_tienda.mi_cuenta),
    path('mi-cuenta/perfil', views_tienda.mi_perfil),
    path('mi-cuenta/pedidos', views_tienda.mis_pedidos),
    path('mi-cuenta/pedidos/<int:id>', views_tienda.pedido_detalle),
    path('mi-cuenta/pedidos/<int:id>/cancelar', views_tienda.pedido_cancelar),

    # ----- Mensajes del "Contáctenos" -----
    path('Contacto/mostrar', views_mensajes.Menmostrar),
    path('Contacto/eliminar', views_mensajes.Meneliminar),
]
