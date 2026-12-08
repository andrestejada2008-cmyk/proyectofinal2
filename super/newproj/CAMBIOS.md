# Cambios para cumplir los requerimientos del proyecto de trimestre

## Cómo probarlo
1. `python manage.py migrate` (aplica las migraciones 0002 y 0003: categorías, pedidos y roles).
2. `python manage.py cargar_demo` (categorías, productos, ventas y 3 usuarios de ejemplo).
3. `python manage.py runserver` y entrar a http://127.0.0.1:8000/User/login
   - `admin_demo`, `empleado_demo`, `cliente_demo` · clave de todos: `Demo#Clave2026`
   - Alternativa: importar `sql/proyecto_django.sql` en phpMyAdmin.
4. Pruebas: `python manage.py test newproj` (110 pruebas).

## Qué se agregó
- **Roles**: Administrador, Empleado y Cliente (`roles.py`). El acceso se valida en el servidor (middleware), no solo en el menú.
- **Paneles por rol** con menú lateral fijo y dashboard dinámico (`dashboard.js`, gráficas sin librerías externas).
- **Registro**: nombres, apellidos, tipo y número de documento, usuario, correo, teléfono, dirección, contraseña, confirmación y términos. Longitudes mín/máx, validación mientras se escribe, botón deshabilitado hasta que todo sea válido y consulta al servidor de correo/usuario/documento duplicado. Las mismas reglas se repiten en el servidor.
- **Login**: acepta usuario o correo, botón siempre activo, límites de longitud y mensaje de error genérico.
- **Contraseña**: mínimo 10 caracteres con mayúscula, minúscula, número y símbolo; guardada con hash.
- **Cliente**: carrito, confirmar pedido (descuenta inventario), mis pedidos, cancelar pedido pendiente y mi perfil.
- **Empleado/Administrador**: cambiar estado del pedido (Pendiente → Confirmado → En preparación → Entregado / Cancelado). Cancelar devuelve el inventario.
- **Categorías** (productos y servicios, con filtro en el sitio), **Roles y permisos**, **Quiénes somos** (misión, visión, valores) y pie de página con redes sociales.
- **Script SQL** con tablas, relaciones y datos de prueba: `sql/proyecto_django.sql`.

## Notas
- Los enlaces de redes sociales y los textos de misión/visión están en `settings.py` (`EMPRESA`): cámbielos por los reales.
- El backend Node de la carpeta `backend/` NO se modificó; el proyecto funciona completo con Django.
- La tabla de longitudes del documento venía desordenada; se interpretó así: nombres 2–30, apellidos 2–30, usuario 5–20, correo 6–40, documento 5–15, teléfono 7–12, dirección 5–50, contraseña 10–64.

## Cumplimiento punto por punto del documento
| Requisito | Dónde está |
|---|---|
| 2.1 Inicio, Quiénes somos, Productos, Servicios, Contacto, Registro/Login | `/`, `/quienes-somos/`, `/productos/`, `/servicios/`, `/contacto/`, `/User/login` |
| 2.2 Registro, login con correo o usuario, 3 roles, rutas protegidas | `views_usuarios.py`, `forms.py` (RegistroForm), `roles.py`, `middleware.py` |
| 2.2.1 A Longitudes mín/máx (justificadas) | `validators.py` (LIMITES) + atributos `data-min`/`data-max` en `login.html` |
| 2.2.1 B Requisitos de contraseña con indicador visual | `Public/JS/clave.js` |
| 2.2.1 C Confirmación en tiempo real | `validar.js` (`data-igual-a`) |
| 2.2.1 D Correo válido y duplicado (consulta al servidor) | `validar.js` + `/User/verificar` |
| 2.2.1 E Obligatorios y solo espacios | `validar.js` y `RegistroForm` |
| 2.2.1 F Términos y condiciones | casilla `acepto` + `/terminos/` |
| 2.2.1 G Botón deshabilitado hasta que todo sea válido | `validar.js` (`data-deshabilitar-boton`) |
| 2.2.1 H Validaciones del servidor + hash | `RegistroForm`, `AUTH_PASSWORD_VALIDATORS`, PBKDF2 de Django |
| 2.2.2 Validaciones del login, botón siempre activo, error genérico | `logint` en `views_usuarios.py` + `validar.js` |
| 2.3 Paneles por rol con sidebar fijo | `Templates/inc/header.html`, `Panel/panel.html`, `Tienda/mi_cuenta.html` |
| 2.4 CRUD de productos, servicios y usuarios; compras de clientes | `views_productos/servicios/usuarios.py`, `views_tienda.py`, `views_ventas.py` |
| 2.5 Logo, Bootstrap responsive, footer con redes y derechos, dashboard dinámico | `Public/IMG/logo.svg`, `sitio_footer.html`, `dashboard.js` |
| 2.6 Entidades (usuarios, roles, productos, servicios, categorías, pedidos, detalles, contacto) | `models.py` + tablas `auth_user`, `auth_group`, `categoria`, `venta`, `detalleventa`, `mensajecontacto`… |
| Entregable 2: script SQL | `sql/proyecto_django.sql` |

## Pendiente por parte del grupo (no es código)
- **Capturas de pantalla** (entregable 9): login, registro con errores, registro válido con botón activo, panel de cada rol, carrito, pedido, categorías, Roles y permisos.
- **Sustentación** (entregable 10): ensayen el recorrido registro → compra como cliente → atender pedido como empleado → ver dashboard como administrador.
