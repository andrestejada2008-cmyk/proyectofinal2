# Backend de Papelería Punto Creativo (Node.js + Express + MySQL)

API REST que usa la misma base de datos `proyecto_django` del proyecto Django. Los usuarios se guardan con el mismo formato de contraseña de Django, así que una cuenta creada en un sistema funciona en el otro.

## Puesta en marcha
1. XAMPP con MySQL encendido (puerto 3307).
2. Si todavía no corrió `python manage.py migrate` en Django, cree las tablas con `npm run db:init`.
3. En esta carpeta:

       npm install
       copy .env.example .env
       npm start

   API en http://127.0.0.1:4000/api (pruebe http://127.0.0.1:4000/api/salud).
4. Para crear el primer administrador use `python manage.py createsuperuser` en Django.

## Autenticación
`POST /api/auth/login` devuelve un token. Envíelo en cada petición protegida: `Authorization: Bearer <token>`.
Los usuarios normales solo ven lo público; los administradores (`is_staff` o superusuario) acceden al resto.

## Rutas
Públicas
- `GET /api/publico/productos`
- `GET /api/publico/servicios`
- `POST /api/publico/contacto`  `{nombre, email, telefono, mensaje}`
- `POST /api/auth/login`  `{usuario, clave}`
- `POST /api/auth/registro`  `{usuario, nombre, apellido, email, clave, confirmar, acepto}`

Con sesión
- `GET /api/auth/perfil`
- `POST /api/auth/cambiar-clave`  `{actual, nueva, confirmar}`

Solo administradores
- CRUD (`GET /`, `GET /:id`, `POST /`, `PUT /:id`, `DELETE /:id`): `/api/productos`, `/api/servicios`, `/api/clientes`, `/api/proveedores`
- `/api/ventas`: `GET /`, `GET /:id`, `POST /` con `{cliente_id, observaciones, items: [{producto_id, cantidad}]}`, `PUT /:id` (cliente y observaciones), `DELETE /:id` (devuelve el inventario)
- `/api/mensajes`: `GET /`, `DELETE /:id`
- `/api/usuarios`: `GET /`, `PUT /:id` con `{personal, activo}`, `DELETE /:id`
- `GET /api/panel/resumen`

Respuestas: `{ ok: true, datos }` o `{ ok: false, mensaje, errores }`.
