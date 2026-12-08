const fs = require('fs');
const path = require('path');
const mysql = require('mysql2/promise');
const { db } = require('../config');

async function main() {
  const conexion = await mysql.createConnection({
    host: db.host,
    port: db.port,
    user: db.user,
    password: db.password,
    multipleStatements: true,
    charset: 'utf8mb4'
  });
  await conexion.query(`CREATE DATABASE IF NOT EXISTS \`${db.database}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci`);
  await conexion.query(`USE \`${db.database}\``);
  await conexion.query(fs.readFileSync(path.join(__dirname, '..', '..', 'sql', 'schema.sql'), 'utf8'));
  await conexion.end();
  console.log('Tablas creadas correctamente.');
}

main().catch((error) => {
  console.error(error.message);
  process.exit(1);
});
