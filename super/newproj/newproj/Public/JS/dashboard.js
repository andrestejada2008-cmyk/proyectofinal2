/* Gráficas dinámicas del dashboard (sin librerías externas).
   - En el panel de administrador/empleado los datos llegan de /panel/datos (se refrescan cada 60 s).
   - En el panel del cliente los datos vienen incrustados en <script id="datos-cliente">.
   Cada gráfica es un <div data-grafica="clave" data-tipo="barras|barras-h|dona">. */
(function () {
  'use strict';
  var COLORES = ['#1e3a5f', '#c2872b', '#3b638f', '#16a34a', '#dc3545', '#8a5a14', '#6b7280'];
  var NS = 'http://www.w3.org/2000/svg';

  function el(nombre, attrs, texto) {
    var e = document.createElementNS(NS, nombre);
    Object.keys(attrs || {}).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    if (texto !== undefined) e.textContent = texto;
    return e;
  }
  function dinero(n) { return '$ ' + Number(n).toLocaleString('es-CO'); }
  function vacio(cont, msg) { cont.innerHTML = '<p class="grafica-vacia">' + msg + '</p>'; }

  function barras(cont, d, formato) {
    var W = 520, H = 230, mi = 46, md = 10, ms = 14, mb = 34;
    var max = Math.max.apply(null, d.valores.concat([1]));
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'grafica-svg', role: 'img' });
    [0, .5, 1].forEach(function (f) {
      var y = ms + (H - ms - mb) * (1 - f);
      svg.appendChild(el('line', { x1: mi, x2: W - md, y1: y, y2: y, stroke: '#e5e7eb' }));
      svg.appendChild(el('text', { x: mi - 6, y: y + 4, 'text-anchor': 'end', 'font-size': 10, fill: '#6b7280' },
        formato(max * f)));
    });
    var ancho = (W - mi - md) / d.valores.length;
    d.valores.forEach(function (v, i) {
      var alto = (H - ms - mb) * v / max, x = mi + i * ancho + ancho * .18, y = H - mb - alto;
      var r = el('rect', { x: x, y: y, width: ancho * .64, height: Math.max(alto, 0), rx: 4, fill: COLORES[0] });
      r.appendChild(el('title', {}, d.etiquetas[i] + ': ' + formato(v)));
      svg.appendChild(r);
      svg.appendChild(el('text', { x: x + ancho * .32, y: H - mb + 15, 'text-anchor': 'middle', 'font-size': 10, fill: '#374151' }, d.etiquetas[i]));
    });
    cont.innerHTML = ''; cont.appendChild(svg);
  }

  function barrasH(cont, d) {
    var max = Math.max.apply(null, d.valores.concat([1]));
    var html = '<ul class="grafica-hbarras">';
    d.valores.forEach(function (v, i) {
      html += '<li><span class="gh-nombre" title="' + d.etiquetas[i].replace(/"/g, '&quot;') + '">' +
        d.etiquetas[i].replace(/</g, '&lt;') + '</span><span class="gh-barra"><span style="width:' +
        (100 * v / max) + '%;background:' + COLORES[i % COLORES.length] + '"></span></span><b>' + v + '</b></li>';
    });
    cont.innerHTML = html + '</ul>';
  }

  function dona(cont, d) {
    var total = d.valores.reduce(function (a, b) { return a + b; }, 0);
    var svg = el('svg', { viewBox: '0 0 120 120', class: 'grafica-dona', role: 'img' });
    var radio = 44, circ = 2 * Math.PI * radio, acum = 0;
    d.valores.forEach(function (v, i) {
      var largo = circ * v / total;
      var c = el('circle', { cx: 60, cy: 60, r: radio, fill: 'none', stroke: COLORES[i % COLORES.length], 'stroke-width': 20,
        'stroke-dasharray': largo + ' ' + (circ - largo), 'stroke-dashoffset': -acum, transform: 'rotate(-90 60 60)' });
      c.appendChild(el('title', {}, d.etiquetas[i] + ': ' + v));
      svg.appendChild(c);
      acum += largo;
    });
    svg.appendChild(el('text', { x: 60, y: 64, 'text-anchor': 'middle', 'font-size': 16, 'font-weight': 700, fill: '#1f2937' }, total));
    var leyenda = '<ul class="grafica-leyenda">';
    d.etiquetas.forEach(function (n, i) {
      leyenda += '<li><i style="background:' + COLORES[i % COLORES.length] + '"></i>' + n + ' <b>' + d.valores[i] + '</b></li>';
    });
    cont.innerHTML = '<div class="grafica-dona-caja"></div>' + leyenda + '</ul>';
    cont.firstChild.appendChild(svg);
  }

  function dibujar(cont, datos) {
    var d = datos && datos[cont.dataset.grafica];
    if (!d || !d.valores || !d.valores.length || d.valores.every(function (v) { return v === 0; })) {
      return vacio(cont, 'Aún no hay datos para mostrar.');
    }
    var tipo = cont.dataset.tipo;
    if (tipo === 'dona') dona(cont, d);
    else if (tipo === 'barras-h') barrasH(cont, d);
    else barras(cont, d, cont.dataset.dinero ? dinero : function (n) { return String(Math.round(n)); });
  }

  function iniciar() {
    var graficas = document.querySelectorAll('[data-grafica]');
    if (!graficas.length) return;
    var propios = document.getElementById('datos-cliente');
    if (propios) {
      var datos = JSON.parse(propios.textContent);
      graficas.forEach(function (g) { dibujar(g, datos); });
      return;
    }
    function cargar() {
      fetch('/panel/datos', { credentials: 'same-origin', headers: { 'Accept': 'application/json' } })
        .then(function (r) { return r.json(); })
        .then(function (j) { if (j.ok) graficas.forEach(function (g) { dibujar(g, j); }); })
        .catch(function () { graficas.forEach(function (g) { vacio(g, 'No se pudieron cargar los datos.'); }); });
    }
    cargar();
    setInterval(cargar, 60000);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
