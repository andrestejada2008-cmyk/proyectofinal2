from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProductoForm
from .models import Producto
from .utils import borrar_imagen, guardar_imagen
from .views_comun import eliminar_con_mensaje

CARPETA = 'productos'


@login_required
def Produmostrar(request):
    mostrar = Producto.objects.select_related('proveedor')
    return render(request, 'Producto/mostrar.html', {'mostrar': mostrar})


@login_required
def Produinsertar(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            producto = form.save(commit=False)
            producto.foto = guardar_imagen(form.cleaned_data['imagen'], CARPETA)
            producto.save()
            messages.success(request, 'Producto registrado correctamente.')
            return redirect('/Producto/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = ProductoForm()
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Registrar producto', 'volver': '/Producto/mostrar',
        'boton': 'Registrar'})


@login_required
def Produeditar(request, id):
    producto = get_object_or_404(Producto, pk=id)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            foto_anterior = producto.foto
            producto = form.save(commit=False)
            nueva = form.cleaned_data.get('imagen')
            if nueva:
                producto.foto = guardar_imagen(nueva, CARPETA)
                borrar_imagen(foto_anterior, CARPETA)
            producto.save()
            messages.success(request, 'Producto actualizado correctamente.')
            return redirect('/Producto/mostrar')
        messages.error(request, 'No se pudo guardar. Revise los campos marcados en rojo.')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'inc/formulario.html', {
        'form': form, 'titulo': 'Actualizar producto', 'volver': '/Producto/mostrar',
        'boton': 'Actualizar', 'foto_actual': producto.foto_url})


@login_required
@require_POST
def Produeliminar(request):
    producto = get_object_or_404(Producto, pk=request.POST.get('id'))
    foto = producto.foto
    if eliminar_con_mensaje(request, producto, 'el producto', 'ya fue vendido (tiene ventas).'):
        borrar_imagen(foto, CARPETA)
    return redirect('/Producto/mostrar')


@login_required
@require_POST
def Produdetalle(request):
    """Devuelve los datos de un producto en JSON (lo usa la ventana de detalle)."""
    p = get_object_or_404(Producto.objects.select_related('proveedor'), pk=request.POST.get('id'))
    return JsonResponse({
        'nombre': p.nombre, 'descripcion': p.descripcion, 'precio': p.precio,
        'cantidad': p.cantidad, 'fecha': p.fecha.strftime('%d/%m/%Y'),
        'proveedor': p.proveedor.nombre, 'foto': p.foto_url,
    })
