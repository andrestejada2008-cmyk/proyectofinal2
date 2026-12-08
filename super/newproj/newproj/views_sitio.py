"""Sitio web público (lo que ve el cliente final)."""
from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ContactoForm
from .models import Categoria, Producto, Servicio


def inicio(request):
    servicios = Servicio.objects.filter(visible=True).order_by('-id')[:3]
    productos = Producto.objects.filter(visible=True).order_by('-id')[:4]
    galeria = Producto.objects.filter(visible=True).exclude(foto='').order_by('-id')[:8]
    return render(request, 'Sitio/inicio.html', {
        'servicios': servicios, 'productos': productos, 'galeria': galeria,
    })


def _filtrar(request, modelo):
    lista = modelo.objects.filter(visible=True).select_related('categoria')
    cat = request.GET.get('categoria', '')
    activa = None
    if cat.isdigit():
        activa = Categoria.objects.filter(pk=cat).first()
        if activa:
            lista = lista.filter(categoria=activa)
    return lista, activa


def servicios(request):
    lista, activa = _filtrar(request, Servicio)
    categorias = Categoria.objects.filter(servicio__visible=True).distinct()
    return render(request, 'Sitio/servicios.html', {
        'servicios': lista, 'categorias': categorias, 'categoria_activa': activa})


def productos(request):
    lista, activa = _filtrar(request, Producto)
    categorias = Categoria.objects.filter(producto__visible=True).distinct()
    return render(request, 'Sitio/productos.html', {
        'productos': lista, 'categorias': categorias, 'categoria_activa': activa})


def quienes_somos(request):
    return render(request, 'Sitio/quienes_somos.html')


def contacto(request):
    if request.method == 'POST':
        form = ContactoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Gracias por escribirnos. Pronto nos pondremos en contacto.')
            return redirect('/contacto/')
        messages.error(request, 'Revise los campos marcados en rojo.')
    else:
        form = ContactoForm()
    return render(request, 'Sitio/contacto.html', {'form': form})


def terminos(request):
    return render(request, 'Sitio/terminos.html')
