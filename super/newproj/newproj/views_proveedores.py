from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProveedorForm
from .models import Proveedor
from .views_comun import eliminar_con_mensaje


@login_required
def Promostrar(request):
    return render(request, 'Proveedor/mostrar.html', {'mostrar': Proveedor.objects.all()})


@login_required
def Proinsertar(request):
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor registrado correctamente.')
            return redirect('/Proveedor/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = ProveedorForm()
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Registrar proveedor', 'volver': '/Proveedor/mostrar',
        'boton': 'Registrar'})


@login_required
def Proeditar(request, id):
    proveedor = get_object_or_404(Proveedor, pk=id)
    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor actualizado correctamente.')
            return redirect('/Proveedor/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = ProveedorForm(instance=proveedor)
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Actualizar proveedor', 'volver': '/Proveedor/mostrar',
        'boton': 'Actualizar'})


@login_required
@require_POST
def Proeliminar(request):
    proveedor = get_object_or_404(Proveedor, pk=request.POST.get('id'))
    eliminar_con_mensaje(request, proveedor, 'el proveedor',
                         'tiene productos asociados. Elimine o cambie esos productos primero.')
    return redirect('/Proveedor/mostrar')
