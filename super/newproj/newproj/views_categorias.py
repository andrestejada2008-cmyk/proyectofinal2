from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CategoriaForm
from .models import Categoria
from .roles import ADMIN, CLIENTE, DESCRIPCION_ROL, EMPLEADO, PERMISOS_POR_MODULO, ROLES, rol_de
from .views_comun import eliminar_con_mensaje


@login_required
def Catmostrar(request):
    from django.db.models import Count
    lista = Categoria.objects.annotate(n_productos=Count('producto', distinct=True),
                                       n_servicios=Count('servicio', distinct=True))
    return render(request, 'Categoria/mostrar.html', {'mostrar': lista, 'es_admin': rol_de(request.user) == ADMIN})


@login_required
def Catinsertar(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría registrada correctamente.')
            return redirect('/Categoria/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = CategoriaForm()
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Registrar categoría', 'volver': '/Categoria/mostrar', 'boton': 'Registrar'})


@login_required
def Cateditar(request, id):
    categoria = get_object_or_404(Categoria, pk=id)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada correctamente.')
            return redirect('/Categoria/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Actualizar categoría', 'volver': '/Categoria/mostrar', 'boton': 'Actualizar'})


@login_required
@require_POST
def Cateliminar(request):
    categoria = get_object_or_404(Categoria, pk=request.POST.get('id'))
    # Los productos y servicios de la categoría quedan "sin categoría" (no se borran)
    eliminar_con_mensaje(request, categoria, 'la categoría', 'está en uso.')
    return redirect('/Categoria/mostrar')


@login_required
def Rolmostrar(request):
    """Roles y permisos: tabla de qué puede hacer cada rol y cuántos usuarios tiene."""
    from django.contrib.auth.models import User
    conteo = {r: 0 for r in ROLES}
    for u in User.objects.all():
        conteo[rol_de(u)] += 1
    roles = [{'nombre': r, 'descripcion': DESCRIPCION_ROL[r], 'usuarios': conteo[r]} for r in ROLES]
    return render(request, 'Roles/mostrar.html', {'roles': roles, 'permisos': PERMISOS_POR_MODULO})
