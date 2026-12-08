"""Pruebas automáticas.  Ejecutar con:  python manage.py test"""
import shutil
import tempfile
from datetime import date

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from django.contrib.auth.models import Group

from .models import (Categoria, Cliente, DetalleVenta, MensajeContacto, Producto, Proveedor,
                     Servicio, Venta)
from .roles import ADMIN, CLIENTE, EMPLEADO, asignar_rol, rol_de

# Un PNG de 1x1 píxel (imagen válida mínima)
PNG = (b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00'
       b'\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\xff\xff?\x00\x05\xfe\x02\xfe\xa7\x9a\xa0\xa0'
       b'\x00\x00\x00\x00IEND\xaeB`\x82')

TMP_MEDIA = tempfile.mkdtemp()

# Datos válidos para el formulario de registro (respetan los mínimos y máximos del documento)
PERSONALES = {'tipo_documento': 'CC', 'documento': '1098765432', 'telefono': '3105551234',
              'direccion': 'Calle 10 # 20-30'}


def imagen(nombre='foto.png', contenido=PNG):
    return SimpleUploadedFile(nombre, contenido, content_type='image/png')


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class BaseTest(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user('admin', 'a@a.com', 'ClaveSegura#2026', is_staff=True,
                                             first_name='Ana', last_name='Admin')
        self.proveedor = Proveedor.objects.create(
            nombre='Prov Uno', direccion='Calle 1', nit='900111', email='p@p.com')
        self.cliente = Cliente.objects.create(
            documento='123456', nombre='Luis', apellido='Mora', telefono='3001234567')
        self.producto = Producto.objects.create(
            nombre='Mouse', precio=10000, cantidad=10, descripcion='Mouse USB',
            foto='x.png', proveedor=self.proveedor)

    def entrar(self):
        self.client.login(username='admin', password='ClaveSegura#2026')


class SitioPublicoTests(BaseTest):
    def test_paginas_publicas_cargan(self):
        for url in ['/', '/servicios/', '/productos/', '/contacto/', '/User/login']:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)

    def test_inicio_tiene_logo_menu_slider_y_boton_ingresar(self):
        html = self.client.get('/').content.decode()
        for texto in ['Papelería Punto Creativo', 'logo.svg', 'carruselInicio', 'Contáctenos',
                      'Servicios', 'Productos', '/User/login', 'Ingresar']:
            self.assertIn(texto, html)

    def test_productos_y_servicios_dinamicos(self):
        Servicio.objects.create(nombre='Instalación', descripcion='Instalamos todo', foto='s.png')
        Servicio.objects.create(nombre='Oculto', descripcion='No se ve', visible=False)
        Producto.objects.create(nombre='Teclado', precio=50000, cantidad=0, descripcion='Teclado',
                                proveedor=self.proveedor, visible=False)
        self.assertContains(self.client.get('/servicios/'), 'Instalación')
        self.assertNotContains(self.client.get('/servicios/'), 'Oculto')
        r = self.client.get('/productos/')
        self.assertContains(r, 'Mouse')
        self.assertContains(r, '10.000')            # precio formateado
        self.assertNotContains(r, 'Teclado')        # producto oculto no aparece

    def test_contacto_guarda_mensaje(self):
        r = self.client.post('/contacto/', {
            'nombre': 'Pedro', 'email': 'pedro@mail.com', 'telefono': '3001112233',
            'mensaje': 'Quiero más información por favor'})
        self.assertRedirects(r, '/contacto/')
        self.assertEqual(MensajeContacto.objects.count(), 1)

    def test_contacto_valida_datos(self):
        r = self.client.post('/contacto/', {'nombre': 'P', 'email': 'malcorreo', 'mensaje': 'hola'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(MensajeContacto.objects.count(), 0)
        self.assertContains(r, 'al menos 10 caracteres')


class LoginTests(BaseTest):
    URLS_PRIVADAS = [
        '/panel/', '/Usuarios/mostrar', '/Usuarios/insertar', '/Proveedor/mostrar',
        '/Proveedor/insertar', '/Producto/mostrar', '/Producto/insertar', '/Servicio/mostrar',
        '/Servicio/insertar', '/Cliente/mostrar', '/Cliente/insertar', '/Venta/mostrar',
        '/Venta/insertar', '/Contacto/mostrar',
    ]

    def test_panel_requiere_login(self):
        for url in self.URLS_PRIVADAS:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 302, url)
            self.assertIn('/User/login', r['Location'], url)

    def test_login_correcto_e_incorrecto(self):
        r = self.client.post('/User/login', {'usu': 'admin', 'pass': 'mala'})
        self.assertContains(r, 'incorrecta')
        r = self.client.post('/User/login', {'usu': 'admin', 'pass': 'ClaveSegura#2026'})
        self.assertRedirects(r, '/panel/', fetch_redirect_response=False)

    def test_login_no_redirige_a_sitios_externos(self):
        r = self.client.post('/User/login?next=//malo.com', {'usu': 'admin', 'pass': 'ClaveSegura#2026'})
        self.assertRedirects(r, '/panel/', fetch_redirect_response=False)

    def test_todas_las_paginas_privadas_cargan_con_sesion(self):
        self.entrar()
        for url in self.URLS_PRIVADAS + [f'/Proveedor/editar/{self.proveedor.id}',
                                          f'/Producto/editar/{self.producto.id}',
                                          f'/Cliente/editar/{self.cliente.id}',
                                          f'/Usuarios/editar/{self.user.id}']:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)

    def test_registro_valido(self):
        r = self.client.post('/User/registro', dict(PERSONALES, **{
            'user': 'nuevo', 'nombre': 'Nuevo', 'apellido': 'Usuario',
            'email': 'n@n.com', 'pass': 'OtraClave#2026', 'confirmar': 'OtraClave#2026', 'acepto': 'on'}))
        self.assertRedirects(r, '/User/login', fetch_redirect_response=False)
        nuevo = User.objects.get(username='nuevo')
        self.assertTrue(nuevo.check_password('OtraClave#2026'))
        self.assertNotEqual(nuevo.password, 'OtraClave#2026')            # se guarda con hash
        self.assertEqual(rol_de(nuevo), CLIENTE)
        self.assertEqual(Cliente.objects.get(usuario=nuevo).documento, '1098765432')

    def test_registro_invalido(self):
        r = self.client.post('/User/registro', {
            'user': 'admin', 'nombre': 'x', 'apellido': 'y', 'email': 'malo', 'pass': '123'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(User.objects.count(), 1)
        self.assertContains(r, 'right-panel-active')   # vuelve a abrir el panel de registro

    @override_settings(PERMITIR_REGISTRO_PUBLICO=False)
    def test_registro_cerrado(self):
        r = self.client.post('/User/registro', {
            'user': 'nuevo', 'nombre': 'Ana', 'apellido': 'Mora', 'email': 'a@a.com',
            'pass': 'OtraClave#2026', 'confirmar': 'OtraClave#2026'})
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(r.status_code, 302)

    def test_salir(self):
        self.entrar()
        self.client.get('/User/salir')
        self.assertEqual(self.client.get('/panel/').status_code, 302)

    def test_eliminar_solo_por_post(self):
        self.entrar()
        self.assertEqual(self.client.get('/Producto/eliminar').status_code, 405)



class RegistroSeguroTests(BaseTest):
    """Reglas del registro: todo obligatorio + contraseña segura + confirmación."""
    VALIDO = dict(PERSONALES, user='nuevo', nombre='Ana María', apellido="O'Connor-Rojas",
                  email='nuevo@correo.com', **{'pass': 'Segura#2026x', 'confirmar': 'Segura#2026x',
                                               'acepto': 'on'})

    def registrar(self, **cambios):
        datos = dict(self.VALIDO)
        datos.update(cambios)
        return self.client.post('/User/registro', datos)

    def assertRechazado(self, r, texto=None):
        self.assertEqual(r.status_code, 200)
        self.assertEqual(User.objects.filter(username='nuevo').count(), 0)
        self.assertContains(r, 'right-panel-active')            # vuelve al panel de registro
        if texto:
            self.assertContains(r, texto)

    def test_registro_correcto(self):
        r = self.registrar()
        self.assertRedirects(r, '/User/login', fetch_redirect_response=False)
        u = User.objects.get(username='nuevo')
        self.assertEqual((u.first_name, u.email), ('Ana María', 'nuevo@correo.com'))

    def test_todos_los_campos_son_obligatorios(self):
        for campo, texto in [('user', 'el usuario'), ('nombre', 'el nombre'),
                             ('apellido', 'el apellido'), ('email', 'el correo'),
                             ('documento', 'el número de documento'), ('telefono', 'el teléfono'),
                             ('direccion', 'la dirección'), ('tipo_documento', 'tipo de documento'),
                             ('pass', 'la contraseña'), ('confirmar', 'confirmar la contraseña')]:
            self.assertRechazado(self.registrar(**{campo: ''}), texto)
        self.assertRechazado(self.registrar(nombre='   '), 'el nombre')   # solo espacios

    def test_reglas_de_la_contrasena(self):
        casos = [('Ab#1x', 'demasiado corta'),               # menos de 10
                 ('Segura#20', 'demasiado corta'),           # 9 caracteres: aún no alcanza
                 ('segura#2026x', 'mayúscula'),
                 ('SEGURA#2026X', 'minúscula'),
                 ('Segura#abcdefg', 'número'),
                 ('Segura2026xyz', 'carácter especial')]
        for clave, texto in casos:
            self.assertRechazado(self.registrar(**{'pass': clave, 'confirmar': clave}), texto)

    def test_confirmacion_debe_coincidir(self):
        self.assertRechazado(self.registrar(confirmar='Otra#2026xyz'), 'no coinciden')

    def test_formato_de_usuario_nombre_y_correo(self):
        self.assertRechazado(self.registrar(user='abcd'), 'de 5 a 20 caracteres')          # 4: muy corto
        self.assertRechazado(self.registrar(user='a' * 21), 'de 5 a 20 caracteres')        # 21: muy largo
        self.assertRechazado(self.registrar(user='con espacio'), 'de 5 a 20 caracteres')
        self.assertRechazado(self.registrar(nombre='Ana123'), 'solo letras')
        self.assertRechazado(self.registrar(apellido='M@ra'), 'solo letras')
        self.assertRechazado(self.registrar(email='sin-arroba'), 'no es válido')

    def test_usuario_y_correo_repetidos(self):
        self.assertRechazado(self.registrar(user='Admin'), 'ya existe')            # 'admin' ya existe
        self.assertRechazado(self.registrar(email='A@a.com'), 'Ya existe una cuenta')

    def test_contrasena_igual_al_usuario_es_rechazada(self):
        self.assertRechazado(self.registrar(user='Segura2026x', **{'pass': 'Segura2026x#', 'confirmar': 'Segura2026x#'}))

    def test_login_trae_los_scripts_y_campos_nuevos(self):
        html = self.client.get('/User/login').content.decode()
        for texto in ['clave.js', 'validar.js', 'name="confirmar"', 'data-clave-nueva',
                      'data-validar', 'font-awesome']:
            self.assertIn(texto, html)

    def test_validador_en_usuarios_del_panel(self):
        self.entrar()
        base = {'username': 'vendedor', 'first_name': 'Vera', 'last_name': 'Vega', 'email': 'v@v.com',
                'is_active': 'on'}
        base['rol'] = 'Cliente'
        for clave in ['Ab#1', 'sinmayuscula#1', 'SINMINUSCULA#1', 'SinNumero#abc', 'SinEspecial123']:
            r = self.client.post('/Usuarios/insertar', dict(base, password1=clave, password2=clave))
            self.assertEqual(r.status_code, 200, clave)
        self.assertFalse(User.objects.filter(username='vendedor').exists())
        r = self.client.post('/Usuarios/insertar', dict(base, password1='Buena#Clave1', password2='Buena#Clave1'))
        self.assertRedirects(r, '/Usuarios/mostrar', fetch_redirect_response=False)

    def test_formulario_de_usuarios_trae_atributos_para_el_js(self):
        self.entrar()
        html = self.client.get('/Usuarios/insertar').content.decode()
        self.assertIn('data-clave-nueva', html)
        self.assertIn('clave.js', html)
        self.assertIn('data-clave-opcional', self.client.get(f'/Usuarios/editar/{self.user.id}').content.decode())

    def test_nombres_de_usuario_del_panel_solo_letras(self):
        self.entrar()
        r = self.client.post('/Usuarios/insertar', {
            'username': 'vend', 'first_name': 'V3ra', 'last_name': 'Vega', 'email': 'v@v.com',
            'rol': 'Cliente', 'password1': 'Buena#Clave1', 'password2': 'Buena#Clave1'})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username='vend').exists())

class UsuariosCrudTests(BaseTest):
    def test_crud_usuarios(self):
        self.entrar()
        r = self.client.post('/Usuarios/insertar', {
            'username': 'vendedor', 'first_name': 'Vera', 'last_name': 'Vega', 'email': 'v@v.com',
            'rol': 'Empleado', 'password1': 'VentasClave#2026', 'password2': 'VentasClave#2026',
            'is_active': 'on'})
        self.assertRedirects(r, '/Usuarios/mostrar', fetch_redirect_response=False)
        u = User.objects.get(username='vendedor')
        self.assertEqual(rol_de(u), EMPLEADO)
        self.assertTrue(u.is_staff)
        r = self.client.post(f'/Usuarios/editar/{u.id}', {
            'username': 'vendedor', 'first_name': 'Verónica', 'last_name': 'Vega', 'email': 'v@v.com',
            'rol': 'Cliente', 'password1': '', 'password2': '', 'is_active': 'on'})
        self.assertRedirects(r, '/Usuarios/mostrar', fetch_redirect_response=False)
        u.refresh_from_db()
        self.assertEqual(u.first_name, 'Verónica')
        self.assertEqual(rol_de(u), CLIENTE)                 # cambiar el rol quita el acceso al panel
        self.assertFalse(u.is_staff)
        self.client.post('/Usuarios/eliminar', {'id': u.id})
        self.assertFalse(User.objects.filter(pk=u.id).exists())

    def test_clave_debil_y_no_coincide(self):
        self.entrar()
        r = self.client.post('/Usuarios/insertar', {
            'username': 'x', 'first_name': 'a', 'last_name': 'b', 'email': 'x@x.com',
            'password1': '123', 'password2': '456'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'no coinciden')

    def test_no_puede_eliminarse_a_si_mismo(self):
        self.entrar()
        self.client.post('/Usuarios/eliminar', {'id': self.user.id})
        self.assertTrue(User.objects.filter(pk=self.user.id).exists())


class ProveedorClienteTests(BaseTest):
    def test_crud_proveedor(self):
        self.entrar()
        datos = {'nombre': 'Prov Dos', 'direccion': 'Calle 2', 'nit': '900-222', 'email': 'd@d.com',
                 'observaciones': '', 'estado': 'Activo'}
        self.assertRedirects(self.client.post('/Proveedor/insertar', datos), '/Proveedor/mostrar',
                             fetch_redirect_response=False)
        p = Proveedor.objects.get(nombre='Prov Dos')
        self.assertEqual(p.nit, '900222')            # se limpió el guion
        datos['nombre'] = 'Prov Dos B'
        self.client.post(f'/Proveedor/editar/{p.id}', datos)
        p.refresh_from_db()
        self.assertEqual(p.nombre, 'Prov Dos B')
        self.client.post('/Proveedor/eliminar', {'id': p.id})
        self.assertFalse(Proveedor.objects.filter(pk=p.id).exists())

    def test_proveedor_validaciones(self):
        self.entrar()
        r = self.client.post('/Proveedor/insertar', {
            'nombre': '', 'direccion': 'x', 'nit': 'abc', 'email': 'malo', 'estado': 'Activo'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'is-invalid')
        r = self.client.post('/Proveedor/insertar', {
            'nombre': 'Otro', 'direccion': 'x', 'nit': '900111', 'email': 'o@o.com', 'estado': 'Activo'})
        self.assertEqual(Proveedor.objects.filter(nit='900111').count(), 1)   # NIT repetido no se guarda

    def test_no_elimina_proveedor_con_productos(self):
        self.entrar()
        self.client.post('/Proveedor/eliminar', {'id': self.proveedor.id})
        self.assertTrue(Proveedor.objects.filter(pk=self.proveedor.id).exists())

    def test_crud_cliente(self):
        self.entrar()
        datos = {'tipo_documento': 'CC', 'documento': '999888', 'nombre': 'Eva', 'apellido': 'Rojas', 'telefono': '3112223344',
                 'email': 'e@e.com', 'direccion': 'Calle 9'}
        self.client.post('/Cliente/insertar', datos)
        c = Cliente.objects.get(documento='999888')
        datos['nombre'] = 'Eva María'
        self.client.post(f'/Cliente/editar/{c.id}', datos)
        c.refresh_from_db()
        self.assertEqual(c.nombre, 'Eva María')
        self.client.post('/Cliente/eliminar', {'id': c.id})
        self.assertFalse(Cliente.objects.filter(pk=c.id).exists())

    def test_cliente_validaciones(self):
        self.entrar()
        r = self.client.post('/Cliente/insertar', {
            'documento': '12ab', 'nombre': 'x', 'apellido': 'y', 'telefono': 'abc'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Cliente.objects.count(), 1)


class ProductoServicioTests(BaseTest):
    def datos_producto(self, **extra):
        d = {'nombre': 'Teclado', 'precio': '50000', 'cantidad': '5', 'fecha': '2026-11-20',
             'proveedor': self.proveedor.id, 'descripcion': 'Teclado mecánico', 'visible': 'on',
             'imagen': imagen()}
        d.update(extra)
        return d

    def test_crear_producto_con_foto(self):
        self.entrar()
        r = self.client.post('/Producto/insertar', self.datos_producto())
        self.assertRedirects(r, '/Producto/mostrar', fetch_redirect_response=False)
        p = Producto.objects.get(nombre='Teclado')
        self.assertTrue(p.foto.endswith('.png'))
        self.assertEqual(p.fecha, date(2026, 11, 20))
        import os
        from django.conf import settings
        self.assertTrue(os.path.exists(os.path.join(settings.MEDIA_ROOT, 'productos', p.foto)))

    def test_producto_exige_foto_y_valida(self):
        self.entrar()
        r = self.client.post('/Producto/insertar', self.datos_producto(imagen=''))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Producto.objects.filter(nombre='Teclado').count(), 0)
        r = self.client.post('/Producto/insertar', self.datos_producto(
            imagen=imagen('malo.png', b'esto no es una imagen')))
        self.assertContains(r, 'no es una imagen válida')
        r = self.client.post('/Producto/insertar', self.datos_producto(
            imagen=imagen('script.html', PNG)))
        self.assertContains(r, 'Formato no permitido')
        r = self.client.post('/Producto/insertar', self.datos_producto(precio='-5', cantidad='-1'))
        self.assertEqual(Producto.objects.filter(nombre='Teclado').count(), 0)

    def test_editar_producto_conserva_o_cambia_foto(self):
        self.entrar()
        self.client.post('/Producto/insertar', self.datos_producto())
        p = Producto.objects.get(nombre='Teclado')
        foto1 = p.foto
        datos = self.datos_producto(nombre='Teclado Pro', imagen='')
        datos.pop('imagen')
        self.client.post(f'/Producto/editar/{p.id}', datos)
        p.refresh_from_db()
        self.assertEqual((p.nombre, p.foto), ('Teclado Pro', foto1))
        self.client.post(f'/Producto/editar/{p.id}', self.datos_producto(nombre='Teclado Pro'))
        p.refresh_from_db()
        self.assertNotEqual(p.foto, foto1)

    def test_eliminar_producto_borra_foto(self):
        self.entrar()
        self.client.post('/Producto/insertar', self.datos_producto())
        p = Producto.objects.get(nombre='Teclado')
        import os
        from django.conf import settings
        ruta = os.path.join(settings.MEDIA_ROOT, 'productos', p.foto)
        self.assertTrue(os.path.exists(ruta))
        self.client.post('/Producto/eliminar', {'id': p.id})
        self.assertFalse(os.path.exists(ruta))

    def test_api_detalle(self):
        self.entrar()
        r = self.client.post('/Producto/api', {'id': self.producto.id})
        self.assertEqual(r.json()['nombre'], 'Mouse')
        self.assertEqual(r.json()['proveedor'], 'Prov Uno')

    def test_crud_servicio(self):
        self.entrar()
        r = self.client.post('/Servicio/insertar', {
            'nombre': 'Asesoría', 'descripcion': 'Asesoramos', 'precio': '', 'visible': 'on',
            'imagen': imagen()})
        self.assertRedirects(r, '/Servicio/mostrar', fetch_redirect_response=False)
        s = Servicio.objects.get(nombre='Asesoría')
        self.assertIsNone(s.precio)
        self.assertContains(self.client.get('/servicios/'), 'Asesoría')       # aparece solo en el sitio
        self.client.post(f'/Servicio/editar/{s.id}', {
            'nombre': 'Asesoría Plus', 'descripcion': 'Más', 'precio': '1000'})  # sin 'visible' = oculto
        s.refresh_from_db()
        self.assertEqual((s.nombre, s.visible), ('Asesoría Plus', False))
        self.assertNotContains(self.client.get('/servicios/'), 'Asesoría Plus')
        self.client.post('/Servicio/eliminar', {'id': s.id})
        self.assertFalse(Servicio.objects.filter(pk=s.id).exists())


class VentasTests(BaseTest):
    def vender(self, **extra):
        d = {'cliente': self.cliente.id, 'observaciones': 'Prueba',
             'producto': [str(self.producto.id)], 'cantidad': ['3']}
        d.update(extra)
        return self.client.post('/Venta/insertar', d)

    def test_venta_descuenta_inventario_y_calcula_total(self):
        self.entrar()
        r = self.vender()
        v = Venta.objects.get()
        self.assertRedirects(r, f'/Venta/detalle/{v.id}', fetch_redirect_response=False)
        self.assertEqual(v.total, 30000)
        self.assertEqual(v.vendedor, self.user)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 7)
        self.assertEqual(DetalleVenta.objects.get().precio_unitario, 10000)
        self.assertContains(self.client.get(f'/Venta/detalle/{v.id}'), '30.000')

    def test_venta_con_varios_productos_y_repetidos(self):
        self.entrar()
        otro = Producto.objects.create(nombre='Cable', precio=2000, cantidad=5, descripcion='c',
                                       proveedor=self.proveedor)
        self.vender(producto=[str(self.producto.id), str(otro.id), str(self.producto.id)],
                    cantidad=['1', '2', '1'])
        v = Venta.objects.get()
        self.assertEqual(v.total, 2 * 10000 + 2 * 2000)
        self.assertEqual(v.detalles.count(), 2)

    def test_no_vende_mas_del_inventario(self):
        self.entrar()
        r = self.vender(cantidad=['99'])
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Solo hay 10 unidades')
        self.assertEqual(Venta.objects.count(), 0)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 10)

    def test_validaciones_de_venta(self):
        self.entrar()
        self.assertEqual(self.vender(producto=[''], cantidad=['']).status_code, 200)        # sin productos
        self.assertEqual(self.vender(cantidad=['0']).status_code, 200)                      # cantidad 0
        self.assertEqual(self.vender(cantidad=['abc']).status_code, 200)                    # no es número
        self.assertEqual(self.vender(cliente='').status_code, 200)                          # sin cliente
        self.assertEqual(Venta.objects.count(), 0)

    def test_editar_venta_solo_cliente_y_observaciones(self):
        self.entrar()
        self.vender()
        v = Venta.objects.get()
        otro = Cliente.objects.create(documento='555', nombre='Ana', apellido='Ríos', telefono='3000000000')
        self.client.post(f'/Venta/editar/{v.id}', {'cliente': otro.id, 'observaciones': 'Corregida'})
        v.refresh_from_db()
        self.assertEqual((v.cliente, v.observaciones, v.total), (otro, 'Corregida', 30000))

    def test_eliminar_venta_devuelve_inventario(self):
        self.entrar()
        self.vender()
        v = Venta.objects.get()
        self.client.post('/Venta/eliminar', {'id': v.id})
        self.assertEqual(Venta.objects.count(), 0)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 10)

    def test_no_elimina_cliente_ni_producto_con_ventas(self):
        self.entrar()
        self.vender()
        self.client.post('/Cliente/eliminar', {'id': self.cliente.id})
        self.client.post('/Producto/eliminar', {'id': self.producto.id})
        self.assertTrue(Cliente.objects.filter(pk=self.cliente.id).exists())
        self.assertTrue(Producto.objects.filter(pk=self.producto.id).exists())

    def test_panel_muestra_resumen(self):
        self.entrar()
        self.vender()
        r = self.client.get('/panel/')
        self.assertContains(r, '30.000')


class MensajesTests(BaseTest):
    def test_listar_y_eliminar_mensajes(self):
        self.entrar()
        m = MensajeContacto.objects.create(nombre='Z', email='z@z.com', mensaje='Mensaje de prueba largo')
        self.assertContains(self.client.get('/Contacto/mostrar'), 'Mensaje de prueba largo')
        self.client.post('/Contacto/eliminar', {'id': m.id})
        self.assertEqual(MensajeContacto.objects.count(), 0)


class DemoTests(BaseTest):
    def test_cargar_demo(self):
        from django.core.management import call_command
        call_command('cargar_demo')
        call_command('cargar_demo')   # se puede repetir sin duplicar
        self.assertEqual(Servicio.objects.count(), 4)
        self.assertEqual(Producto.objects.count(), 9)      # 8 de la papelería + el de prueba
        self.assertEqual(Proveedor.objects.count(), 3)
        self.assertContains(self.client.get('/productos/'), 'Cuaderno argollado')
        self.assertContains(self.client.get('/servicios/'), 'Fotocopias')

    def test_cargar_demo_limpiar_borra_datos_viejos(self):
        from django.core.management import call_command
        Producto.objects.create(nombre='Producto Uno', precio=1, cantidad=1, descripcion='viejo',
                                proveedor=self.proveedor)
        Servicio.objects.create(nombre='Soporte y garantía', descripcion='viejo')
        call_command('cargar_demo', '--limpiar')
        self.assertFalse(Producto.objects.filter(nombre='Producto Uno').exists())
        self.assertFalse(Servicio.objects.filter(nombre='Soporte y garantía').exists())
        self.assertEqual(Servicio.objects.count(), 4)



class RolesYSesionTests(BaseTest):
    DATOS = dict(PERSONALES, user='cliente1', nombre='Carla', apellido='Ruiz', email='c@c.com',
                 **{'pass': 'OtraClave#2026', 'confirmar': 'OtraClave#2026', 'acepto': 'on'})

    def test_registro_exige_aceptar_terminos(self):
        datos = dict(self.DATOS)
        datos.pop('acepto')
        r = self.client.post('/User/registro', datos)
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username='cliente1').exists())
        self.assertContains(r, 'términos y condiciones')

    def test_usuario_normal_va_al_sitio_y_no_al_panel(self):
        self.client.post('/User/registro', self.DATOS)
        nuevo = User.objects.get(username='cliente1')
        self.assertFalse(nuevo.is_staff)
        r = self.client.post('/User/login', {'usu': 'cliente1', 'pass': 'OtraClave#2026'})
        self.assertRedirects(r, '/mi-cuenta/', fetch_redirect_response=False)
        for url in ['/panel/', '/Producto/mostrar', '/Usuarios/mostrar', '/Venta/insertar', '/Contacto/mostrar']:
            r = self.client.get(url)
            self.assertRedirects(r, '/mi-cuenta/', fetch_redirect_response=False)
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/User/login').status_code, 302)
        self.assertEqual(self.client.get('/User/login')['Location'], '/mi-cuenta/')

    def test_personal_va_al_panel(self):
        r = self.client.post('/User/login', {'usu': 'admin', 'pass': 'ClaveSegura#2026'})
        self.assertRedirects(r, '/panel/', fetch_redirect_response=False)
        self.assertEqual(self.client.get('/').status_code, 200)

    def test_raiz_es_el_sitio_publico(self):
        r = self.client.get('/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'carruselInicio')

    def test_panel_tiene_menu_lateral(self):
        self.entrar()
        html = self.client.get('/panel/').content.decode()
        self.assertIn('menu-lateral', html)
        self.assertNotIn('navbar-marca', html)

    def test_sin_cache_y_salir_bloquea_volver(self):
        self.entrar()
        r = self.client.get('/panel/')
        self.assertIn('no-store', r['Cache-Control'])
        self.client.get('/User/salir')
        r = self.client.get('/panel/')
        self.assertEqual(r.status_code, 302)
        self.assertIn('/User/login', r['Location'])

    def test_login_tiene_olvido_y_terminos(self):
        html = self.client.get('/User/login').content.decode()
        self.assertIn('¿Olvidaste tu contraseña?', html)
        self.assertIn('name="acepto"', html)

    def test_recuperar_contrasena(self):
        from django.core import mail
        r = self.client.post('/User/olvide', {'email': 'a@a.com'})
        self.assertRedirects(r, '/User/olvide/enviado', fetch_redirect_response=False)
        self.assertEqual(len(mail.outbox), 1)
        enlace = [l for l in mail.outbox[0].body.splitlines() if '/User/restablecer/' in l][0]
        ruta = '/' + enlace.split('://', 1)[1].split('/', 1)[1]
        r = self.client.get(ruta, follow=True)
        self.assertEqual(r.status_code, 200)
        r = self.client.post(r.request['PATH_INFO'], {'new_password1': 'Nueva#Clave2027', 'new_password2': 'Nueva#Clave2027'})
        self.assertRedirects(r, '/User/restablecer/listo', fetch_redirect_response=False)
        self.assertTrue(User.objects.get(username='admin').check_password('Nueva#Clave2027'))

    def test_terminos_publicos(self):
        self.assertEqual(self.client.get('/terminos/').status_code, 200)


# ===========================================================================
# Requerimientos del proyecto de trimestre: roles, registro completo, compras,
# categorías, paneles y páginas nuevas
# ===========================================================================
class BaseRoles(BaseTest):
    """Crea un usuario por rol (el 'admin' de BaseTest es administrador antiguo, solo is_staff)."""

    def setUp(self):
        super().setUp()
        self.empleado = User.objects.create_user('empleado1', 'e@e.com', 'ClaveSegura#2026',
                                                 first_name='Elena', last_name='Rojas')
        asignar_rol(self.empleado, EMPLEADO)
        self.usuario_cli = User.objects.create_user('cliente1', 'c@c.com', 'ClaveSegura#2026',
                                                    first_name='Carla', last_name='Ruiz')
        asignar_rol(self.usuario_cli, CLIENTE)
        self.ficha = Cliente.objects.create(
            usuario=self.usuario_cli, documento='555666', nombre='Carla', apellido='Ruiz',
            telefono='3007778899', email='c@c.com', direccion='Calle 5 # 6-7')
        self.servicio = Servicio.objects.create(nombre='Anillado', descripcion='Anillado de trabajos',
                                                precio=3500, foto='s.png')

    def entrar_como(self, usuario):
        self.client.logout()
        self.client.login(username=usuario, password='ClaveSegura#2026')


class RolesTests(BaseRoles):
    def test_rol_de_cada_usuario(self):
        self.assertEqual(rol_de(self.user), ADMIN)             # is_staff sin grupo = administrador
        self.assertEqual(rol_de(self.empleado), EMPLEADO)
        self.assertEqual(rol_de(self.usuario_cli), CLIENTE)
        self.assertEqual(set(Group.objects.values_list('name', flat=True)) >= {ADMIN, EMPLEADO, CLIENTE}, True)

    def test_cada_rol_va_a_su_panel_al_ingresar(self):
        for usuario, destino in [('admin', '/panel/'), ('empleado1', '/panel/'), ('cliente1', '/mi-cuenta/')]:
            self.client.logout()
            r = self.client.post('/User/login', {'usu': usuario, 'pass': 'ClaveSegura#2026'})
            self.assertRedirects(r, destino, fetch_redirect_response=False, msg_prefix=usuario)

    def test_empleado_solo_entra_a_sus_modulos(self):
        self.entrar_como('empleado1')
        permitidas = ['/panel/', '/Venta/mostrar', '/Venta/insertar', '/Cliente/mostrar', '/Cliente/insertar',
                      '/Producto/mostrar', '/Servicio/mostrar', '/Servicio/insertar', '/Categoria/mostrar',
                      '/Contacto/mostrar']
        for url in permitidas:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        prohibidas = ['/Usuarios/mostrar', '/Usuarios/insertar', '/Proveedor/mostrar', '/Roles/mostrar',
                      '/Producto/insertar', f'/Producto/editar/{self.producto.id}', '/Categoria/insertar',
                      '/carrito/', '/mi-cuenta/']
        for url in prohibidas:
            r = self.client.get(url)
            self.assertRedirects(r, '/panel/', fetch_redirect_response=False, msg_prefix=url)
        for url in ['/Producto/eliminar', '/Venta/eliminar', '/Cliente/eliminar', '/Servicio/eliminar',
                    '/Contacto/eliminar']:
            r = self.client.post(url, {'id': 1})
            self.assertRedirects(r, '/panel/', fetch_redirect_response=False, msg_prefix=url)

    def test_empleado_no_ve_botones_de_admin(self):
        self.entrar_como('empleado1')
        html = self.client.get('/Producto/mostrar').content.decode()
        self.assertNotIn('/Producto/insertar', html)
        self.assertNotIn('js-eliminar', html)
        menu = self.client.get('/panel/').content.decode()
        self.assertNotIn('/Usuarios/mostrar', menu)
        self.assertNotIn('Roles y permisos', menu)

    def test_cliente_no_entra_al_panel_pero_si_a_su_zona(self):
        self.entrar_como('cliente1')
        for url in ['/panel/', '/panel/datos', '/Venta/mostrar', '/Cliente/mostrar', '/Usuarios/mostrar']:
            r = self.client.get(url)
            self.assertRedirects(r, '/mi-cuenta/', fetch_redirect_response=False, msg_prefix=url)
        for url in ['/mi-cuenta/', '/mi-cuenta/perfil', '/mi-cuenta/pedidos', '/carrito/']:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_admin_ve_roles_y_permisos(self):
        self.entrar()
        r = self.client.get('/Roles/mostrar')
        self.assertContains(r, 'Administrador')
        self.assertContains(r, 'Empleado')
        self.assertContains(r, 'Permisos por módulo')

    def test_zonas_privadas_nuevas_piden_login(self):
        for url in ['/mi-cuenta/', '/mi-cuenta/perfil', '/mi-cuenta/pedidos', '/carrito/', '/Categoria/mostrar',
                    '/Roles/mostrar', '/panel/datos']:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 302, url)
            self.assertIn('/User/login', r['Location'], url)

    def test_cambiar_propio_rol_no_esta_permitido(self):
        self.entrar_como('empleado1')   # el empleado ni siquiera entra a Usuarios
        r = self.client.get(f'/Usuarios/editar/{self.empleado.id}')
        self.assertEqual(r.status_code, 302)
        asignar_rol(self.empleado, ADMIN)
        r = self.client.post(f'/Usuarios/editar/{self.empleado.id}', {
            'username': 'empleado1', 'first_name': 'Elena', 'last_name': 'Rojas', 'email': 'e@e.com',
            'rol': 'Cliente', 'is_active': 'on'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(rol_de(User.objects.get(pk=self.empleado.pk)), ADMIN)


class LoginRequisitosTests(BaseRoles):
    def test_login_con_correo_o_con_usuario(self):
        for texto in ['cliente1', 'CLIENTE1', 'c@c.com', 'C@C.com']:
            self.client.logout()
            r = self.client.post('/User/login', {'usu': texto, 'pass': 'ClaveSegura#2026'})
            self.assertRedirects(r, '/mi-cuenta/', fetch_redirect_response=False, msg_prefix=texto)

    def test_login_valida_campos_vacios_y_longitud(self):
        r = self.client.post('/User/login', {'usu': '', 'pass': ''})
        self.assertContains(r, 'Escriba el usuario')
        r = self.client.post('/User/login', {'usu': 'x' * 41, 'pass': 'abc'})
        self.assertContains(r, 'longitud permitida')
        r = self.client.post('/User/login', {'usu': 'cliente1', 'pass': 'x' * 65})
        self.assertContains(r, 'longitud permitida')

    def test_error_generico_sin_revelar_informacion(self):
        r1 = self.client.post('/User/login', {'usu': 'noexiste', 'pass': 'Cualquiera#123'})
        r2 = self.client.post('/User/login', {'usu': 'cliente1', 'pass': 'Cualquiera#123'})
        for r in (r1, r2):
            self.assertContains(r, 'Usuario o contraseña incorrecta')
        self.assertNotContains(r1, 'no existe')

    def test_login_no_lleva_a_zona_de_otro_rol_con_next(self):
        r = self.client.post('/User/login?next=/Usuarios/mostrar',
                             {'usu': 'cliente1', 'pass': 'ClaveSegura#2026'})
        self.assertRedirects(r, '/mi-cuenta/', fetch_redirect_response=False)

    def test_pagina_de_login_trae_validaciones_en_tiempo_real(self):
        html = self.client.get('/User/login').content.decode()
        for texto in ['data-min="2"', 'data-max="30"', 'data-min="5"', 'data-max="20"', 'data-max="40"',
                      'data-max="12"', 'data-max="50"', 'data-min="10"', 'data-max="64"',
                      'data-verificar="email"', 'data-deshabilitar-boton', 'name="documento"',
                      'name="telefono"', 'name="direccion"', 'name="tipo_documento"',
                      'Mínimo 10 caracteres'.replace('Mínimo 10 caracteres', 'name="confirmar"')]:
            self.assertIn(texto, html)
        # el botón de registro nace deshabilitado; el de ingreso siempre está activo
        self.assertRegex(html, r'<button type="submit" class="boton" disabled>Crear usuario')
        self.assertIn('<button type="submit" class="boton">Iniciar sesión</button>', html)

    def test_js_de_clave_pide_10_caracteres(self):
        from django.contrib.staticfiles import finders
        ruta = finders.find('JS/clave.js')
        self.assertIn('Mínimo 10 caracteres', open(ruta, encoding='utf-8').read())


class RegistroCompletoTests(BaseTest):
    VALIDO = dict(PERSONALES, user='maria01', nombre='María', apellido='Gómez', email='maria@correo.com',
                  **{'pass': 'Segura#2026x', 'confirmar': 'Segura#2026x', 'acepto': 'on'})

    def registrar(self, **cambios):
        return self.client.post('/User/registro', dict(self.VALIDO, **cambios))

    def assertRechazado(self, r, texto):
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username='maria01').exists())
        self.assertContains(r, texto)

    def test_crea_usuario_cliente_y_ficha(self):
        r = self.registrar()
        self.assertRedirects(r, '/User/login', fetch_redirect_response=False)
        u = User.objects.get(username='maria01')
        self.assertEqual(rol_de(u), CLIENTE)
        self.assertFalse(u.is_staff)
        c = Cliente.objects.get(usuario=u)
        self.assertEqual((c.tipo_documento, c.documento, c.telefono, c.direccion),
                         ('CC', '1098765432', '3105551234', 'Calle 10 # 20-30'))

    def test_longitudes_minimas_y_maximas_en_el_servidor(self):
        casos = [
            ('nombre', 'A', 'entre 2 y 30'), ('nombre', 'A' * 31, 'entre 2 y 30'),
            ('apellido', 'B', 'entre 2 y 30'), ('apellido', 'B' * 31, 'entre 2 y 30'),
            ('email', 'a@b.c', 'no es válido'),                      # 5 caracteres y sin dominio válido
            ('email', 'a' * 35 + '@mail.com', 'entre 6 y 40'),
            ('documento', '1234', 'de 5 a 15 dígitos'), ('documento', '1' * 16, 'de 5 a 15 dígitos'),
            ('telefono', '123456', 'de 7 a 12 dígitos'), ('telefono', '1' * 13, 'de 7 a 12 dígitos'),
            ('direccion', 'Cll1', 'entre 5 y 50'), ('direccion', 'C' * 51, 'entre 5 y 50'),
        ]
        for campo, valor, texto in casos:
            self.assertRechazado(self.registrar(**{campo: valor}), texto)
        clave_larga = 'Aa#1' + 'x' * 61
        self.assertRechazado(self.registrar(**{'pass': clave_larga, 'confirmar': clave_larga}), 'más de 64')

    def test_documento_solo_numeros_y_tipo_valido(self):
        self.assertRechazado(self.registrar(documento='12ab56'), 'solo números')
        self.assertRechazado(self.registrar(tipo_documento='XX'), 'tipo de documento')

    def test_documento_duplicado(self):
        Cliente.objects.create(documento='1098765432', nombre='Otro', apellido='Cliente', telefono='3001112233')
        self.assertRechazado(self.registrar(), 'número de documento')

    def test_espacios_en_blanco_no_cuentan_como_dato(self):
        for campo in ('nombre', 'apellido', 'documento', 'telefono', 'direccion', 'email', 'user'):
            r = self.registrar(**{campo: '     '})
            self.assertEqual(r.status_code, 200, campo)
            self.assertFalse(User.objects.filter(username='maria01').exists(), campo)

    def test_no_se_crea_nada_si_algo_falla(self):
        self.registrar(telefono='abc')
        self.assertEqual(User.objects.count(), 1)       # solo el 'admin' de BaseTest
        self.assertEqual(Cliente.objects.count(), 1)

    def test_verificacion_de_duplicados_en_tiempo_real(self):
        r = self.client.get('/User/verificar', {'campo': 'email', 'valor': 'A@a.com'})
        self.assertEqual(r.json()['disponible'], False)
        self.assertIn('registrado', r.json()['mensaje'])
        r = self.client.get('/User/verificar', {'campo': 'email', 'valor': 'libre@correo.com'})
        self.assertEqual(r.json(), {'disponible': True, 'mensaje': ''})
        r = self.client.get('/User/verificar', {'campo': 'user', 'valor': 'ADMIN'})
        self.assertEqual(r.json()['disponible'], False)
        r = self.client.get('/User/verificar', {'campo': 'documento', 'valor': '123456'})
        self.assertEqual(r.json()['disponible'], False)
        r = self.client.get('/User/verificar', {'campo': 'otra', 'valor': 'x'})
        self.assertEqual(r.json()['disponible'], True)
        self.assertEqual(self.client.post('/User/verificar', {}).status_code, 405)


class CompraClienteTests(BaseRoles):
    def setUp(self):
        super().setUp()
        self.entrar_como('cliente1')

    def agregar(self, tipo, pk, cantidad=1):
        return self.client.post('/carrito/agregar', {'tipo': tipo, 'id': pk, 'cantidad': cantidad,
                                                     'volver': '/productos/'})

    def test_visitante_ve_boton_de_ingresar_y_no_puede_comprar(self):
        self.client.logout()
        self.assertContains(self.client.get('/productos/'), 'Ingrese para comprar')
        r = self.client.post('/carrito/agregar', {'tipo': 'producto', 'id': self.producto.id})
        self.assertEqual(r.status_code, 302)
        self.assertIn('/User/login', r['Location'])

    def test_catalogo_muestra_boton_agregar_al_cliente(self):
        self.assertContains(self.client.get('/productos/'), '/carrito/agregar')
        self.assertContains(self.client.get('/servicios/'), 'Solicitar')

    def test_agregar_actualizar_y_quitar(self):
        self.agregar('producto', self.producto.id, 2)
        self.agregar('producto', self.producto.id, 1)                       # se suma: 3
        self.agregar('servicio', self.servicio.id, 1)
        r = self.client.get('/carrito/')
        self.assertContains(r, 'Mouse')
        self.assertContains(r, 'Anillado')
        self.assertContains(r, '33.500')                                    # 3x10.000 + 3.500
        self.client.post('/carrito/actualizar', {'clave': f'p:{self.producto.id}', 'cantidad': '5'})
        self.assertEqual(self.client.session['carrito'][f'p:{self.producto.id}'], 5)
        self.client.post('/carrito/actualizar', {'clave': f'p:{self.producto.id}', 'cantidad': '0'})
        self.assertEqual(self.client.session['carrito'][f'p:{self.producto.id}'], 5)   # 0 no se acepta
        self.client.post('/carrito/quitar', {'clave': f'p:{self.producto.id}'})
        self.assertNotIn(f'p:{self.producto.id}', self.client.session['carrito'])

    def test_no_agrega_mas_de_lo_que_hay_ni_agotados(self):
        self.agregar('producto', self.producto.id, 50)
        self.assertEqual(self.client.session['carrito'][f'p:{self.producto.id}'], 10)
        agotado = Producto.objects.create(nombre='Agotado', precio=100, cantidad=0, descripcion='x',
                                          foto='x.png', proveedor=self.proveedor)
        self.agregar('producto', agotado.id)
        self.assertNotIn(f'p:{agotado.id}', self.client.session['carrito'])

    def test_servicio_sin_precio_no_se_compra_en_linea(self):
        sin_precio = Servicio.objects.create(nombre='A convenir', descripcion='Cotización', foto='s.png')
        self.agregar('servicio', sin_precio.id)
        self.assertEqual(self.client.session.get('carrito', {}), {})

    def test_confirmar_pedido_descuenta_inventario_y_crea_detalle(self):
        self.agregar('producto', self.producto.id, 3)
        self.agregar('servicio', self.servicio.id, 2)
        r = self.client.post('/carrito/confirmar', {'observaciones': 'Retiro en tienda'})
        venta = Venta.objects.get(cliente=self.ficha)
        self.assertRedirects(r, f'/mi-cuenta/pedidos/{venta.id}', fetch_redirect_response=False)
        self.assertEqual((venta.estado, venta.origen, venta.total), ('Pendiente', 'Web', 30000 + 7000))
        self.assertIsNone(venta.vendedor)
        self.assertEqual(venta.detalles.count(), 2)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 7)
        self.assertEqual(self.client.session['carrito'], {})
        self.assertContains(self.client.get(f'/mi-cuenta/pedidos/{venta.id}'), 'Anillado')

    def test_no_confirma_si_el_stock_cambio(self):
        self.agregar('producto', self.producto.id, 8)
        Producto.objects.filter(pk=self.producto.pk).update(cantidad=2)    # alguien más compró
        r = self.client.post('/carrito/confirmar', {})
        self.assertRedirects(r, '/carrito/', fetch_redirect_response=False)
        self.assertEqual(Venta.objects.count(), 0)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 2)

    def test_carrito_vacio_no_se_confirma(self):
        r = self.client.post('/carrito/confirmar', {})
        self.assertRedirects(r, '/carrito/', fetch_redirect_response=False)
        self.assertEqual(Venta.objects.count(), 0)

    def test_sin_ficha_de_cliente_debe_completar_perfil(self):
        nuevo = User.objects.create_user('sinficha', 's@s.com', 'ClaveSegura#2026')
        asignar_rol(nuevo, CLIENTE)
        self.entrar_como('sinficha')
        self.agregar('producto', self.producto.id)
        r = self.client.post('/carrito/confirmar', {})
        self.assertRedirects(r, '/mi-cuenta/perfil', fetch_redirect_response=False)
        r = self.client.post('/mi-cuenta/perfil', dict(PERSONALES, nombre='Sin', apellido='Ficha',
                                                       email='s@s.com'))
        self.assertRedirects(r, '/mi-cuenta/perfil', fetch_redirect_response=False)
        self.assertTrue(Cliente.objects.filter(usuario=nuevo).exists())
        r = self.client.post('/carrito/confirmar', {})
        self.assertEqual(Venta.objects.filter(cliente__usuario=nuevo).count(), 1)

    def test_cancelar_pedido_pendiente_devuelve_inventario(self):
        self.agregar('producto', self.producto.id, 4)
        self.client.post('/carrito/confirmar', {})
        venta = Venta.objects.get()
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 6)
        self.client.post(f'/mi-cuenta/pedidos/{venta.id}/cancelar')
        venta.refresh_from_db(); self.producto.refresh_from_db()
        self.assertEqual((venta.estado, self.producto.cantidad), ('Cancelado', 10))
        self.client.post(f'/mi-cuenta/pedidos/{venta.id}/cancelar')          # segunda vez: no devuelve doble
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 10)

    def test_no_cancela_un_pedido_ya_confirmado(self):
        self.agregar('producto', self.producto.id, 1)
        self.client.post('/carrito/confirmar', {})
        Venta.objects.update(estado='Confirmado')
        venta = Venta.objects.get()
        self.client.post(f'/mi-cuenta/pedidos/{venta.id}/cancelar')
        venta.refresh_from_db()
        self.assertEqual(venta.estado, 'Confirmado')

    def test_un_cliente_no_ve_pedidos_de_otro(self):
        otro = Cliente.objects.create(documento='777888', nombre='Otro', apellido='Cliente', telefono='3001234567')
        ajena = Venta.objects.create(cliente=otro, total=500, estado='Pendiente', origen='Web')
        self.assertEqual(self.client.get(f'/mi-cuenta/pedidos/{ajena.id}').status_code, 404)
        self.client.post(f'/mi-cuenta/pedidos/{ajena.id}/cancelar')
        ajena.refresh_from_db()
        self.assertEqual(ajena.estado, 'Pendiente')
        self.assertNotContains(self.client.get('/mi-cuenta/pedidos'), '#' + str(ajena.id))

    def test_perfil_valida_y_no_permite_documento_ajeno(self):
        Cliente.objects.create(documento='888999', nombre='Otro', apellido='Cliente', telefono='3001234567')
        r = self.client.post('/mi-cuenta/perfil', dict(PERSONALES, documento='888999', nombre='Carla',
                                                       apellido='Ruiz', email='c@c.com'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'número de documento')
        r = self.client.post('/mi-cuenta/perfil', dict(PERSONALES, nombre='C', apellido='Ruiz', email='c@c.com'))
        self.assertContains(r, 'entre 2 y 30')
        r = self.client.post('/mi-cuenta/perfil', dict(PERSONALES, nombre='Carla', apellido='Ruiz',
                                                       email='c@c.com', telefono='3111111111'))
        self.assertRedirects(r, '/mi-cuenta/perfil', fetch_redirect_response=False)
        self.ficha.refresh_from_db()
        self.assertEqual(self.ficha.telefono, '3111111111')

    def test_dashboard_del_cliente(self):
        self.agregar('producto', self.producto.id, 1)
        self.client.post('/carrito/confirmar', {})
        r = self.client.get('/mi-cuenta/')
        self.assertContains(r, 'Panel del cliente')
        self.assertContains(r, 'datos-cliente')
        self.assertContains(r, 'dashboard.js')
        self.assertContains(r, 'Pendiente')


class GestionPedidosTests(BaseRoles):
    def crear_pedido(self, cantidad=3):
        self.entrar_como('cliente1')
        self.client.post('/carrito/agregar', {'tipo': 'producto', 'id': self.producto.id, 'cantidad': cantidad})
        self.client.post('/carrito/confirmar', {})
        return Venta.objects.latest('id')

    def test_empleado_cambia_estado_del_pedido(self):
        venta = self.crear_pedido()
        self.entrar_como('empleado1')
        r = self.client.post('/Venta/estado', {'id': venta.id, 'estado': 'Confirmado'})
        self.assertRedirects(r, f'/Venta/detalle/{venta.id}', fetch_redirect_response=False)
        venta.refresh_from_db()
        self.assertEqual(venta.estado, 'Confirmado')
        self.client.post('/Venta/estado', {'id': venta.id, 'estado': 'Entregado'})
        venta.refresh_from_db()
        self.assertEqual(venta.estado, 'Entregado')
        self.client.post('/Venta/estado', {'id': venta.id, 'estado': 'Inventado'})
        venta.refresh_from_db()
        self.assertEqual(venta.estado, 'Entregado')

    def test_cancelar_desde_el_panel_devuelve_inventario_una_sola_vez(self):
        venta = self.crear_pedido(4)
        self.entrar_como('empleado1')
        self.client.post('/Venta/estado', {'id': venta.id, 'estado': 'Cancelado'})
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 10)
        self.client.post('/Venta/estado', {'id': venta.id, 'estado': 'Cancelado'})
        self.client.post('/Venta/estado', {'id': venta.id, 'estado': 'Pendiente'})   # no se "revive"
        venta.refresh_from_db(); self.producto.refresh_from_db()
        self.assertEqual((venta.estado, self.producto.cantidad), ('Cancelado', 10))
        self.entrar()                                                                  # admin elimina la cancelada
        self.client.post('/Venta/eliminar', {'id': venta.id})
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.cantidad, 10)                                   # sin devolver doble

    def test_eliminar_pedido_web_con_servicio(self):
        self.entrar_como('cliente1')
        self.client.post('/carrito/agregar', {'tipo': 'servicio', 'id': self.servicio.id, 'cantidad': 1})
        self.client.post('/carrito/confirmar', {})
        venta = Venta.objects.get()
        self.entrar()
        self.assertContains(self.client.get(f'/Venta/detalle/{venta.id}'), 'Anillado')
        self.assertEqual(self.client.get('/Venta/mostrar').status_code, 200)
        self.client.post('/Venta/eliminar', {'id': venta.id})
        self.assertFalse(Venta.objects.filter(pk=venta.pk).exists())

    def test_servicio_comprado_no_se_puede_eliminar(self):
        self.entrar_como('cliente1')
        self.client.post('/carrito/agregar', {'tipo': 'servicio', 'id': self.servicio.id})
        self.client.post('/carrito/confirmar', {})
        self.entrar()
        self.client.post('/Servicio/eliminar', {'id': self.servicio.id})
        self.assertTrue(Servicio.objects.filter(pk=self.servicio.pk).exists())

    def test_venta_de_mostrador_queda_entregada(self):
        self.entrar()
        self.client.post('/Venta/insertar', {'cliente': self.cliente.id, 'observaciones': '',
                                             'producto': [self.producto.id], 'cantidad': ['2']})
        venta = Venta.objects.get()
        self.assertEqual((venta.estado, venta.origen), ('Entregado', 'Mostrador'))


class DashboardsTests(BaseRoles):
    def setUp(self):
        super().setUp()
        v = Venta.objects.create(cliente=self.ficha, total=20000, estado='Entregado')
        DetalleVenta.objects.create(venta=v, producto=self.producto, cantidad=2, precio_unitario=10000, subtotal=20000)
        Venta.objects.create(cliente=self.ficha, total=99999, estado='Cancelado')
        Venta.objects.create(cliente=self.ficha, total=5000, estado='Pendiente', origen='Web')

    def test_panel_admin_y_empleado_son_diferentes(self):
        self.entrar()
        html = self.client.get('/panel/').content.decode()
        for texto in ['Panel del administrador', 'Usuarios del sistema', 'Usuarios por rol', 'dashboard.js']:
            self.assertIn(texto, html)
        self.entrar_como('empleado1')
        html = self.client.get('/panel/').content.decode()
        self.assertIn('Panel del empleado', html)
        self.assertNotIn('Usuarios por rol', html)

    def test_json_de_las_graficas(self):
        self.entrar()
        j = self.client.get('/panel/datos').json()
        self.assertTrue(j['ok'])
        self.assertEqual(len(j['ventas_dias']['etiquetas']), 7)
        self.assertEqual(sum(j['ventas_dias']['valores']), 25000)               # la cancelada no cuenta
        self.assertEqual(dict(zip(j['ventas_estado']['etiquetas'], j['ventas_estado']['valores'])),
                         {'Pendiente': 1, 'Entregado': 1, 'Cancelado': 1})
        self.assertEqual(j['top_productos']['etiquetas'], ['Mouse'])
        self.assertIn('usuarios_rol', j)
        self.entrar_como('empleado1')
        self.assertNotIn('usuarios_rol', self.client.get('/panel/datos').json())
        self.entrar_como('cliente1')
        self.assertEqual(self.client.get('/panel/datos').status_code, 302)      # el cliente no entra

    def test_totales_del_panel_ignoran_canceladas(self):
        self.entrar()
        r = self.client.get('/panel/')
        self.assertEqual(r.context['valor_ventas_mes'], 25000)
        self.assertEqual(r.context['pedidos_pendientes'], 1)


class CategoriasYSitioTests(BaseRoles):
    def test_crud_categorias(self):
        self.entrar()
        self.client.post('/Categoria/insertar', {'nombre': 'Escolar', 'descripcion': 'Útiles'})
        cat = Categoria.objects.get(nombre='Escolar')
        r = self.client.post('/Categoria/insertar', {'nombre': 'escolar', 'descripcion': ''})
        self.client.post(f'/Categoria/editar/{cat.id}', {'nombre': 'Escolares', 'descripcion': 'Útiles'})
        cat.refresh_from_db()
        self.assertEqual(cat.nombre, 'Escolares')
        self.client.post('/Categoria/insertar', {'nombre': 'ab', 'descripcion': ''})
        self.assertFalse(Categoria.objects.filter(nombre='ab').exists())        # mínimo 3 caracteres
        self.client.post('/Categoria/eliminar', {'id': cat.id})
        self.assertFalse(Categoria.objects.filter(pk=cat.id).exists())

    def test_eliminar_categoria_deja_productos_sin_categoria(self):
        cat = Categoria.objects.create(nombre='Oficina')
        self.producto.categoria = cat
        self.producto.save()
        self.entrar()
        self.client.post('/Categoria/eliminar', {'id': cat.id})
        self.producto.refresh_from_db()
        self.assertIsNone(self.producto.categoria)

    def test_producto_y_servicio_con_categoria_y_filtro_publico(self):
        escolar = Categoria.objects.create(nombre='Escolar')
        arte = Categoria.objects.create(nombre='Arte')
        self.producto.categoria = escolar
        self.producto.save()
        Producto.objects.create(nombre='Pincel', precio=2000, cantidad=5, descripcion='Pincel fino',
                                foto='x.png', proveedor=self.proveedor, categoria=arte)
        html = self.client.get('/productos/').content.decode()
        self.assertIn('Mouse', html); self.assertIn('Pincel', html)
        self.assertIn('?categoria=%d' % escolar.id, html)
        html = self.client.get('/productos/', {'categoria': escolar.id}).content.decode()
        self.assertIn('Mouse', html); self.assertNotIn('Pincel', html)
        self.assertEqual(self.client.get('/productos/', {'categoria': 'abc'}).status_code, 200)
        self.entrar()
        r = self.client.post('/Producto/insertar', {
            'nombre': 'Regla', 'precio': 1500, 'cantidad': 20, 'fecha': '2026-12-01',
            'proveedor': self.proveedor.id, 'categoria': escolar.id, 'descripcion': 'Regla de 30 cm',
            'visible': 'on', 'imagen': imagen()})
        self.assertRedirects(r, '/Producto/mostrar', fetch_redirect_response=False)
        self.assertEqual(Producto.objects.get(nombre='Regla').categoria, escolar)

    def test_pagina_quienes_somos(self):
        r = self.client.get('/quienes-somos/')
        for texto in ['Quiénes somos', 'Misión', 'Visión', 'valores', 'Honestidad']:
            self.assertContains(r, texto)
        self.assertContains(self.client.get('/'), '/quienes-somos/')              # está en el menú

    def test_footer_con_redes_contacto_y_derechos(self):
        for url in ['/', '/productos/', '/quienes-somos/', '/contacto/']:
            html = self.client.get(url).content.decode()
            for texto in ['fa-facebook', 'fa-instagram', 'fa-whatsapp', 'Todos los derechos reservados',
                          'contacto@puntocreativo.com']:
                self.assertIn(texto, html, url)

    def test_todas_las_paginas_nuevas_cargan(self):
        self.entrar()
        for url in ['/Categoria/mostrar', '/Categoria/insertar', '/Roles/mostrar', '/Usuarios/insertar']:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_sitio_es_responsive_con_bootstrap(self):
        html = self.client.get('/').content.decode()
        self.assertIn('width=device-width', html)
        self.assertIn('bootstrap', html)


class DemoRolesTests(BaseTest):
    def test_cargar_demo_crea_usuarios_por_rol_categorias_y_ventas(self):
        from django.core.management import call_command
        call_command('cargar_demo', verbosity=0)
        self.assertEqual(rol_de(User.objects.get(username='admin_demo')), ADMIN)
        self.assertEqual(rol_de(User.objects.get(username='empleado_demo')), EMPLEADO)
        cli = User.objects.get(username='cliente_demo')
        self.assertEqual(rol_de(cli), CLIENTE)
        self.assertTrue(cli.check_password('Demo#Clave2026'))
        self.assertTrue(Cliente.objects.filter(usuario=cli).exists())
        self.assertGreaterEqual(Categoria.objects.count(), 5)
        self.assertFalse(Producto.objects.exclude(nombre='Mouse').filter(categoria__isnull=True).exists())
        self.assertGreaterEqual(Venta.objects.count(), 6)
        self.assertTrue(Venta.objects.filter(origen='Web').exists())
        total = Venta.objects.count()
        call_command('cargar_demo', verbosity=0)                               # se puede repetir
        self.assertEqual(Venta.objects.count(), total)
        self.assertEqual(User.objects.filter(username__endswith='_demo').count(), 3)
