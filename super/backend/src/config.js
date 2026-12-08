require('dotenv').config();

const lista = (valor) => (valor || '').split(',').map((v) => v.trim()).filter(Boolean);

module.exports = {
  puerto: Number(process.env.PORT) || 4000,
  db: {
    host: process.env.DB_HOST || '127.0.0.1',
    port: Number(process.env.DB_PORT) || 3306,
    user: process.env.DB_USER || 'root',
    password: process.env.DB_PASSWORD || '',
    database: process.env.DB_NAME || 'proyecto_django'
  },
  jwtSecreto: process.env.JWT_SECRET || 'clave-solo-para-desarrollo',
  jwtExpira: process.env.JWT_EXPIRES_IN || '8h',
  staticBase: (process.env.STATIC_BASE_URL || 'http://127.0.0.1:8000/static').replace(/\/$/, ''),
  origenes: lista(process.env.CORS_ORIGINS)
};
