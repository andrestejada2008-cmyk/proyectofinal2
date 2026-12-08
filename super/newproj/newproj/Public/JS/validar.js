/* Validaciones en tiempo real (mientras la persona escribe) para los formularios con atributo data-validar.

   Atributos que entiende cada campo:
     required, type="email"        -> obligatorio / formato de correo
     data-min, data-max            -> longitud mínima y máxima (también se pone maxlength)
     data-patron, data-mensaje-patron
     data-clave-nueva              -> debe cumplir las reglas de seguridad (clave.js)
     data-igual-a="idOtroCampo"    -> debe coincidir con otro campo (confirmar contraseña)
     data-verificar="email|user|documento" -> consulta al servidor si ya está registrado
     data-mensaje-obligatorio      -> mensaje de las casillas (términos y condiciones)

   Atributos del formulario:
     data-deshabilitar-boton       -> el botón de enviar queda deshabilitado mientras haya errores
                                      (el login NO lo usa: su botón siempre está activo). */
(function () {
  'use strict';

  var EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  function limpiarTexto(input) {
    if (input.dataset.capitalizar !== undefined) {
      input.value = input.value.trim().replace(/\s+/g, ' ')
        .toLocaleLowerCase('es').replace(/(^|[\s'-])(\p{L})/gu, function (m, a, b) { return a + b.toLocaleUpperCase('es'); });
    } else if (input.type === 'email') {
      input.value = input.value.trim().toLowerCase();
    } else if (input.type === 'text') {
      input.value = input.value.trim();
    }
  }

  /* Devuelve el mensaje de error del campo ('' si está bien). No modifica la pantalla. */
  function mensajeDe(input) {
    if (input.type === 'checkbox') {
      if (input.hasAttribute('required') && !input.checked) {
        return input.dataset.mensajeObligatorio || 'Debe marcar esta casilla.';
      }
      return '';
    }
    var valor = input.value;
    var limpio = valor.trim();
    if (input.hasAttribute('required') && limpio === '') return 'Este campo es obligatorio.';
    if (limpio === '') return '';
    var min = parseInt(input.dataset.min || '0', 10);
    var max = parseInt(input.dataset.max || '0', 10);
    var largo = input.type === 'password' ? valor.length : limpio.length;
    if (min && largo < min) return 'Debe tener al menos ' + min + ' caracteres (lleva ' + largo + ').';
    if (max && largo > max) return 'No puede tener más de ' + max + ' caracteres.';
    if (input.dataset.patron && !new RegExp(input.dataset.patron).test(limpio)) {
      return input.dataset.mensajePatron || 'El formato no es válido.';
    }
    if (input.type === 'email' && !EMAIL.test(limpio)) return 'Escriba un correo electrónico válido (usuario@dominio.com).';
    if (input.hasAttribute('data-clave-nueva') && window.Clave && !window.Clave.cumpleTodas(valor)) {
      return 'La contraseña aún no cumple todos los requisitos.';
    }
    if (input.dataset.igualA) {
      var otro = document.getElementById(input.dataset.igualA);
      if (otro && valor !== otro.value) return 'Las contraseñas no coinciden.';
    }
    if (input.dataset.duplicado) return input.dataset.duplicado;
    if (input.dataset.verificando === '1') return 'Verificando…';
    return '';
  }

  function zonaMensaje(input) {
    var padre = input.parentElement;
    var host = (padre.classList.contains('campo-clave') || padre.classList.contains('form-floating') || padre.classList.contains('terminos-caja')) ? padre : input;
    var sig = host.nextElementSibling;
    if (sig && sig.classList.contains('msg-error')) return sig;
    var el = document.createElement('small');
    el.className = 'msg-error';
    el.setAttribute('role', 'alert');
    host.parentNode.insertBefore(el, host.nextSibling);
    return el;
  }

  /* Muestra el resultado en pantalla. Mientras el campo siga vacío y sin tocar no se regaña. */
  function marcar(input, forzar) {
    var texto = mensajeDe(input);
    var visible = forzar || input.dataset.tocado === '1' || (input.type !== 'checkbox' && input.value !== '');
    var zona = zonaMensaje(input);
    var verificando = input.dataset.verificando === '1' && texto === 'Verificando…';
    zona.textContent = visible ? texto : '';
    zona.classList.toggle('verificando', visible && verificando);
    var malo = visible && texto !== '' && !verificando;
    input.classList.toggle('campo-invalido', malo);
    input.classList.toggle('campo-valido', visible && texto === '' && input.type !== 'checkbox' && input.value.trim() !== '');
    input.setAttribute('aria-invalid', malo ? 'true' : 'false');
    return texto === '';
  }

  function activar(form) {
    form.noValidate = true;                               // usamos nuestros mensajes
    var campos = Array.prototype.slice.call(form.querySelectorAll('input:not([type=hidden]):not([type=submit]), select'));
    var boton = form.querySelector('button[type="submit"]');
    var textoBoton = boton ? boton.textContent : '';
    var deshabilitar = form.hasAttribute('data-deshabilitar-boton');

    campos.forEach(function (input) {
      if (input.dataset.max && input.type !== 'checkbox') input.setAttribute('maxlength', input.dataset.max);
    });

    function actualizarBoton() {
      if (!boton || !deshabilitar) return;
      var todoBien = campos.every(function (c) { return mensajeDe(c) === ''; });
      boton.disabled = !todoBien;
      boton.title = todoBien ? '' : 'Complete todos los campos correctamente para crear la cuenta';
    }

    /* Consulta al servidor (con espera de medio segundo para no consultar en cada letra). */
    function verificar(input) {
      var tipo = input.dataset.verificar;
      if (!tipo) return;
      clearTimeout(input._espera);
      input.dataset.duplicado = '';
      input.dataset.verificando = '0';
      var valor = input.value.trim();
      if (!valor || mensajeDe(input) !== '') return;      // primero debe estar bien el formato
      input.dataset.verificando = '1';
      var pedido = (input._pedido = (input._pedido || 0) + 1);
      input._espera = setTimeout(function () {
        fetch('/User/verificar?campo=' + encodeURIComponent(tipo) + '&valor=' + encodeURIComponent(valor),
              { credentials: 'same-origin', headers: { 'Accept': 'application/json' } })
          .then(function (r) { return r.json(); })
          .then(function (j) {
            if (pedido !== input._pedido) return;         // llegó tarde: ya cambió el texto
            input.dataset.verificando = '0';
            input.dataset.duplicado = j.disponible ? '' : (j.mensaje || 'Ya está registrado.');
            marcar(input); actualizarBoton();
          })
          .catch(function () {                            // sin conexión: el servidor lo validará al enviar
            if (pedido !== input._pedido) return;
            input.dataset.verificando = '0';
            marcar(input); actualizarBoton();
          });
      }, 500);
    }

    campos.forEach(function (input) {
      input.addEventListener('blur', function () {
        if (input.type !== 'checkbox' && input.tagName !== 'SELECT') limpiarTexto(input);
        input.dataset.tocado = '1';
        verificar(input);
        marcar(input); actualizarBoton();
      });
      input.addEventListener('change', function () {
        if (input.type === 'checkbox' || input.tagName === 'SELECT') { input.dataset.tocado = '1'; marcar(input); }
        actualizarBoton();
      });
      input.addEventListener('input', function () {
        if (input.dataset.verificar) verificar(input);
        marcar(input);
        // revalidar campos que dependen de este (confirmar contraseña)
        campos.forEach(function (c) {
          if (c.dataset.igualA === input.id && c.value) marcar(c);
        });
        actualizarBoton();
      });
    });

    form.addEventListener('submit', function (evento) {
      var primero = null;
      campos.forEach(function (input) {
        input.dataset.tocado = '1';
        if (!marcar(input, true) && !primero) primero = input;
      });
      if (primero) {
        evento.preventDefault();
        primero.focus();
        if (window.Swal) {
          Swal.fire({ toast: true, position: 'top-end', icon: 'error', showConfirmButton: false,
            timer: 3000, timerProgressBar: true,
            title: 'Revise los campos marcados en rojo' });
        }
        return;
      }
      if (boton) { boton.disabled = true; boton.textContent = 'Procesando...'; }
    });

    window.addEventListener('pageshow', function () {
      if (boton) { boton.textContent = textoBoton; }
      actualizarBoton();
      if (boton && !deshabilitar) boton.disabled = false;
    });
    actualizarBoton();
  }

  function iniciar() {
    Array.prototype.forEach.call(document.querySelectorAll('form[data-validar]'), activar);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
