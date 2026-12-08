const express = require('express');
const { consulta } = require('../db');
const { soloPersonal } = require('../middleware/auth');
const { ErrorHttp, envolver } = require('../utils/errores');

const router = express.Router();
router.use(soloPersonal);

const COLUMNAS = 'id, username, first_name, last_name, email, is_staff, is_superuser, is_active, date_joined, last_login';

const formato = (u) => ({
  id: u.id,
  usuario: u.username,
  nombre: u.first_name,
  apellido: u.last_name,
  correo: u.email,
  personal: Boolean(u.is_staff || u.is_superuser),
  superusuario: Boolean(u.is_superuser),
  activo: Boolean(u.is_active),
  creado: u.date_joined,
  ultimo_acceso: u.last_login
});

const identificador = (req) => {
  const id = Number(req.params.id);
  if (!Number.isInteger(id) || id < 1) throw new ErrorHttp(400, 'El identificador no es válido.');
  return id;
};

router.get('/', envolver(async (req, res) => {
  const filas = await consulta(`SELECT ${COLUMNAS} FROM auth_user ORDER BY username`);
  res.json({ ok: true, datos: filas.map(formato) });
}));

router.put('/:id', envolver(async (req, res) => {
  const id = identificador(req);
  const { personal, activo } = req.body || {};
  const cambios = [];
  const valores = [];
  if (personal !== undefined) {
    if (typeof personal !== 'boolean') throw new ErrorHttp(400, 'El campo personal debe ser verdadero o falso.');
    if (id === req.usuario.id && !personal) throw new ErrorHttp(400, 'No puede quitarse a sí mismo el acceso al panel.');
    cambios.push('is_staff = ?');
    valores.push(personal ? 1 : 0);
  }
  if (activo !== undefined) {
    if (typeof activo !== 'boolean') throw new ErrorHttp(400, 'El campo activo debe ser verdadero o falso.');
    if (id === req.usuario.id && !activo) throw new ErrorHttp(400, 'No puede desactivar su propio usuario.');
    cambios.push('is_active = ?');
    valores.push(activo ? 1 : 0);
  }
  if (!cambios.length) throw new ErrorHttp(400, 'No se envió ningún dato para actualizar.');
  const resultado = await consulta(`UPDATE auth_user SET ${cambios.join(', ')} WHERE id = ?`, [...valores, id]);
  if (!resultado.affectedRows) throw new ErrorHttp(404, 'Usuario no encontrado.');
  const filas = await consulta(`SELECT ${COLUMNAS} FROM auth_user WHERE id = ?`, [id]);
  res.json({ ok: true, datos: formato(filas[0]) });
}));

router.delete('/:id', envolver(async (req, res) => {
  const id = identificador(req);
  if (id === req.usuario.id) throw new ErrorHttp(400, 'No puede eliminar el usuario con el que inició sesión.');
  const resultado = await consulta('DELETE FROM auth_user WHERE id = ?', [id]);
  if (!resultado.affectedRows) throw new ErrorHttp(404, 'Usuario no encontrado.');
  res.json({ ok: true, mensaje: 'Usuario eliminado correctamente.' });
}));

module.exports = router;
