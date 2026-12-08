const jwt = require('jsonwebtoken');
const { jwtSecreto } = require('../config');
const { consulta } = require('../db');
const { ErrorHttp, envolver } = require('../utils/errores');

const requiereToken = envolver(async (req, res, next) => {
  const cabecera = req.headers.authorization || '';
  const [tipo, token] = cabecera.split(' ');
  if (tipo !== 'Bearer' || !token) throw new ErrorHttp(401, 'Debe iniciar sesión.');
  let carga;
  try {
    carga = jwt.verify(token, jwtSecreto);
  } catch (error) {
    throw new ErrorHttp(401, 'La sesión no es válida o venció. Inicie sesión de nuevo.');
  }
  const filas = await consulta(
    'SELECT id, username, first_name, last_name, email, is_staff, is_superuser, is_active FROM auth_user WHERE id = ?',
    [carga.id]
  );
  const usuario = filas[0];
  if (!usuario || !usuario.is_active) throw new ErrorHttp(401, 'El usuario ya no está activo.');
  req.usuario = {
    id: usuario.id,
    usuario: usuario.username,
    nombre: usuario.first_name,
    apellido: usuario.last_name,
    correo: usuario.email,
    personal: Boolean(usuario.is_staff || usuario.is_superuser)
  };
  next();
});

function requierePersonal(req, res, next) {
  if (!req.usuario || !req.usuario.personal) {
    return next(new ErrorHttp(403, 'No tiene permisos para esta acción.'));
  }
  next();
}

const soloPersonal = [requiereToken, requierePersonal];

module.exports = { requiereToken, requierePersonal, soloPersonal };
