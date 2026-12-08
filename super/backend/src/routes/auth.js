const express = require('express');
const jwt = require('jsonwebtoken');
const { consulta } = require('../db');
const { jwtSecreto, jwtExpira } = require('../config');
const { requiereToken } = require('../middleware/auth');
const { ErrorHttp, envolver } = require('../utils/errores');
const { verificarClave, crearHash, erroresClave } = require('../utils/django');
const { validarEsquema } = require('../utils/validar');
const { PATRON_USUARIO, PATRON_NOMBRE } = require('../utils/validar');

const router = express.Router();

const esquemaRegistro = {
  usuario: { tipo: 'texto', requerido: true, patron: PATRON_USUARIO, etiqueta: 'El usuario', mensaje: 'El usuario debe tener de 4 a 30 caracteres: letras, números y . _ @ + - (sin espacios).' },
  nombre: { tipo: 'texto', requerido: true, patron: PATRON_NOMBRE, etiqueta: 'El nombre', mensaje: 'El nombre solo admite letras (mínimo 2).' },
  apellido: { tipo: 'texto', requerido: true, patron: PATRON_NOMBRE, etiqueta: 'El apellido', mensaje: 'El apellido solo admite letras (mínimo 2).' },
  email: { tipo: 'correo', requerido: true, max: 254, etiqueta: 'El correo electrónico' }
};

const publico = (u) => ({
  id: u.id,
  usuario: u.username,
  nombre: u.first_name,
  apellido: u.last_name,
  correo: u.email,
  personal: Boolean(u.is_staff || u.is_superuser)
});

const emitirToken = (u) => jwt.sign({ id: u.id }, jwtSecreto, { expiresIn: jwtExpira });

router.post('/login', envolver(async (req, res) => {
  const { usuario, clave } = req.body || {};
  if (typeof usuario !== 'string' || typeof clave !== 'string' || !usuario.trim() || !clave) {
    throw new ErrorHttp(400, 'Escriba el usuario y la contraseña.');
  }
  const filas = await consulta('SELECT * FROM auth_user WHERE username = ?', [usuario.trim()]);
  const u = filas[0];
  const correcta = u ? await verificarClave(clave, u.password) : false;
  if (!u || !correcta || !u.is_active) throw new ErrorHttp(401, 'Usuario o contraseña incorrecta, intente de nuevo.');
  await consulta('UPDATE auth_user SET last_login = NOW() WHERE id = ?', [u.id]);
  res.json({ ok: true, token: emitirToken(u), usuario: publico(u), destino: publico(u).personal ? 'panel' : 'sitio' });
}));

router.post('/registro', envolver(async (req, res) => {
  const { datos, errores } = validarEsquema(req.body, esquemaRegistro);
  const { clave, confirmar, acepto } = req.body || {};
  errores.push(...erroresClave(clave));
  if (clave !== confirmar) errores.push('Las contraseñas no coinciden.');
  if (acepto !== true && acepto !== 'on' && acepto !== 'true') errores.push('Debe aceptar los términos y condiciones.');
  if (errores.length) throw new ErrorHttp(400, 'Hay datos inválidos.', errores);
  const existentes = await consulta(
    'SELECT username, email FROM auth_user WHERE LOWER(username) = LOWER(?) OR LOWER(email) = LOWER(?)',
    [datos.usuario, datos.email]
  );
  if (existentes.some((e) => e.username.toLowerCase() === datos.usuario.toLowerCase())) throw new ErrorHttp(409, 'Ese nombre de usuario ya existe.');
  if (existentes.length) throw new ErrorHttp(409, 'Ya existe una cuenta con ese correo electrónico.');
  const hash = await crearHash(clave);
  const resultado = await consulta(
    `INSERT INTO auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
     VALUES (?, 0, ?, ?, ?, ?, 0, 1, NOW())`,
    [hash, datos.usuario, datos.nombre, datos.apellido, datos.email]
  );
  const filas = await consulta('SELECT * FROM auth_user WHERE id = ?', [resultado.insertId]);
  res.status(201).json({ ok: true, mensaje: 'Cuenta creada correctamente.', token: emitirToken(filas[0]), usuario: publico(filas[0]) });
}));

router.get('/perfil', requiereToken, (req, res) => {
  res.json({ ok: true, usuario: req.usuario });
});

router.post('/cambiar-clave', requiereToken, envolver(async (req, res) => {
  const { actual, nueva, confirmar } = req.body || {};
  const filas = await consulta('SELECT password FROM auth_user WHERE id = ?', [req.usuario.id]);
  if (!(await verificarClave(String(actual || ''), filas[0].password))) throw new ErrorHttp(400, 'La contraseña actual no es correcta.');
  const errores = erroresClave(nueva);
  if (nueva !== confirmar) errores.push('Las contraseñas no coinciden.');
  if (errores.length) throw new ErrorHttp(400, 'Hay datos inválidos.', errores);
  await consulta('UPDATE auth_user SET password = ? WHERE id = ?', [await crearHash(nueva), req.usuario.id]);
  res.json({ ok: true, mensaje: 'Contraseña actualizada correctamente.' });
}));

module.exports = router;
