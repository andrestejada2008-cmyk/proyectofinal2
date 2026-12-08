const express = require('express');
const { consulta, transaccion } = require('../db');
const { soloPersonal } = require('../middleware/auth');
const { ErrorHttp, envolver } = require('../utils/errores');

const router = express.Router();
router.use(soloPersonal);

const identificador = (req) => {
  const id = Number(req.params.id);
  if (!Number.isInteger(id) || id < 1) throw new ErrorHttp(400, 'El identificador no es válido.');
  return id;
};

const cargarVenta = async (id) => {
  const ventas = await consulta(
    `SELECT v.*, CONCAT(c.nombre, ' ', c.apellido) AS cliente, c.documento AS cliente_documento,
            u.username AS vendedor_usuario
     FROM venta v
     JOIN cliente c ON c.id = v.cliente_id
     LEFT JOIN auth_user u ON u.id = v.vendedor_id
     WHERE v.id = ?`,
    [id]
  );
  if (!ventas.length) throw new ErrorHttp(404, 'Venta no encontrada.');
  const detalles = await consulta(
    `SELECT d.id, d.producto_id, p.nombre AS producto, d.cantidad, d.precio_unitario, d.subtotal
     FROM detalleventa d JOIN producto p ON p.id = d.producto_id
     WHERE d.venta_id = ? ORDER BY d.id`,
    [id]
  );
  return { ...ventas[0], detalles };
};

router.get('/', envolver(async (req, res) => {
  const filas = await consulta(
    `SELECT v.id, v.fecha, v.total, v.observaciones, v.cliente_id, CONCAT(c.nombre, ' ', c.apellido) AS cliente
     FROM venta v JOIN cliente c ON c.id = v.cliente_id
     ORDER BY v.fecha DESC, v.id DESC`
  );
  res.json({ ok: true, datos: filas });
}));

router.get('/:id', envolver(async (req, res) => {
  res.json({ ok: true, datos: await cargarVenta(identificador(req)) });
}));

router.post('/', envolver(async (req, res) => {
  const { cliente_id: clienteId, observaciones = '', items } = req.body || {};
  const errores = [];
  if (!Number.isInteger(Number(clienteId)) || Number(clienteId) < 1) errores.push('Seleccione un cliente.');
  if (typeof observaciones !== 'string' || observaciones.length > 255) errores.push('Las observaciones no pueden superar 255 caracteres.');
  if (!Array.isArray(items) || !items.length) errores.push('Agregue al menos un producto a la venta.');
  const cantidades = new Map();
  (Array.isArray(items) ? items : []).forEach((item, indice) => {
    const productoId = Number(item && item.producto_id);
    const cantidad = Number(item && item.cantidad);
    if (!Number.isInteger(productoId) || productoId < 1) {
      errores.push(`Fila ${indice + 1}: seleccione un producto.`);
    } else if (!Number.isInteger(cantidad) || cantidad < 1) {
      errores.push(`Fila ${indice + 1}: la cantidad debe ser un número mayor que cero.`);
    } else {
      cantidades.set(productoId, (cantidades.get(productoId) || 0) + cantidad);
    }
  });
  if (errores.length) throw new ErrorHttp(400, 'Hay datos inválidos.', errores);

  const idVenta = await transaccion(async (conexion) => {
    const [clientes] = await conexion.query('SELECT id FROM cliente WHERE id = ?', [Number(clienteId)]);
    if (!clientes.length) throw new ErrorHttp(400, 'El cliente indicado no existe.');
    const ids = [...cantidades.keys()];
    const [productos] = await conexion.query('SELECT id, nombre, precio, cantidad FROM producto WHERE id IN (?) FOR UPDATE', [ids]);
    const porId = new Map(productos.map((p) => [Number(p.id), p]));
    for (const [id, cantidad] of cantidades) {
      const producto = porId.get(id);
      if (!producto) throw new ErrorHttp(400, `El producto ${id} no existe.`);
      if (cantidad > producto.cantidad) {
        throw new ErrorHttp(409, `Solo hay ${producto.cantidad} unidades de "${producto.nombre}" (pidió ${cantidad}).`);
      }
    }
    const [venta] = await conexion.query(
      'INSERT INTO venta (cliente_id, vendedor_id, fecha, total, observaciones) VALUES (?, ?, NOW(), 0, ?)',
      [Number(clienteId), req.usuario.id, observaciones.trim()]
    );
    let total = 0;
    for (const [id, cantidad] of cantidades) {
      const producto = porId.get(id);
      const subtotal = Number(producto.precio) * cantidad;
      await conexion.query(
        'INSERT INTO detalleventa (venta_id, producto_id, cantidad, precio_unitario, subtotal) VALUES (?, ?, ?, ?, ?)',
        [venta.insertId, id, cantidad, producto.precio, subtotal]
      );
      await conexion.query('UPDATE producto SET cantidad = cantidad - ? WHERE id = ?', [cantidad, id]);
      total += subtotal;
    }
    await conexion.query('UPDATE venta SET total = ? WHERE id = ?', [total, venta.insertId]);
    return venta.insertId;
  });

  res.status(201).json({ ok: true, datos: await cargarVenta(idVenta) });
}));

router.put('/:id', envolver(async (req, res) => {
  const id = identificador(req);
  await cargarVenta(id);
  const { cliente_id: clienteId, observaciones } = req.body || {};
  const cambios = [];
  const valores = [];
  if (clienteId !== undefined) {
    if (!Number.isInteger(Number(clienteId)) || Number(clienteId) < 1) throw new ErrorHttp(400, 'Seleccione un cliente.');
    cambios.push('cliente_id = ?');
    valores.push(Number(clienteId));
  }
  if (observaciones !== undefined) {
    if (typeof observaciones !== 'string' || observaciones.length > 255) throw new ErrorHttp(400, 'Las observaciones no pueden superar 255 caracteres.');
    cambios.push('observaciones = ?');
    valores.push(observaciones.trim());
  }
  if (!cambios.length) throw new ErrorHttp(400, 'No se envió ningún dato para actualizar.');
  await consulta(`UPDATE venta SET ${cambios.join(', ')} WHERE id = ?`, [...valores, id]);
  res.json({ ok: true, datos: await cargarVenta(id) });
}));

router.delete('/:id', envolver(async (req, res) => {
  const id = identificador(req);
  await cargarVenta(id);
  await transaccion(async (conexion) => {
    await conexion.query(
      `UPDATE producto p JOIN detalleventa d ON d.producto_id = p.id
       SET p.cantidad = p.cantidad + d.cantidad WHERE d.venta_id = ?`,
      [id]
    );
    await conexion.query('DELETE FROM detalleventa WHERE venta_id = ?', [id]);
    await conexion.query('DELETE FROM venta WHERE id = ?', [id]);
  });
  res.json({ ok: true, mensaje: 'Venta eliminada. El inventario fue devuelto.' });
}));

module.exports = router;
