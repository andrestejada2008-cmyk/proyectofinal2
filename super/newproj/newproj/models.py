import datetime

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.templatetags.static import static
from django.utils import timezone


class Categoria(models.Model):
    """Categorías para organizar productos y servicios."""
    nombre = models.CharField('Nombre', max_length=60, unique=True)
    descripcion = models.CharField('Descripción', max_length=150, blank=True)

    class Meta:
        db_table = 'categoria'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Proveedor(models.Model):
    ESTADOS = [('Activo', 'Activo'), ('Inactivo', 'Inactivo')]

    nombre = models.CharField('Nombre', max_length=150)
    direccion = models.CharField('Dirección', max_length=150)
    nit = models.CharField('NIT', max_length=20, unique=True)
    email = models.EmailField('Correo', max_length=50)
    observaciones = models.CharField('Observaciones', max_length=255, blank=True)
    estado = models.CharField('Estado', max_length=10, choices=ESTADOS, default='Activo')

    class Meta:
        db_table = 'proveedor'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    nombre = models.CharField('Nombre', max_length=30)
    precio = models.BigIntegerField('Precio', validators=[MinValueValidator(1)])
    foto = models.CharField('Foto', max_length=100, blank=True)
    cantidad = models.BigIntegerField('Cantidad', validators=[MinValueValidator(0)])
    descripcion = models.CharField('Descripción', max_length=150)
    fecha = models.DateField('Fecha', default=datetime.date.today)
    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT, verbose_name='Proveedor')
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True,
                                  verbose_name='Categoría')
    visible = models.BooleanField('Mostrar en el sitio web', default=True)

    class Meta:
        db_table = 'producto'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

    @property
    def foto_url(self):
        if self.foto:
            return static('IMG/productos/' + self.foto)
        return ''


class Servicio(models.Model):
    nombre = models.CharField('Nombre', max_length=60)
    descripcion = models.TextField('Descripción', max_length=500)
    precio = models.BigIntegerField('Precio (opcional)', null=True, blank=True,
                                    validators=[MinValueValidator(0)])
    foto = models.CharField('Foto', max_length=100, blank=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True,
                                  verbose_name='Categoría')
    visible = models.BooleanField('Mostrar en el sitio web', default=True)

    class Meta:
        db_table = 'servicio'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

    @property
    def foto_url(self):
        if self.foto:
            return static('IMG/servicios/' + self.foto)
        return ''


class Cliente(models.Model):
    TIPOS_DOCUMENTO = [('CC', 'Cédula de ciudadanía'), ('CE', 'Cédula de extranjería'),
                       ('TI', 'Tarjeta de identidad'), ('PP', 'Pasaporte'), ('NIT', 'NIT')]

    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, blank=True, related_name='cliente',
                                   verbose_name='Usuario de la cuenta')
    tipo_documento = models.CharField('Tipo de documento', max_length=3,
                                      choices=TIPOS_DOCUMENTO, default='CC')
    documento = models.CharField('Documento', max_length=20, unique=True)
    nombre = models.CharField('Nombre', max_length=60)
    apellido = models.CharField('Apellido', max_length=60)
    telefono = models.CharField('Teléfono', max_length=20)
    email = models.EmailField('Correo', max_length=60, blank=True)
    direccion = models.CharField('Dirección', max_length=150, blank=True)

    class Meta:
        db_table = 'cliente'
        ordering = ['nombre', 'apellido']

    def __str__(self):
        return self.nombre_completo

    @property
    def nombre_completo(self):
        return f'{self.nombre} {self.apellido}'


class Venta(models.Model):
    ESTADOS = [('Pendiente', 'Pendiente'), ('Confirmado', 'Confirmado'),
               ('En preparación', 'En preparación'), ('Entregado', 'Entregado'),
               ('Cancelado', 'Cancelado')]
    ORIGENES = [('Mostrador', 'Mostrador'), ('Web', 'Sitio web')]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, verbose_name='Cliente')
    vendedor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                 null=True, blank=True, verbose_name='Vendedor')
    fecha = models.DateTimeField('Fecha', default=timezone.now)
    total = models.BigIntegerField('Total', default=0)
    observaciones = models.CharField('Observaciones', max_length=255, blank=True)
    estado = models.CharField('Estado', max_length=15, choices=ESTADOS, default='Entregado')
    origen = models.CharField('Origen', max_length=10, choices=ORIGENES, default='Mostrador')

    class Meta:
        db_table = 'venta'
        ordering = ['-fecha', '-id']

    def __str__(self):
        return f'Venta #{self.pk}'


class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, null=True, blank=True)
    servicio = models.ForeignKey(Servicio, on_delete=models.PROTECT, null=True, blank=True)
    cantidad = models.PositiveIntegerField('Cantidad')
    precio_unitario = models.BigIntegerField('Precio unitario')
    subtotal = models.BigIntegerField('Subtotal')

    class Meta:
        db_table = 'detalleventa'

    def __str__(self):
        return f'{self.cantidad} x {self.nombre_item}'

    @property
    def nombre_item(self):
        return self.producto.nombre if self.producto_id else self.servicio.nombre

    @property
    def tipo_item(self):
        return 'Producto' if self.producto_id else 'Servicio'


class MensajeContacto(models.Model):
    nombre = models.CharField('Nombre', max_length=80)
    email = models.EmailField('Correo', max_length=80)
    telefono = models.CharField('Teléfono', max_length=20, blank=True)
    mensaje = models.TextField('Mensaje', max_length=1000)
    fecha = models.DateTimeField('Fecha', default=timezone.now)

    class Meta:
        db_table = 'mensajecontacto'
        ordering = ['-fecha']

    def __str__(self):
        return f'{self.nombre} ({self.fecha:%d/%m/%Y})'
