"""Login, registro, salir, panel principal (según el rol) y CRUD de usuarios."""
import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.views import (PasswordResetCompleteView, PasswordResetConfirmView,
                                       PasswordResetDoneView, PasswordResetView)
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from .forms import RegistroForm, UsuarioCrearForm, UsuarioEditarForm
from .models import Cliente
from .roles import ADMIN, CLIENTE, EMPLEADO, asignar_rol, pagina_inicio, rol_de
from .validators import LIMITES


# ---------------------------------------------------------------------------
# Login / registro / salir
# ---------------------------------------------------------------------------
def destino_inicial(usuario):
    return pagina_inicio(usuario)


def _buscar_usuario(texto):
    """El login acepta nombre de usuario o correo electrónico."""
    if '@' in texto:
        return User.objects.filter(email__iexact=texto).first()
    return User.objects.filter(username__iexact=texto).first()


def logint(request):
    if request.user.is_authenticated:
        return redirect(destino_inicial(request.user))
    contexto = {'limites': LIMITES}
    if request.method == 'POST':
        usuario = request.POST.get('usu', '').strip()
        clave = request.POST.get('pass', '')
        error = ''
        if not usuario or not clave:
            error = 'Escriba el usuario (o correo) y la contraseña.'
        elif len(usuario) > LIMITES['email'][1] or len(clave) > LIMITES['clave'][1]:
            error = 'El usuario o la contraseña superan la longitud permitida.'
        else:
            encontrado = _buscar_usuario(usuario)
            user = authenticate(request, username=encontrado.username if encontrado else usuario,
                                password=clave)
            if user is not None:
                login(request, user)
                destino = request.GET.get('next', '')
                if (not destino.startswith('/') or destino.startswith('//')
                        or not _puede_entrar(user, destino)):
                    destino = destino_inicial(user)
                return redirect(destino)
            # Mensaje genérico: no revela si el usuario existe o si fue la contraseña
            error = 'Usuario o contraseña incorrecta, intente de nuevo.'
        contexto['mensajeerror'] = error
        contexto['usu'] = usuario
    return render(request, 'Usuarios/login.html', contexto)


def _puede_entrar(user, destino):
    from .roles import roles_permitidos
    permitidos = roles_permitidos(destino.split('?')[0])
    return permitidos is None or rol_de(user) in permitidos


def Registeruse(request):
    """Crea una cuenta de CLIENTE. Repite en el servidor todas las validaciones del JavaScript."""
    if not settings.PERMITIR_REGISTRO_PUBLICO:
        messages.error(request, 'El registro público está desactivado. Pida su usuario al administrador.')
        return redirect('/User/login')
    if request.method != 'POST':
        return redirect('/User/login')

    p = request.POST
    form = RegistroForm({
        'nombre': p.get('nombre', ''), 'apellido': p.get('apellido', ''),
        'tipo_documento': p.get('tipo_documento', ''), 'documento': p.get('documento', ''),
        'user': p.get('user', ''), 'email': p.get('email', ''), 'telefono': p.get('telefono', ''),
        'direccion': p.get('direccion', ''), 'clave': p.get('pass', ''),
        'confirmar': p.get('confirmar', ''), 'acepto': p.get('acepto', ''),
    })
    if not form.is_valid():
        for campo in form.fields:
            for mensaje in form.errors.get(campo, []):
                messages.error(request, mensaje)
        datos = {k: p.get(k, '').strip() for k in
                 ('user', 'nombre', 'apellido', 'email', 'tipo_documento', 'documento', 'telefono',
                  'direccion')}
        return render(request, 'Usuarios/login.html', {
            'registro': datos, 'abrir_registro': True, 'limites': LIMITES})

    d = form.cleaned_data
    with transaction.atomic():
        nuevo = User.objects.create_user(d['user'], d['email'], form.data['clave'])
        nuevo.first_name = d['nombre']
        nuevo.last_name = d['apellido']
        nuevo.save()
        asignar_rol(nuevo, CLIENTE)
        Cliente.objects.create(
            usuario=nuevo, tipo_documento=d['tipo_documento'], documento=d['documento'],
            nombre=d['nombre'], apellido=d['apellido'], telefono=d['telefono'],
            email=d['email'], direccion=d['direccion'])
    messages.success(request, 'Cuenta creada correctamente. Ya puede iniciar sesión.')
    return redirect('/User/login')


@require_GET
def verificar_disponibilidad(request):
    """Consulta en el servidor si un correo, usuario o documento ya está registrado.

    Lo usa el JavaScript del registro mientras la persona escribe.
    """
    campo = request.GET.get('campo', '')
    valor = request.GET.get('valor', '').strip()
    if campo not in ('email', 'user', 'documento') or not valor or len(valor) > 60:
        return JsonResponse({'disponible': True, 'mensaje': ''})
    if campo == 'email':
        existe = User.objects.filter(email__iexact=valor).exists()
        mensaje = 'Ese correo electrónico ya está registrado.'
    elif campo == 'user':
        existe = User.objects.filter(username__iexact=valor).exists()
        mensaje = 'Ese nombre de usuario ya existe.'
    else:
        existe = Cliente.objects.filter(documento=valor).exists()
        mensaje = 'Ya existe una cuenta con ese número de documento.'
    return JsonResponse({'disponible': not existe, 'mensaje': mensaje if existe else ''})


def logoutuser(request):
    logout(request)
    request.session.flush()
    return redirect('/User/login')


# ---------------------------------------------------------------------------
# Panel principal (cada rol ve su propio dashboard)
# ---------------------------------------------------------------------------
@login_required
def panel(request):
    from .dashboard import contexto_panel
    rol = rol_de(request.user)
    if rol == CLIENTE:
        return redirect('/mi-cuenta/')
    contexto = contexto_panel(request.user, rol)
    contexto['rol'] = rol
    return render(request, 'Panel/panel.html', contexto)


@login_required
def panel_datos(request):
    """Datos en JSON para las gráficas del dashboard (las dibuja dashboard.js)."""
    from .dashboard import datos_graficas
    rol = rol_de(request.user)
    if rol == CLIENTE:
        return JsonResponse({'ok': False}, status=403)
    return JsonResponse({'ok': True, **datos_graficas(rol)})


# ---------------------------------------------------------------------------
# CRUD de usuarios
# ---------------------------------------------------------------------------
@login_required
def Usumostrar(request):
    usuarios = list(User.objects.order_by('username'))
    for u in usuarios:
        u.rol = rol_de(u)
    return render(request, 'Usuarios/mostrar.html', {'mostrar': usuarios})


@login_required
def Usuinsertar(request):
    if request.method == 'POST':
        form = UsuarioCrearForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Usuario creado correctamente.')
            return redirect('/Usuarios/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = UsuarioCrearForm()
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Registrar usuario', 'volver': '/Usuarios/mostrar',
        'boton': 'Registrar'})


@login_required
def Usueditar(request, id):
    usuario = get_object_or_404(User, pk=id)
    if request.method == 'POST':
        form = UsuarioEditarForm(request.POST, instance=usuario)
        if form.is_valid():
            if usuario.pk == request.user.pk and not form.cleaned_data['is_active']:
                form.add_error('is_active', 'No puede desactivar su propio usuario.')
            elif (usuario.pk == request.user.pk and not usuario.is_superuser
                  and form.cleaned_data['rol'] != rol_de(usuario)):
                form.add_error('rol', 'No puede cambiar su propio rol.')
            else:
                form.save()
                messages.success(request, 'Usuario actualizado correctamente.')
                return redirect('/Usuarios/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = UsuarioEditarForm(instance=usuario)
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Actualizar usuario', 'volver': '/Usuarios/mostrar',
        'boton': 'Actualizar'})


@login_required
@require_POST
def Usueliminar(request):
    usuario = get_object_or_404(User, pk=request.POST.get('id'))
    if usuario.pk == request.user.pk:
        messages.error(request, 'No puede eliminar el usuario con el que inició sesión.')
    else:
        usuario.delete()
        messages.success(request, 'Usuario eliminado correctamente.')
    return redirect('/Usuarios/mostrar')


class OlvideClave(PasswordResetView):
    template_name = 'Usuarios/olvide.html'
    email_template_name = 'Usuarios/correo_restablecer.txt'
    subject_template_name = 'Usuarios/correo_asunto.txt'
    success_url = '/User/olvide/enviado'


class OlvideClaveEnviado(PasswordResetDoneView):
    template_name = 'Usuarios/olvide_enviado.html'


class RestablecerClave(PasswordResetConfirmView):
    template_name = 'Usuarios/restablecer.html'
    success_url = '/User/restablecer/listo'


class RestablecerClaveListo(PasswordResetCompleteView):
    template_name = 'Usuarios/restablecer_listo.html'
