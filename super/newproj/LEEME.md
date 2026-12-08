# Papeleria Punto Creativo - Proyecto Django + XAMPP (MySQL)

## Puesta en marcha (una sola vez)
1. XAMPP: iniciar MySQL (puerto 3307). En phpMyAdmin crear la base **proyecto_django** (utf8mb4_general_ci).
2. Terminal en esta carpeta (donde esta manage.py) con el entorno (aiko) activo:
       pip install -r requirements.txt
       python manage.py migrate
       python manage.py createsuperuser      (crea su usuario para entrar al panel)
       python manage.py cargar_demo          (opcional: datos de ejemplo de la papeleria)
       python manage.py runserver
3. Sitio web: http://127.0.0.1:8000/   -   Ingresar: http://127.0.0.1:8000/User/login

Si ya habia cargado los datos de ejemplo anteriores ("Producto Uno", etc.):
       python manage.py cargar_demo --limpiar

## Donde cambiar los datos del negocio
* newproj/settings.py -> bloque EMPRESA (nombre, slogan, telefono, direccion, horario...).
* Logo: newproj/Public/IMG/logo.svg
* Colores corporativos: variables al inicio de newproj/Public/CSS/style.css
* Textos del carrusel: newproj/Templates/Sitio/inicio.html
* Si su XAMPP usa el puerto 3306, cambie PORT en settings.py.

## Pruebas automaticas
    python manage.py test

## Roles y acceso
* Usuarios que se registran en el sitio: ven el sitio web normal (no entran al panel).
* Panel de administración: solo superusuarios y usuarios con "Acceso al panel de administración" (Usuarios -> Registrar/Actualizar).
* Al salir de la sesión, el botón "atrás" del navegador no muestra páginas privadas.
* Recuperar contraseña: el enlace se imprime en la terminal donde corre runserver (correo en modo consola). Para enviar correos reales configure EMAIL_* en settings.py.

## Backend en Node.js
Está en la carpeta ../backend (ver su README.md).
