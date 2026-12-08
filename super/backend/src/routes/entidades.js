const express = require('express');
const { crearCrud } = require('./crud');
const { soloPersonal } = require('../middleware/auth');
const { consulta } = require('../db');
const { ErrorHttp, envolver } = require('../utils/errores');
const { staticBase } = require('../config');

const urlFoto = (carpeta) => (fila) => ({
  ...fila,
  visible: Boolean(fila.visible),
  foto_url: fila.foto ? `${staticBase}/IMG/${carpeta}/${fila.foto}` : ''
});

const proveedores = crearCrud({
  tabla: 'proveedor',
  orden: 'nombre',
  esquema: {
    nombre: { tipo: 'texto', requerido: true, max: 150, etiqueta: 'El nombre' },
    direccion: { tipo: 'texto', requerido: true, max: 150, etiqueta: 'La dirección' },
    nit: { tipo: 'numeros', requerido: true, max: 20, quitar: /-/g, etiqueta: 'El NIT' },
    email: { tipo: 'correo', requerido: true, max: 50, etiqueta: 'El correo' },
    observaciones: { tipo: 'texto', max: 255, etiqueta: 'Las observaciones' },
    estado: { tipo: 'opcion', opciones: ['Activo', 'Inactivo'], defecto: 'Activo', etiqueta: 'El estado' }
  }
});

const clientes = crearCrud({
  tabla: 'cliente',
  orden: 'nombre, apellido',
  esquema: {
    documento: { tipo: 'numeros', requerido: true, max: 20, etiqueta: 'El documento' },
    nombre: { tipo: 'texto', requerido: true, min: 2, max: 60, etiqueta: 'El nombre' },
    apellido: { tipo: 'texto', requerido: true, min: 2, max: 60, etiqueta: 'El apellido' },
    telefono: { tipo: 'telefono', requerido: true, etiqueta: 'El teléfono' },
    email: { tipo: 'correo', max: 60, etiqueta: 'El correo' },
    direccion: { tipo: 'texto', max: 150, etiqueta: 'La dirección' }
  }
});

const servicios = crearCrud({
  tabla: 'servicio',
  orden: 'nombre',
  mapear: urlFoto('servicios'),
  esquema: {
    nombre: { tipo: 'texto', requerido: true, max: 60, etiqueta: 'El nombre' },
    descripcion: { tipo: 'texto', requerido: true, max: 500, etiqueta: 'La descripción' },
    precio: { tipo: 'entero', min: 0, etiqueta: 'El precio' },
    foto: { tipo: 'texto', max: 100, etiqueta: 'La foto' },
    visible: { tipo: 'booleano', defecto: 1, etiqueta: 'Visible' }
  }
});

const productos = crearCrud({
  tabla: 'producto',
  orden: 'nombre',
  mapear: urlFoto('productos'),
  esquema: {
    nombre: { tipo: 'texto', requerido: true, max: 30, etiqueta: 'El nombre' },
    precio: { tipo: 'entero', requerido: true, min: 1, etiqueta: 'El precio' },
    cantidad: { tipo: 'entero', requerido: true, min: 0, etiqueta: 'La cantidad' },
    descripcion: { tipo: 'texto', requerido: true, max: 150, etiqueta: 'La descripción' },
    fecha: { tipo: 'fecha', defecto: new Date().toISOString().slice(0, 10), etiqueta: 'La fecha' },
    proveedor_id: { tipo: 'entero', requerido: true, min: 1, etiqueta: 'El proveedor' },
    foto: { tipo: 'texto', max: 100, etiqueta: 'La foto' },
    visible: { tipo: 'booleano', defecto: 1, etiqueta: 'Visible' }
  },
  antesDeGuardar: async (datos) => {
    if (datos.proveedor_id === undefined) return;
    const filas = await consulta('SELECT id FROM proveedor WHERE id = ?', [datos.proveedor_id]);
    if (!filas.length) throw new ErrorHttp(400, 'El proveedor indicado no existe.');
  }
});

const mensajes = express.Router();
mensajes.get('/', envolver(async (req, res) => {
  res.json({ ok: true, datos: await consulta('SELECT * FROM mensajecontacto ORDER BY fecha DESC') });
}));
mensajes.delete('/:id', envolver(async (req, res) => {
  const resultado = await consulta('DELETE FROM mensajecontacto WHERE id = ?', [Number(req.params.id)]);
  if (!resultado.affectedRows) throw new ErrorHttp(404, 'Mensaje no encontrado.');
  res.json({ ok: true, mensaje: 'Mensaje eliminado correctamente.' });
}));

const router = express.Router();
router.use('/proveedores', soloPersonal, proveedores);
router.use('/clientes', soloPersonal, clientes);
router.use('/servicios', soloPersonal, servicios);
router.use('/productos', soloPersonal, productos);
router.use('/mensajes', soloPersonal, mensajes);

module.exports = router;
