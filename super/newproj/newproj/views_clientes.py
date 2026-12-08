from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ClienteForm
from .models import Cliente
from .views_comun import eliminar_con_mensaje


@login_required
def Climostrar(request):
    return render(request, 'Cliente/mostrar.html', {'mostrar': Cliente.objects.all()})


@login_required
def Cliinsertar(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente registrado correctamente.')
            return redirect('/Cliente/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = ClienteForm()
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Registrar cliente', 'volver': '/Cliente/mostrar',
        'boton': 'Registrar'})


@login_required
def Clieditar(request, id):
    cliente = get_object_or_404(Cliente, pk=id)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado correctamente.')
            return redirect('/Cliente/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Actualizar cliente', 'volver': '/Cliente/mostrar',
        'boton': 'Actualizar'})


@login_required
@require_POST
def Clieliminar(request):
    cliente = get_object_or_404(Cliente, pk=request.POST.get('id'))
    eliminar_con_mensaje(request, cliente, 'el cliente', 'tiene ventas registradas.')
    return redirect('/Cliente/mostrar')
