const express = require('express');
const cors = require('cors');
const { origenes } = require('./config');
const { noEncontrada, manejadorErrores } = require('./middleware/errores');

const app = express();

app.disable('x-powered-by');
app.use(cors({ origin: origenes.length ? origenes : true }));
app.use(express.json({ limit: '100kb' }));
app.use((req, res, next) => {
  res.set('Cache-Control', 'no-store');
  next();
});

app.get('/api', (req, res) => res.json({
  ok: true,
  servicio: 'papeleria-backend',
  mensaje: 'API de papelería funcionando.',
  rutas: {
    salud: 'GET /api/salud',
    publico: ['GET /api/publico/productos', 'GET /api/publico/servicios', 'POST /api/publico/contacto'],
    auth: ['POST /api/auth/login', 'POST /api/auth/registro', 'GET /api/auth/perfil', 'POST /api/auth/cambiar-clave'],
    panel: 'GET /api/panel/resumen (requiere token)',
    privadas: ['/api/usuarios', '/api/ventas', '/api/proveedores', '/api/clientes', '/api/servicios', '/api/productos', '/api/mensajes']
  }
}));
app.get('/api/salud', (req, res) => res.json({ ok: true, servicio: 'papeleria-backend' }));
app.use('/api/publico', require('./routes/publico'));
app.use('/api/auth', require('./routes/auth'));
app.use('/api/panel', require('./routes/panel'));
app.use('/api/usuarios', require('./routes/usuarios'));
app.use('/api/ventas', require('./routes/ventas'));
app.use('/api', require('./routes/entidades'));

app.use(noEncontrada);
app.use(manejadorErrores);

module.exports = app;
