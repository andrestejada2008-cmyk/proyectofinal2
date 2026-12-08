const express = require('express');
const { consulta } = require('../db');
const { staticBase } = require('../config');
const { ErrorHttp, envolver } = require('../utils/errores');
const { validarEsquema } = require('../utils/validar');

const router = express.Router();

const esquemaContacto = {
  nombre: { tipo: 'texto', requerido: true, max: 80, etiqueta: 'El nombre' },
  email: { tipo: 'correo', requerido: true, max: 80, etiqueta: 'El correo' },
  telefono: { tipo: 'telefono', etiqueta: 'El teléfono' },
  mensaje: { tipo: 'texto', requerido: true, min: 10, max: 1000, etiqueta: 'El mensaje' }
};

const conFoto = (carpeta) => (fila) => ({
  id: fila.id,
  nombre: fila.nombre,
  descripcion: fila.descripcion,
  precio: fila.precio,
  ...(fila.cantidad !== undefined ? { disponible: fila.cantidad > 0 } : {}),
  foto_url: fila.foto ? `${staticBase}/IMG/${carpeta}/${fila.foto}` : ''
});

router.get('/productos', envolver(async (req, res) => {
  const filas = await consulta('SELECT id, nombre, descripcion, precio, cantidad, foto FROM producto WHERE visible = 1 ORDER BY nombre');
  res.json({ ok: true, datos: filas.map(conFoto('productos')) });
}));

router.get('/servicios', envolver(async (req, res) => {
  const filas = await consulta('SELECT id, nombre, descripcion, precio, foto FROM servicio WHERE visible = 1 ORDER BY nombre');
  res.json({ ok: true, datos: filas.map(conFoto('servicios')) });
}));

router.post('/contacto', envolver(async (req, res) => {
  const { datos, errores } = validarEsquema(req.body, esquemaContacto);
  if (errores.length) throw new ErrorHttp(400, 'Hay datos inválidos.', errores);
  await consulta(
    'INSERT INTO mensajecontacto (nombre, email, telefono, mensaje, fecha) VALUES (?, ?, ?, ?, NOW())',
    [datos.nombre, datos.email, datos.telefono, datos.mensaje]
  );
  res.status(201).json({ ok: true, mensaje: 'Gracias por escribirnos. Pronto nos pondremos en contacto.' });
}));

module.exports = router;
