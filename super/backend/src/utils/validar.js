const PATRON_USUARIO = /^[A-Za-z0-9._@+-]{4,30}$/;
const PATRON_NOMBRE = /^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ' -]{1,59}$/;
const PATRON_CORREO = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const PATRON_TELEFONO = /^[0-9+() -]{7,20}$/;
const PATRON_FECHA = /^\d{4}-\d{2}-\d{2}$/;

const vacio = (v) => v === undefined || v === null || (typeof v === 'string' && v.trim() === '');

function validarCampo(nombre, regla, valor) {
  const etiqueta = regla.etiqueta || nombre;
  if (vacio(valor)) {
    if (regla.requerido) return { error: `${etiqueta} es obligatorio.` };
    if (regla.defecto !== undefined) return { valor: regla.defecto };
    return { valor: regla.tipo === 'entero' || regla.tipo === 'fecha' ? null : '' };
  }
  switch (regla.tipo) {
    case 'texto': {
      if (typeof valor !== 'string') return { error: `${etiqueta} debe ser texto.` };
      const limpio = valor.trim();
      if (regla.min && limpio.length < regla.min) return { error: `${etiqueta} debe tener al menos ${regla.min} caracteres.` };
      if (regla.max && limpio.length > regla.max) return { error: `${etiqueta} no puede superar ${regla.max} caracteres.` };
      if (regla.patron && !regla.patron.test(limpio)) return { error: regla.mensaje || `${etiqueta} no es válido.` };
      return { valor: limpio };
    }
    case 'entero': {
      const numero = typeof valor === 'number' ? valor : Number(String(valor).trim());
      if (!Number.isInteger(numero)) return { error: `${etiqueta} debe ser un número entero.` };
      if (regla.min !== undefined && numero < regla.min) return { error: `${etiqueta} debe ser mayor o igual a ${regla.min}.` };
      if (regla.max !== undefined && numero > regla.max) return { error: `${etiqueta} debe ser menor o igual a ${regla.max}.` };
      return { valor: numero };
    }
    case 'correo': {
      const limpio = String(valor).trim().toLowerCase();
      if (!PATRON_CORREO.test(limpio) || limpio.length > (regla.max || 254)) return { error: `${etiqueta} no es válido.` };
      return { valor: limpio };
    }
    case 'telefono': {
      const limpio = String(valor).trim();
      if (!PATRON_TELEFONO.test(limpio)) return { error: `${etiqueta} no es válido (7 a 20 dígitos).` };
      return { valor: limpio };
    }
    case 'numeros': {
      const limpio = String(valor).trim().replace(regla.quitar || '', '');
      if (!/^[0-9]+$/.test(limpio)) return { error: `${etiqueta} solo debe contener números.` };
      if (regla.max && limpio.length > regla.max) return { error: `${etiqueta} no puede superar ${regla.max} caracteres.` };
      return { valor: limpio };
    }
    case 'fecha': {
      const limpio = String(valor).trim();
      if (!PATRON_FECHA.test(limpio) || Number.isNaN(Date.parse(limpio))) return { error: `${etiqueta} debe tener formato AAAA-MM-DD.` };
      return { valor: limpio };
    }
    case 'booleano': {
      if (typeof valor === 'boolean') return { valor: valor ? 1 : 0 };
      if (['1', 'true', 'on', 1].includes(valor)) return { valor: 1 };
      if (['0', 'false', 'off', 0].includes(valor)) return { valor: 0 };
      return { error: `${etiqueta} debe ser verdadero o falso.` };
    }
    case 'opcion': {
      if (!regla.opciones.includes(valor)) return { error: `${etiqueta} debe ser uno de: ${regla.opciones.join(', ')}.` };
      return { valor };
    }
    default:
      return { valor };
  }
}

function validarEsquema(cuerpo, esquema, parcial = false) {
  const datos = {};
  const errores = [];
  const origen = cuerpo && typeof cuerpo === 'object' ? cuerpo : {};
  for (const [nombre, regla] of Object.entries(esquema)) {
    if (parcial && !(nombre in origen)) continue;
    const resultado = validarCampo(nombre, regla, origen[nombre]);
    if (resultado.error) errores.push(resultado.error);
    else datos[nombre] = resultado.valor;
  }
  return { datos, errores };
}

module.exports = { validarEsquema, vacio, PATRON_USUARIO, PATRON_NOMBRE, PATRON_CORREO };
