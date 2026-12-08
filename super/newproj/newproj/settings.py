"""
Configuración del proyecto newproj (Django 5.0 + MySQL/MariaDB de XAMPP).

IMPORTANTE: el entregable NO permite usar el módulo administrativo de Django,
por eso 'django.contrib.admin' NO está en INSTALLED_APPS.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-v^y_*imq*jqs^w&&-tpuxl02y_ct0&=#b&3km=y1=x+w$kabcw'

DEBUG = True

ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'newproj',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'newproj.middleware.AccesoPanelMiddleware',
    'newproj.middleware.SinCacheMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'newproj.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'newproj' / 'Templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'newproj.context.empresa',
            ],
        },
    },
]

WSGI_APPLICATION = 'newproj.wsgi.application'


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'proyecto_django',
        'USER': 'root',
        'PASSWORD': '',
        'HOST': '127.0.0.1',
        'PORT': '3306',
        'OPTIONS': {
            'charset': 'utf8mb4',
        },
    }
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 10}},
    # Mayúscula + minúscula + número + carácter especial (ver newproj/validators.py)
    {'NAME': 'newproj.validators.ClaveFuerteValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'es-co'
TIME_ZONE = 'America/Bogota'
USE_I18N = True

USE_TZ = False


STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'newproj' / 'Public']

MEDIA_ROOT = BASE_DIR / 'newproj' / 'Public' / 'IMG'

LOGIN_URL = '/User/login'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/User/login'

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'Papelería Punto Creativo <no-responder@puntocreativo.com>'
PASSWORD_RESET_TIMEOUT = 3600

PERMITIR_REGISTRO_PUBLICO = True

EMPRESA = {
    'nombre': 'Papelería Punto Creativo',
    'eslogan': 'Todo para tu estudio, tu oficina y tu creatividad',
    'descripcion': (
        'Somos una papelería y copistería de barrio con más de 10 años acompañando a '
        'estudiantes, familias y empresas. Ofrecemos útiles escolares y de oficina, '
        'fotocopias, impresiones y mucho más, con atención cercana y precios justos.'
    ),
    'direccion': 'Carrera 45 # 52-18, Centro, Medellín, Antioquia',
    'telefono': '+57 310 555 0142',
    'email': 'contacto@puntocreativo.com',
    'horario': 'Lunes a sábado de 7:30 a.m. a 7:00 p.m.',
    'logo': 'IMG/logo.svg',
    'mision': (
        'Ofrecer a estudiantes, familias y empresas útiles escolares, de oficina y servicios de '
        'copistería de calidad, con atención cercana, precios justos y entregas oportunas.'
    ),
    'vision': (
        'Ser, para 2030, la papelería de referencia del Valle de Aburrá, reconocida por su '
        'servicio, su variedad y su compromiso con la comunidad y el medio ambiente.'
    ),
    'valores': ['Honestidad', 'Servicio al cliente', 'Responsabilidad', 'Creatividad', 'Compromiso ambiental'],
    'historia': (
        'Nacimos hace más de 10 años como un pequeño local de barrio en el centro de Medellín. '
        'Hoy atendemos a cientos de clientes cada semana, en el local y ahora también desde nuestro sitio web.'
    ),
    # Redes sociales: cambie los enlaces por los perfiles reales de la empresa
    'redes': [
        {'nombre': 'Facebook', 'icono': 'fa-facebook', 'url': 'https://www.facebook.com/'},
        {'nombre': 'Instagram', 'icono': 'fa-instagram', 'url': 'https://www.instagram.com/'},
        {'nombre': 'WhatsApp', 'icono': 'fa-whatsapp', 'url': 'https://wa.me/573105550142'},
        {'nombre': 'YouTube', 'icono': 'fa-youtube-play', 'url': 'https://www.youtube.com/'},
    ],
}
