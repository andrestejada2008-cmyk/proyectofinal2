(function () {
  'use strict';

  window.addEventListener('pageshow', function (evento) {
    var navegacion = window.performance && performance.getEntriesByType ? performance.getEntriesByType('navigation')[0] : null;
    if (evento.persisted || (navegacion && navegacion.type === 'back_forward')) window.location.reload();
  });

  var mensajes = document.querySelectorAll('.js-mensaje');
  if (mensajes.length && window.Swal) {
    var tipos = { success: 'success', error: 'error', warning: 'warning', info: 'info', debug: 'info' };
    var errores = [], exitos = [];
    mensajes.forEach(function (m) {
      (m.dataset.nivel === 'error' ? errores : exitos).push({ nivel: m.dataset.nivel, texto: m.textContent.trim() });
    });
    if (errores.length) {
      Swal.fire({ icon: 'error', title: 'Revise la información',
        html: '<ul style="text-align:left;margin:0;padding-left:1.1rem">' +
          errores.map(function (e) { return '<li>' + e.texto.replace(/</g, '&lt;') + '</li>'; }).join('') + '</ul>',
        confirmButtonText: 'Entendido' });
    } else {
      var e = exitos[0];
      Swal.fire({ toast: true, position: 'top-end', icon: tipos[e.nivel] || 'success', title: e.texto,
        showConfirmButton: false, timer: 3500, timerProgressBar: true });
    }
  }

  document.querySelectorAll('form.needs-validation').forEach(function (form) {
    form.addEventListener('submit', function (evento) {
      if (!form.checkValidity()) {
        evento.preventDefault();
        evento.stopPropagation();
      }
      form.classList.add('was-validated');
    }, false);
  });

  document.querySelectorAll('.js-eliminar').forEach(function (boton) {
    boton.addEventListener('click', function () {
      var form = document.getElementById(boton.dataset.form);
      Swal.fire({
        title: '¿Seguro que desea eliminar?', text: boton.dataset.nombre || '', icon: 'warning',
        showCancelButton: true, confirmButtonColor: '#dc3545', cancelButtonColor: '#6c757d',
        confirmButtonText: 'Sí, eliminar', cancelButtonText: 'Cancelar'
      }).then(function (r) { if (r.isConfirmed) form.submit(); });
    });
  });
})();
