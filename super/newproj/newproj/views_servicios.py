from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ServicioForm
from .models import Servicio
from .utils import borrar_imagen, guardar_imagen
from .views_comun import eliminar_con_mensaje

CARPETA = 'servicios'


@login_required
def Sermostrar(request):
    return render(request, 'Servicio/mostrar.html', {'mostrar': Servicio.objects.all()})


@login_required
def Serinsertar(request):
    if request.method == 'POST':
        form = ServicioForm(request.POST, request.FILES)
        if form.is_valid():
            servicio = form.save(commit=False)
            servicio.foto = guardar_imagen(form.cleaned_data['imagen'], CARPETA)
            servicio.save()
            messages.success(request, 'Servicio registrado correctamente.')
            return redirect('/Servicio/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = ServicioForm()
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Registrar servicio', 'volver': '/Servicio/mostrar',
        'boton': 'Registrar'})


@login_required
def Sereditar(request, id):
    servicio = get_object_or_404(Servicio, pk=id)
    if request.method == 'POST':
        form = ServicioForm(request.POST, request.FILES, instance=servicio)
        if form.is_valid():
            foto_anterior = servicio.foto
            servicio = form.save(commit=False)
            nueva = form.cleaned_data.get('imagen')
            if nueva:
                servicio.foto = guardar_imagen(nueva, CARPETA)
                borrar_imagen(foto_anterior, CARPETA)
            servicio.save()
            messages.success(request, 'Servicio actualizado correctamente.')
            return redirect('/Servicio/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = ServicioForm(instance=servicio)
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Actualizar servicio', 'volver': '/Servicio/mostrar',
        'boton': 'Actualizar', 'foto_actual': servicio.foto_url})


@login_required
@require_POST
def Sereliminar(request):
    servicio = get_object_or_404(Servicio, pk=request.POST.get('id'))
    foto = servicio.foto
    if eliminar_con_mensaje(request, servicio, 'el servicio', 'está en uso.'):
        borrar_imagen(foto, CARPETA)
    return redirect('/Servicio/mostrar')
