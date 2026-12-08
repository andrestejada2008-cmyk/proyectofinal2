const app = require('./app');
const { puerto } = require('./config');
const { pool } = require('./db');

const servidor = app.listen(puerto, () => {
  console.log(`API escuchando en http://127.0.0.1:${puerto}/api`);
});

const cerrar = async () => {
  servidor.close();
  await pool.end();
  process.exit(0);
};

process.on('SIGINT', cerrar);
process.on('SIGTERM', cerrar);
