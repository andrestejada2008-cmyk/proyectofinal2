const express = require('express');
const { consulta } = require('../db');
const { soloPersonal } = require('../middleware/auth');
const { envolver } = require('../utils/errores');

const router = express.Router();
router.use(soloPersonal);

router.get('/resumen', envolver(async (req, res) => {
  const [conteos] = await consulta(
    `SELECT
       (SELECT COUNT(*) FROM producto) AS productos,
       (SELECT COUNT(*) FROM servicio) AS servicios,
       (SELECT COUNT(*) FROM cliente) AS clientes,
       (SELECT COUNT(*) FROM mensajecontacto) AS mensajes,
       (SELECT COUNT(*) FROM venta WHERE fecha >= DATE_FORMAT(NOW(), '%Y-%m-01')) AS ventas_mes,
       (SELECT COALESCE(SUM(total), 0) FROM venta WHERE fecha >= DATE_FORMAT(NOW(), '%Y-%m-01')) AS valor_ventas_mes`
  );
  const ultimasVentas = await consulta(
    `SELECT v.id, v.fecha, v.total, CONCAT(c.nombre, ' ', c.apellido) AS cliente
     FROM venta v JOIN cliente c ON c.id = v.cliente_id ORDER BY v.fecha DESC, v.id DESC LIMIT 5`
  );
  const pocoStock = await consulta('SELECT id, nombre, cantidad FROM producto WHERE cantidad <= 5 ORDER BY cantidad LIMIT 5');
  res.json({
    ok: true,
    datos: {
      productos: Number(conteos.productos),
      servicios: Number(conteos.servicios),
      clientes: Number(conteos.clientes),
      mensajes: Number(conteos.mensajes),
      ventas_mes: Number(conteos.ventas_mes),
      valor_ventas_mes: Number(conteos.valor_ventas_mes),
      ultimas_ventas: ultimasVentas,
      poco_stock: pocoStock
    }
  });
}));

module.exports = router;
