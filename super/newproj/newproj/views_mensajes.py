"""Mensajes que los visitantes envían desde la página 'Contáctenos'."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import MensajeContacto


@login_required
def Menmostrar(request):
    return render(request, 'Contacto/mostrar.html', {'mostrar': MensajeContacto.objects.all()})


@login_required
@require_POST
def Meneliminar(request):
    mensaje = get_object_or_404(MensajeContacto, pk=request.POST.get('id'))
    mensaje.delete()
    messages.success(request, 'Mensaje eliminado correctamente.')
    return redirect('/Contacto/mostrar')
