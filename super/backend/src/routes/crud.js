const express = require('express');
const { consulta } = require('../db');
const { ErrorHttp, envolver } = require('../utils/errores');
const { validarEsquema } = require('../utils/validar');

function crearCrud({ tabla, esquema, orden, mapear = (f) => f, antesDeGuardar }) {
  const router = express.Router();
  const columnas = Object.keys(esquema);

  const buscar = async (id) => {
    const filas = await consulta(`SELECT * FROM ${tabla} WHERE id = ?`, [id]);
    if (!filas.length) throw new ErrorHttp(404, 'Registro no encontrado.');
    return filas[0];
  };

  const identificador = (req) => {
    const id = Number(req.params.id);
    if (!Number.isInteger(id) || id < 1) throw new ErrorHttp(400, 'El identificador no es válido.');
    return id;
  };

  router.get('/', envolver(async (req, res) => {
    const filas = await consulta(`SELECT * FROM ${tabla} ORDER BY ${orden}`);
    res.json({ ok: true, datos: filas.map(mapear) });
  }));

  router.get('/:id', envolver(async (req, res) => {
    res.json({ ok: true, datos: mapear(await buscar(identificador(req))) });
  }));

  router.post('/', envolver(async (req, res) => {
    const { datos, errores } = validarEsquema(req.body, esquema);
    if (errores.length) throw new ErrorHttp(400, 'Hay datos inválidos.', errores);
    if (antesDeGuardar) await antesDeGuardar(datos);
    const resultado = await consulta(
      `INSERT INTO ${tabla} (${columnas.join(', ')}) VALUES (${columnas.map(() => '?').join(', ')})`,
      columnas.map((c) => datos[c])
    );
    res.status(201).json({ ok: true, datos: mapear(await buscar(resultado.insertId)) });
  }));

  router.put('/:id', envolver(async (req, res) => {
    const id = identificador(req);
    await buscar(id);
    const { datos, errores } = validarEsquema(req.body, esquema, true);
    if (errores.length) throw new ErrorHttp(400, 'Hay datos inválidos.', errores);
    const campos = Object.keys(datos);
    if (!campos.length) throw new ErrorHttp(400, 'No se envió ningún dato para actualizar.');
    if (antesDeGuardar) await antesDeGuardar(datos);
    await consulta(
      `UPDATE ${tabla} SET ${campos.map((c) => `${c} = ?`).join(', ')} WHERE id = ?`,
      [...campos.map((c) => datos[c]), id]
    );
    res.json({ ok: true, datos: mapear(await buscar(id)) });
  }));

  router.delete('/:id', envolver(async (req, res) => {
    const id = identificador(req);
    await buscar(id);
    await consulta(`DELETE FROM ${tabla} WHERE id = ?`, [id]);
    res.json({ ok: true, mensaje: 'Registro eliminado correctamente.' });
  }));

  return router;
}

module.exports = { crearCrud };
