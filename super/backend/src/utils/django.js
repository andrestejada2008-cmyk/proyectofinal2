const crypto = require('crypto');
const { promisify } = require('util');

const pbkdf2 = promisify(crypto.pbkdf2);
const ITERACIONES = 720000;

async function verificarClave(clave, almacenada) {
  if (!almacenada) return false;
  const partes = almacenada.split('$');
  if (partes.length !== 4 || partes[0] !== 'pbkdf2_sha256') return false;
  const [, iteraciones, sal, hash] = partes;
  const calculado = await pbkdf2(clave, sal, Number(iteraciones), 32, 'sha256');
  const esperado = Buffer.from(hash, 'base64');
  return esperado.length === calculado.length && crypto.timingSafeEqual(esperado, calculado);
}

async function crearHash(clave) {
  const sal = crypto.randomBytes(16).toString('base64').replace(/[^A-Za-z0-9]/g, 'x');
  const calculado = await pbkdf2(clave, sal, ITERACIONES, 32, 'sha256');
  return `pbkdf2_sha256$${ITERACIONES}$${sal}$${calculado.toString('base64')}`;
}

function erroresClave(clave) {
  const texto = typeof clave === 'string' ? clave : '';
  const errores = [];
  if (texto.length < 8) errores.push('La contraseña debe tener mínimo 8 caracteres.');
  if (!/\p{Lu}/u.test(texto)) errores.push('La contraseña debe tener al menos una mayúscula.');
  if (!/\p{Ll}/u.test(texto)) errores.push('La contraseña debe tener al menos una minúscula.');
  if (!/\p{Nd}/u.test(texto)) errores.push('La contraseña debe tener al menos un número.');
  if (!/[^\p{L}\p{N}\s]/u.test(texto)) errores.push('La contraseña debe tener al menos un carácter especial.');
  return errores;
}

module.exports = { verificarClave, crearHash, erroresClave };
