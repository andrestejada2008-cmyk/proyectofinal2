"""Funciones de ayuda para guardar y borrar las fotos de productos y servicios."""
import os
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage

EXTENSIONES = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
TAMANO_MAXIMO = 2 * 1024 * 1024  # 2 MB


def validar_imagen(archivo):
    """Valida extensión, tamaño y que el contenido sea realmente una imagen."""
    ext = os.path.splitext(archivo.name)[1].lower()
    if ext not in EXTENSIONES:
        raise ValidationError('Formato no permitido. Use JPG, PNG, GIF o WEBP.')
    if archivo.size > TAMANO_MAXIMO:
        raise ValidationError('La imagen es muy pesada. El máximo permitido es 2 MB.')
    cabecera = archivo.read(12)
    archivo.seek(0)
    es_imagen = (
        cabecera.startswith(b'\xff\xd8\xff')                              # JPG
        or cabecera.startswith(b'\x89PNG\r\n\x1a\n')                       # PNG
        or cabecera.startswith((b'GIF87a', b'GIF89a'))                     # GIF
        or (cabecera[:4] == b'RIFF' and cabecera[8:12] == b'WEBP')         # WEBP
    )
    if not es_imagen:
        raise ValidationError('El archivo no es una imagen válida.')
    return archivo


def _almacen(carpeta):
    return FileSystemStorage(location=os.path.join(settings.MEDIA_ROOT, carpeta))


def guardar_imagen(archivo, carpeta):
    """Guarda la foto en Public/IMG/<carpeta>/ con un nombre único y devuelve ese nombre."""
    ext = os.path.splitext(archivo.name)[1].lower()
    nombre = uuid.uuid4().hex + ext
    return _almacen(carpeta).save(nombre, archivo)


def borrar_imagen(nombre, carpeta):
    """Borra la foto del disco (si existe)."""
    if nombre:
        _almacen(carpeta).delete(nombre)
