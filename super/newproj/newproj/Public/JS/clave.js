(function () {
  'use strict';

  var REGLAS = [
    { id: 'longitud',  texto: 'Mínimo 10 caracteres',  ok: function (v) { return v.length >= 10; } },
    { id: 'mayuscula', texto: 'Una mayúscula',          ok: function (v) { return /\p{Lu}/u.test(v); } },
    { id: 'minuscula', texto: 'Una minúscula',          ok: function (v) { return /\p{Ll}/u.test(v); } },
    { id: 'numero',    texto: 'Un número',              ok: function (v) { return /\p{Nd}/u.test(v); } },
    { id: 'especial',  texto: 'Un carácter especial',   ok: function (v) { return /[^\p{L}\p{N}\s]/u.test(v); } }
  ];

  function evaluar(valor) {
    var r = {};
    REGLAS.forEach(function (x) { r[x.id] = x.ok(valor); });
    return r;
  }
  function cumpleTodas(valor) {
    return REGLAS.every(function (x) { return x.ok(valor); });
  }
  function cuantas(valor) {
    return REGLAS.filter(function (x) { return x.ok(valor); }).length;
  }
  function nivel(valor) {
    if (!valor) return { clase: '', texto: '' };
    var n = cuantas(valor);
    if (n <= 2) return { clase: 'debil', texto: 'Débil' };
    if (n <= 4) return { clase: 'media', texto: 'Media' };
    return { clase: 'fuerte', texto: 'Fuerte' };
  }

  function anfitrion(input) {
    var padre = input.parentElement;
    if (padre.classList.contains('form-floating') || padre.classList.contains('campo-clave')) return padre;
    var envoltorio = document.createElement('div');
    envoltorio.className = 'campo-clave';
    padre.insertBefore(envoltorio, input);
    envoltorio.appendChild(input);
    return envoltorio;
  }
  function crear(etiqueta, clase, texto) {
    var el = document.createElement(etiqueta);
    if (clase) el.className = clase;
    if (texto) el.textContent = texto;
    return el;
  }

  function activarOjo(input, host) {
    var boton = crear('button', 'ojo-clave');
    boton.type = 'button';
    boton.setAttribute('aria-label', 'Mostrar contraseña');
    boton.setAttribute('aria-pressed', 'false');
    boton.innerHTML = '<i class="fa fa-eye" aria-hidden="true"></i>';
    boton.addEventListener('click', function () {
      var visible = input.type === 'text';
      input.type = visible ? 'password' : 'text';
      boton.setAttribute('aria-pressed', String(!visible));
      boton.setAttribute('aria-label', visible ? 'Mostrar contraseña' : 'Ocultar contraseña');
      boton.firstChild.className = visible ? 'fa fa-eye' : 'fa fa-eye-slash';
      input.focus();
    });
    input.classList.add('tiene-ojo');
    host.appendChild(boton);
  }

  function activarBloqMayus(input, host) {
    var aviso = crear('small', 'aviso-mayusculas', '⚠ Tiene activado Bloq Mayús');
    aviso.hidden = true;
    host.parentNode.insertBefore(aviso, host.nextSibling);
    function revisar(e) {
      if (e.getModifierState) aviso.hidden = !e.getModifierState('CapsLock');
    }
    input.addEventListener('keydown', revisar);
    input.addEventListener('keyup', revisar);
    input.addEventListener('blur', function () { aviso.hidden = true; });
  }

  function activarRequisitos(input, host) {
    var opcional = input.hasAttribute('data-clave-opcional');
    var caja = crear('div', 'clave-ayuda');
    var lista = crear('ul', 'clave-reglas');
    lista.setAttribute('aria-live', 'polite');
    REGLAS.forEach(function (r) {
      var li = crear('li', '', r.texto);
      li.setAttribute('data-regla', r.id);
      lista.appendChild(li);
    });
    var fuerza = crear('div', 'clave-fuerza');
    var barra = crear('div', 'clave-barra');
    barra.appendChild(crear('span'));
    var etiqueta = crear('small', 'clave-nivel');
    fuerza.appendChild(barra);
    fuerza.appendChild(etiqueta);
    caja.appendChild(lista);
    caja.appendChild(fuerza);
    var antes = host.nextSibling;
    var aviso = antes && antes.classList && antes.classList.contains('aviso-mayusculas') ? antes : null;
    host.parentNode.insertBefore(caja, aviso ? aviso.nextSibling : host.nextSibling);

    function actualizar() {
      var v = input.value;
      var estado = evaluar(v);
      Array.prototype.forEach.call(lista.children, function (li) {
        li.classList.toggle('cumple', !!estado[li.getAttribute('data-regla')]);
      });
      var n = nivel(v);
      barra.className = 'clave-barra ' + n.clase;
      barra.firstChild.style.width = (cuantas(v) * 20) + '%';
      etiqueta.textContent = n.texto ? 'Seguridad: ' + n.texto : '';
      if (opcional) caja.hidden = v.length === 0;
    }
    input.addEventListener('input', actualizar);
    actualizar();
  }

  function activarConfirmacion(clave, confirmar) {
    var host = anfitrion(confirmar);
    var mensaje = crear('small', 'clave-coincide');
    mensaje.setAttribute('aria-live', 'polite');
    host.parentNode.insertBefore(mensaje, host.nextSibling);
    function revisar() {
      if (!confirmar.value) { mensaje.textContent = ''; mensaje.className = 'clave-coincide'; return; }
      var igual = confirmar.value === clave.value;
      mensaje.textContent = igual ? '✓ Las contraseñas coinciden' : '✗ Las contraseñas no coinciden';
      mensaje.className = 'clave-coincide ' + (igual ? 'ok' : 'mal');
    }
    clave.addEventListener('input', revisar);
    confirmar.addEventListener('input', revisar);
  }

  function iniciar() {
    var campos = document.querySelectorAll('input[type="password"]');
    Array.prototype.forEach.call(campos, function (input) {
      if (input.dataset.claveListo) return;
      input.dataset.claveListo = '1';
      var host = anfitrion(input);
      activarOjo(input, host);
      activarBloqMayus(input, host);
      if (input.hasAttribute('data-clave-nueva')) {
        activarRequisitos(input, host);
        var otro = document.getElementById(input.getAttribute('data-confirmar') || '');
        if (otro) activarConfirmacion(input, otro);
      }
    });
  }

  window.Clave = { evaluar: evaluar, cumpleTodas: cumpleTodas, nivel: nivel, reglas: REGLAS };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
