"""Formularios con validaciones. Cada ModelForm valida los datos ANTES de guardar."""
import re

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from django.core.validators import validate_email

from .models import Categoria, Cliente, MensajeContacto, Producto, Proveedor, Servicio
from .roles import ADMIN, CLIENTE, EMPLEADO, ROLES, asignar_rol, rol_de
from .utils import validar_imagen
from .validators import (LIMITES, MSG_DOCUMENTO, MSG_NOMBRE, MSG_TELEFONO, MSG_USUARIO,
                         PATRON_DOCUMENTO, PATRON_NOMBRE, PATRON_TELEFONO, PATRON_USUARIO)


class BootstrapMixin:
    """Le pone las clases de Bootstrap a todos los campos del formulario."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            w = campo.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs['class'] = 'form-check-input'
            elif isinstance(w, forms.Select):
                w.attrs['class'] = 'form-select'
            else:
                w.attrs['class'] = 'form-control'
            w.attrs.setdefault('placeholder', campo.label or '')

    def full_clean(self):
        super().full_clean()
        # Los campos con error se marcan en rojo (clase is-invalid de Bootstrap)
        for nombre in (self._errors or {}):
            if nombre in self.fields:
                w = self.fields[nombre].widget
                w.attrs['class'] = w.attrs.get('class', '') + ' is-invalid'


def solo_numeros(valor, etiqueta):
    if not re.fullmatch(r'[0-9]+', valor):
        raise ValidationError(f'{etiqueta} solo debe contener números.')
    return valor


def telefono_valido(valor):
    if valor and not re.fullmatch(r'[0-9+() -]{7,20}', valor):
        raise ValidationError('Escriba un teléfono válido (7 a 20 dígitos).')
    return valor


class ProveedorForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ['nombre', 'direccion', 'nit', 'email', 'observaciones', 'estado']

    def clean_nombre(self):
        return self.cleaned_data['nombre'].strip()

    def clean_nit(self):
        nit = self.cleaned_data['nit'].strip().replace('-', '')
        return solo_numeros(nit, 'El NIT')


class CategoriaForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion']

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise ValidationError('El nombre debe tener al menos 3 caracteres.')
        return nombre


class ClienteForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['tipo_documento', 'documento', 'nombre', 'apellido', 'telefono', 'email', 'direccion']

    def clean_documento(self):
        return solo_numeros(self.cleaned_data['documento'].strip(), 'El documento')

    def clean_telefono(self):
        return telefono_valido(self.cleaned_data['telefono'].strip())


class _FormConImagen(BootstrapMixin, forms.ModelForm):
    """Base para Producto y Servicio: agrega el campo 'imagen' (la foto)."""
    imagen = forms.FileField(label='Foto', required=False,
                             widget=forms.ClearableFileInput(attrs={'accept': 'image/*'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # La foto es obligatoria al crear; al editar es opcional (se conserva la anterior).
        self.fields['imagen'].required = not (self.instance and self.instance.pk)
        self.fields['imagen'].widget.attrs['class'] = 'form-control'

    def clean_imagen(self):
        archivo = self.cleaned_data.get('imagen')
        if archivo:
            validar_imagen(archivo)
        return archivo


class ProductoForm(_FormConImagen):
    class Meta:
        model = Producto
        fields = ['nombre', 'precio', 'cantidad', 'fecha', 'proveedor', 'categoria', 'descripcion',
                  'visible']
        widgets = {'fecha': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo proveedores activos (o el que ya tenía el producto)
        activos = Proveedor.objects.filter(estado='Activo')
        if self.instance and self.instance.pk:
            activos = Proveedor.objects.filter(estado='Activo') | Proveedor.objects.filter(
                pk=self.instance.proveedor_id)
        self.fields['proveedor'].queryset = activos.distinct()
        self.fields['proveedor'].empty_label = 'Seleccione un proveedor'
        self.fields['categoria'].empty_label = 'Sin categoría'
        self.order_fields(['nombre', 'precio', 'cantidad', 'fecha', 'proveedor', 'categoria',
                           'imagen', 'descripcion', 'visible'])


class ServicioForm(_FormConImagen):
    class Meta:
        model = Servicio
        fields = ['nombre', 'precio', 'categoria', 'descripcion', 'visible']
        widgets = {'descripcion': forms.Textarea(attrs={'rows': 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['categoria'].empty_label = 'Sin categoría'
        self.order_fields(['nombre', 'precio', 'categoria', 'imagen', 'descripcion', 'visible'])


class VentaForm(BootstrapMixin, forms.Form):
    """Solo los datos generales; los productos se leen aparte en la vista."""
    cliente = forms.ModelChoiceField(queryset=Cliente.objects.all(), label='Cliente',
                                     empty_label='Seleccione un cliente')
    observaciones = forms.CharField(label='Observaciones', required=False, max_length=255)


class ContactoForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = MensajeContacto
        fields = ['nombre', 'email', 'telefono', 'mensaje']
        widgets = {'mensaje': forms.Textarea(attrs={'rows': 5})}

    def clean_telefono(self):
        return telefono_valido(self.cleaned_data['telefono'].strip())

    def clean_mensaje(self):
        mensaje = self.cleaned_data['mensaje'].strip()
        if len(mensaje) < 10:
            raise ValidationError('El mensaje debe tener al menos 10 caracteres.')
        return mensaje



class NombresMixin:
    """Valida que nombre y apellido tengan solo letras."""

    def _limpiar_nombre(self, campo):
        valor = self.cleaned_data[campo].strip()
        if not PATRON_NOMBRE.match(valor):
            raise ValidationError(MSG_NOMBRE)
        return valor

    def clean_first_name(self):
        return self._limpiar_nombre('first_name')

    def clean_last_name(self):
        return self._limpiar_nombre('last_name')


class RolMixin:
    """Campo 'rol' (Administrador / Empleado / Cliente) para los formularios de usuarios del panel."""

    def _agregar_rol(self, inicial=None):
        self.fields['rol'] = forms.ChoiceField(
            label='Rol', choices=[(r, r) for r in ROLES], initial=inicial or CLIENTE)
        self.fields['rol'].widget.attrs['class'] = 'form-select'
        self.order_fields(['username', 'first_name', 'last_name', 'email', 'rol',
                           'password1', 'password2', 'is_active'])

    def _guardar_rol(self, usuario):
        asignar_rol(usuario, self.cleaned_data['rol'])


class UsuarioCrearForm(NombresMixin, RolMixin, BootstrapMixin, forms.ModelForm):
    password1 = forms.CharField(label='Contraseña', widget=forms.PasswordInput(
        attrs={'data-clave-nueva': '1', 'data-confirmar': 'id_password2',
               'autocomplete': 'new-password'}))
    password2 = forms.CharField(label='Confirmar contraseña', widget=forms.PasswordInput(
        attrs={'autocomplete': 'new-password'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'is_active']
        labels = {'username': 'Usuario', 'first_name': 'Nombre', 'last_name': 'Apellido',
                  'email': 'Correo', 'is_active': 'Usuario activo'}
        help_texts = {'username': ''}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nombre in ('first_name', 'last_name', 'email'):
            self.fields[nombre].required = True
        self.fields['is_active'].initial = True
        self._agregar_rol(CLIENTE)

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Ya existe un usuario con ese correo electrónico.')
        return email

    def clean(self):
        datos = super().clean()
        p1, p2 = datos.get('password1'), datos.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Las contraseñas no coinciden.')
        elif p1:
            temporal = User(username=datos.get('username', ''), email=datos.get('email', ''),
                            first_name=datos.get('first_name', ''),
                            last_name=datos.get('last_name', ''))
            try:
                validate_password(p1, temporal)
            except ValidationError as e:
                self.add_error('password1', e)
        return datos

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.set_password(self.cleaned_data['password1'])
        if commit:
            usuario.save()
            self._guardar_rol(usuario)
        return usuario


class UsuarioEditarForm(NombresMixin, RolMixin, BootstrapMixin, forms.ModelForm):
    password1 = forms.CharField(label='Nueva contraseña (opcional)', required=False,
                                widget=forms.PasswordInput(
                                    attrs={'data-clave-nueva': '1', 'data-clave-opcional': '1',
                                           'data-confirmar': 'id_password2',
                                           'autocomplete': 'new-password'}))
    password2 = forms.CharField(label='Confirmar nueva contraseña', required=False,
                                widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'is_active']
        labels = {'username': 'Usuario', 'first_name': 'Nombre', 'last_name': 'Apellido',
                  'email': 'Correo', 'is_active': 'Usuario activo'}
        help_texts = {'username': ''}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nombre in ('first_name', 'last_name', 'email'):
            self.fields[nombre].required = True
        self._agregar_rol(rol_de(self.instance) if self.instance.pk else CLIENTE)

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError('Ya existe un usuario con ese correo electrónico.')
        return email

    def clean(self):
        datos = super().clean()
        p1, p2 = datos.get('password1'), datos.get('password2')
        if p1 or p2:
            if p1 != p2:
                self.add_error('password2', 'Las contraseñas no coinciden.')
            else:
                try:
                    validate_password(p1, self.instance)
                except ValidationError as e:
                    self.add_error('password1', e)
        return datos

    def save(self, commit=True):
        usuario = super().save(commit=False)
        if self.cleaned_data.get('password1'):
            usuario.set_password(self.cleaned_data['password1'])
        if commit:
            usuario.save()
            self._guardar_rol(usuario)
        return usuario


# ---------------------------------------------------------------------------
# Datos personales del cliente (registro en el sitio y "Mi perfil")
# ---------------------------------------------------------------------------
class DatosPersonalesMixin:
    """Validaciones de longitud, formato y duplicados compartidas por registro y perfil.

    Cada campo se lee con required=False para poder dar un mensaje claro por campo.
    Si se pasa `usuario_actual`, los duplicados ignoran al propio usuario (perfil).
    """
    usuario_actual = None

    def _texto(self, campo, articulo):
        valor = (self.cleaned_data.get(campo) or '').strip()
        if not valor:
            raise ValidationError(f'Debe escribir {articulo}.')
        return valor

    def _largo(self, valor, clave, etiqueta):
        minimo, maximo = LIMITES[clave]
        if not minimo <= len(valor) <= maximo:
            raise ValidationError(f'{etiqueta} debe tener entre {minimo} y {maximo} caracteres.')

    def _nombre(self, campo, articulo, etiqueta):
        valor = self._texto(campo, articulo)
        self._largo(valor, campo, etiqueta)
        if not PATRON_NOMBRE.match(valor):
            raise ValidationError(f'{etiqueta}: {MSG_NOMBRE}')
        return valor

    def clean_nombre(self):
        return self._nombre('nombre', 'el nombre', 'El nombre')

    def clean_apellido(self):
        return self._nombre('apellido', 'el apellido', 'El apellido')

    def clean_tipo_documento(self):
        valor = (self.cleaned_data.get('tipo_documento') or '').strip()
        if valor not in dict(Cliente.TIPOS_DOCUMENTO):
            raise ValidationError('Seleccione el tipo de documento.')
        return valor

    def clean_documento(self):
        valor = self._texto('documento', 'el número de documento')
        if not PATRON_DOCUMENTO.match(valor):
            raise ValidationError(MSG_DOCUMENTO)
        otros = Cliente.objects.filter(documento=valor)
        if self.usuario_actual is not None:
            otros = otros.exclude(usuario=self.usuario_actual)
        if otros.exists():
            raise ValidationError('Ya existe una cuenta registrada con ese número de documento.')
        return valor

    def clean_email(self):
        valor = self._texto('email', 'el correo electrónico').lower()
        try:
            validate_email(valor)
        except ValidationError:
            raise ValidationError('El correo electrónico no es válido.')
        self._largo(valor, 'email', 'El correo electrónico')
        otros = User.objects.filter(email__iexact=valor)
        if self.usuario_actual is not None:
            otros = otros.exclude(pk=self.usuario_actual.pk)
        if otros.exists():
            raise ValidationError('Ya existe una cuenta con ese correo electrónico.')
        return valor

    def clean_telefono(self):
        valor = self._texto('telefono', 'el teléfono')
        if not PATRON_TELEFONO.match(valor):
            raise ValidationError(MSG_TELEFONO)
        return valor

    def clean_direccion(self):
        valor = self._texto('direccion', 'la dirección de residencia')
        self._largo(valor, 'direccion', 'La dirección')
        return valor


class RegistroForm(DatosPersonalesMixin, forms.Form):
    """Registro público de clientes. Repite en el servidor TODAS las validaciones del JavaScript."""
    nombre = forms.CharField(required=False)
    apellido = forms.CharField(required=False)
    tipo_documento = forms.CharField(required=False)
    documento = forms.CharField(required=False)
    user = forms.CharField(required=False)
    email = forms.CharField(required=False)
    telefono = forms.CharField(required=False)
    direccion = forms.CharField(required=False)
    clave = forms.CharField(required=False, strip=False)
    confirmar = forms.CharField(required=False, strip=False)
    acepto = forms.CharField(required=False)

    def clean_user(self):
        valor = self._texto('user', 'el usuario')
        if not PATRON_USUARIO.match(valor):
            raise ValidationError(MSG_USUARIO)
        if User.objects.filter(username__iexact=valor).exists():
            raise ValidationError('Ese nombre de usuario ya existe.')
        return valor

    def clean_acepto(self):
        if self.cleaned_data.get('acepto') != 'on':
            raise ValidationError('Debe aceptar los términos y condiciones.')
        return 'on'

    def clean(self):
        datos = super().clean()
        clave = self.data.get('clave', '')
        confirmar = self.data.get('confirmar', '')
        if not clave:
            self.add_error('clave', 'Debe escribir la contraseña.')
        else:
            if len(clave) > LIMITES['clave'][1]:
                self.add_error('clave', f'La contraseña no puede tener más de {LIMITES["clave"][1]} caracteres.')
            else:
                temporal = User(username=datos.get('user', ''), email=datos.get('email', ''),
                                first_name=datos.get('nombre', ''), last_name=datos.get('apellido', ''))
                try:
                    validate_password(clave, temporal)
                except ValidationError as e:
                    self.add_error('clave', e)
        if not confirmar:
            self.add_error('confirmar', 'Debe confirmar la contraseña.')
        elif clave and clave != confirmar:
            self.add_error('confirmar', 'Las contraseñas no coinciden.')
        return datos


class PerfilClienteForm(DatosPersonalesMixin, BootstrapMixin, forms.Form):
    """Datos personales del cliente (pantalla 'Mi perfil')."""
    nombre = forms.CharField(label='Nombres', required=False, max_length=LIMITES['nombre'][1])
    apellido = forms.CharField(label='Apellidos', required=False, max_length=LIMITES['apellido'][1])
    tipo_documento = forms.ChoiceField(label='Tipo de documento', choices=Cliente.TIPOS_DOCUMENTO, required=False)
    documento = forms.CharField(label='Número de documento', required=False, max_length=LIMITES['documento'][1])
    email = forms.CharField(label='Correo electrónico', required=False, max_length=LIMITES['email'][1])
    telefono = forms.CharField(label='Teléfono', required=False, max_length=LIMITES['telefono'][1])
    direccion = forms.CharField(label='Dirección de residencia', required=False, max_length=LIMITES['direccion'][1])

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuario_actual = usuario
