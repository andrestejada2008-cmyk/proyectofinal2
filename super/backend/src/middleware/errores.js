const { ErrorHttp } = require('../utils/errores');

function noEncontrada(req, res, next) {
  next(new ErrorHttp(404, 'Ruta no encontrada.'));
}

function manejadorErrores(error, req, res, next) {
  if (res.headersSent) return next(error);
  if (error instanceof ErrorHttp) {
    return res.status(error.estado).json({ ok: false, mensaje: error.message, errores: error.detalles });
  }
  if (error.type === 'entity.parse.failed') {
    return res.status(400).json({ ok: false, mensaje: 'El cuerpo de la petición no es un JSON válido.' });
  }
  if (error.code === 'ER_DUP_ENTRY') {
    return res.status(409).json({ ok: false, mensaje: 'Ya existe un registro con esos datos únicos (documento, NIT, usuario o correo).' });
  }
  if (error.code === 'ER_ROW_IS_REFERENCED_2') {
    return res.status(409).json({ ok: false, mensaje: 'No se puede eliminar: otros registros dependen de este.' });
  }
  if (error.code === 'ER_NO_REFERENCED_ROW_2') {
    return res.status(400).json({ ok: false, mensaje: 'La referencia indicada (proveedor, cliente o producto) no existe.' });
  }
  console.error(error);
  res.status(500).json({ ok: false, mensaje: 'Error interno del servidor.' });
}

module.exports = { noEncontrada, manejadorErrores };
