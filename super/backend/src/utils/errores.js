class ErrorHttp extends Error {
  constructor(estado, mensaje, detalles) {
    super(mensaje);
    this.estado = estado;
    this.detalles = detalles;
  }
}

const envolver = (manejador) => (req, res, next) => Promise.resolve(manejador(req, res, next)).catch(next);

module.exports = { ErrorHttp, envolver };
