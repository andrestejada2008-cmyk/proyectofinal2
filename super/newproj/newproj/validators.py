"""Reglas de contraseña segura (las mismas que muestra el JavaScript en pantalla).

Mínimo 10 caracteres (lo valida MinimumLengthValidator de Django) + estas cuatro:
una mayúscula, una minúscula, un número y un carácter especial.
"""
import re

from django.core.exceptions import ValidationError


def reglas_clave(clave):
    """Devuelve qué reglas cumple la contraseña: {nombre_regla: True/False}."""
    return {
        'longitud': len(clave) >= 10,
        'mayuscula': any(c.isupper() for c in clave),
        'minuscula': any(c.islower() for c in clave),
        'numero': any(c.isdecimal() for c in clave),
        # especial = ni letra, ni número, ni espacio (el guion bajo cuenta como especial)
        'especial': bool(re.search(r'[^\w\s]|_', clave)),
    }


class ClaveFuerteValidator:
    """Se activa en settings.py -> AUTH_PASSWORD_VALIDATORS."""

    def validate(self, password, user=None):
        r = reglas_clave(password)
        errores = []
        if not r['mayuscula']:
            errores.append(ValidationError('La contraseña debe tener al menos una letra mayúscula.',
                                           code='sin_mayuscula'))
        if not r['minuscula']:
            errores.append(ValidationError('La contraseña debe tener al menos una letra minúscula.',
                                           code='sin_minuscula'))
        if not r['numero']:
            errores.append(ValidationError('La contraseña debe tener al menos un número.',
                                           code='sin_numero'))
        if not r['especial']:
            errores.append(ValidationError(
                'La contraseña debe tener al menos un carácter especial (por ejemplo ! @ # $ % &).',
                code='sin_especial'))
        if errores:
            raise ValidationError(errores)

    def get_help_text(self):
        return ('Mínimo 10 caracteres, con una mayúscula, una minúscula, '
                'un número y un carácter especial.')


# ---- Otras validaciones usadas por el registro y los formularios de usuario ----
# Longitudes (mínimo, máximo) de cada campo del registro. Se usan en el servidor (forms.py)
# y se envían al navegador (data-min / data-max) para la validación en tiempo real.
LIMITES = {
    # Justificación de cada límite (mínimo, máximo):
    'nombre': (2, 30),      # hay nombres de 2 letras ("Li", "Jo"); 30 cubre nombres compuestos
    'apellido': (2, 30),    # igual que nombres; cubre apellidos compuestos
    'user': (5, 20),        # menos de 5 es fácil de adivinar; más de 20 es incómodo de escribir
    'email': (6, 40),       # el correo más corto posible es a@b.co (6); 40 alcanza para correos reales
    'documento': (5, 15),   # cédulas y NIT colombianos tienen entre 5 y 15 dígitos (pasaportes incluidos)
    'telefono': (7, 12),    # fijo local = 7 dígitos; celular con indicativo de país = 12
    'direccion': (5, 50),   # "Cl 1 2" es lo más corto útil; 50 cubre direcciones con barrio y apartamento
    'clave': (10, 64),      # 10 por requisito del proyecto; 64 evita abusos y es el límite del campo
}

PATRON_USUARIO = re.compile(r'^[A-Za-z0-9._-]{5,20}$')
PATRON_NOMBRE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ' -]{1,29}$")

MSG_USUARIO = 'El usuario debe tener de 5 a 20 caracteres: letras, números y . _ - (sin espacios).'
MSG_NOMBRE = 'Escriba solo letras (de 2 a 30 caracteres). No se permiten números ni símbolos.'
PATRON_DOCUMENTO = re.compile(r'^[0-9]{5,15}$')
PATRON_TELEFONO = re.compile(r'^[0-9]{7,12}$')
MSG_DOCUMENTO = 'El número de documento debe tener solo números (de 5 a 15 dígitos).'
MSG_TELEFONO = 'El teléfono debe tener solo números (de 7 a 12 dígitos).'
