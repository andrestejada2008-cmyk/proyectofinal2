-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 08-12-2026 a las 20:51:11
-- Versión del servidor: 10.11.16-MariaDB
-- Versión de PHP: 8.3.36

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `proyecto_django`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL,
  `name` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `auth_group`
--

INSERT INTO `auth_group` (`id`, `name`) VALUES
(1, 'Administrador'),
(3, 'Cliente'),
(2, 'Empleado');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `auth_permission`
--

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
(1, 'Can add permission', 1, 'add_permission'),
(2, 'Can change permission', 1, 'change_permission'),
(3, 'Can delete permission', 1, 'delete_permission'),
(4, 'Can view permission', 1, 'view_permission'),
(5, 'Can add group', 2, 'add_group'),
(6, 'Can change group', 2, 'change_group'),
(7, 'Can delete group', 2, 'delete_group'),
(8, 'Can view group', 2, 'view_group'),
(9, 'Can add user', 3, 'add_user'),
(10, 'Can change user', 3, 'change_user'),
(11, 'Can delete user', 3, 'delete_user'),
(12, 'Can view user', 3, 'view_user'),
(13, 'Can add content type', 4, 'add_contenttype'),
(14, 'Can change content type', 4, 'change_contenttype'),
(15, 'Can delete content type', 4, 'delete_contenttype'),
(16, 'Can view content type', 4, 'view_contenttype'),
(17, 'Can add session', 5, 'add_session'),
(18, 'Can change session', 5, 'change_session'),
(19, 'Can delete session', 5, 'delete_session'),
(20, 'Can view session', 5, 'view_session'),
(21, 'Can add cliente', 6, 'add_cliente'),
(22, 'Can change cliente', 6, 'change_cliente'),
(23, 'Can delete cliente', 6, 'delete_cliente'),
(24, 'Can view cliente', 6, 'view_cliente'),
(25, 'Can add mensaje contacto', 7, 'add_mensajecontacto'),
(26, 'Can change mensaje contacto', 7, 'change_mensajecontacto'),
(27, 'Can delete mensaje contacto', 7, 'delete_mensajecontacto'),
(28, 'Can view mensaje contacto', 7, 'view_mensajecontacto'),
(29, 'Can add proveedor', 8, 'add_proveedor'),
(30, 'Can change proveedor', 8, 'change_proveedor'),
(31, 'Can delete proveedor', 8, 'delete_proveedor'),
(32, 'Can view proveedor', 8, 'view_proveedor'),
(33, 'Can add servicio', 9, 'add_servicio'),
(34, 'Can change servicio', 9, 'change_servicio'),
(35, 'Can delete servicio', 9, 'delete_servicio'),
(36, 'Can view servicio', 9, 'view_servicio'),
(37, 'Can add producto', 10, 'add_producto'),
(38, 'Can change producto', 10, 'change_producto'),
(39, 'Can delete producto', 10, 'delete_producto'),
(40, 'Can view producto', 10, 'view_producto'),
(41, 'Can add venta', 11, 'add_venta'),
(42, 'Can change venta', 11, 'change_venta'),
(43, 'Can delete venta', 11, 'delete_venta'),
(44, 'Can view venta', 11, 'view_venta'),
(45, 'Can add detalle venta', 12, 'add_detalleventa'),
(46, 'Can change detalle venta', 12, 'change_detalleventa'),
(47, 'Can delete detalle venta', 12, 'delete_detalleventa'),
(48, 'Can view detalle venta', 12, 'view_detalleventa'),
(49, 'Can add categoria', 13, 'add_categoria'),
(50, 'Can change categoria', 13, 'change_categoria'),
(51, 'Can delete categoria', 13, 'delete_categoria'),
(52, 'Can view categoria', 13, 'view_categoria');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_user`
--

DROP TABLE IF EXISTS `auth_user`;
CREATE TABLE `auth_user` (
  `id` int(11) NOT NULL,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `auth_user`
--

INSERT INTO `auth_user` (`id`, `password`, `last_login`, `is_superuser`, `username`, `first_name`, `last_name`, `email`, `is_staff`, `is_active`, `date_joined`) VALUES
(1, 'pbkdf2_sha256$720000$V9wC7OGh3zreSKnQc7sR3G$LLZGmhZLemzZcSMc6mTOjNS/RlkvlHAWD3r4E3UFq70=', NULL, 0, 'admin_demo', 'Andrés', 'Admin', 'admin@puntocreativo.com', 1, 1, '2026-12-07 22:32:20.213674'),
(2, 'pbkdf2_sha256$720000$K4FYP71unk3E64WMbqmYMf$hYcTVAOQveglQt7m25QGC7/V3769E64UlcoAzp6mYIw=', NULL, 0, 'empleado_demo', 'Elena', 'Rojas', 'empleado@puntocreativo.com', 1, 1, '2026-12-07 22:32:20.417176'),
(3, 'pbkdf2_sha256$720000$oV2eeHefavQ9Gd5n9tY8hN$NrXEvUjllEYc/6p1mEUQNOE7HZRdGsd6/BH7IY/4SfQ=', NULL, 0, 'cliente_demo', 'Camilo', 'Torres', 'cliente@puntocreativo.com', 0, 1, '2026-12-07 22:32:20.606224'),
(4, 'pbkdf2_sha256$720000$Xp5S1LG1hGS5djvLpaIqX1$m3rkaN1s1hrD+j6fnSKQJu2MkOnTCSaC5Hf6MsVhw/8=', '2026-12-08 14:38:31.024062', 1, 'admin', '', '', 'andrestejada2008@gmail.com', 1, 1, '2026-12-08 14:37:44.067065');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_user_groups`
--

DROP TABLE IF EXISTS `auth_user_groups`;
CREATE TABLE `auth_user_groups` (
  `id` bigint(20) NOT NULL,
  `user_id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `auth_user_groups`
--

INSERT INTO `auth_user_groups` (`id`, `user_id`, `group_id`) VALUES
(4, 1, 1),
(5, 2, 2),
(6, 3, 3);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_user_user_permissions`
--

DROP TABLE IF EXISTS `auth_user_user_permissions`;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint(20) NOT NULL,
  `user_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `categoria`
--

DROP TABLE IF EXISTS `categoria`;
CREATE TABLE `categoria` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(60) NOT NULL,
  `descripcion` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `categoria`
--

INSERT INTO `categoria` (`id`, `nombre`, `descripcion`) VALUES
(1, 'Escolar', 'Cuadernos y útiles para estudiar'),
(2, 'Oficina', 'Papelería para la oficina y el hogar'),
(3, 'Arte y manualidades', 'Colores, marcadores y pegantes'),
(4, 'Copistería', 'Fotocopias, impresiones y acabados'),
(5, 'Diseño', 'Tarjetas, invitaciones y afiches');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cliente`
--

DROP TABLE IF EXISTS `cliente`;
CREATE TABLE `cliente` (
  `id` bigint(20) NOT NULL,
  `documento` varchar(20) NOT NULL,
  `nombre` varchar(60) NOT NULL,
  `apellido` varchar(60) NOT NULL,
  `telefono` varchar(20) NOT NULL,
  `email` varchar(60) NOT NULL,
  `direccion` varchar(150) NOT NULL,
  `tipo_documento` varchar(3) NOT NULL,
  `usuario_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `cliente`
--

INSERT INTO `cliente` (`id`, `documento`, `nombre`, `apellido`, `telefono`, `email`, `direccion`, `tipo_documento`, `usuario_id`) VALUES
(1, '1001001001', 'María', 'Gómez', '3001112233', 'maria@correo.com', 'Calle 1 # 2-3', 'CC', NULL),
(2, '1002002002', 'Carlos', 'Pérez', '3104445566', 'carlos@correo.com', 'Carrera 4 # 5-6', 'CC', NULL),
(3, '1003003003', 'Laura', 'Restrepo', '3157778899', 'laura@correo.com', 'Avenida 7 # 8-9', 'CC', NULL),
(4, '1004004004', 'Camilo', 'Torres', '3201234567', 'cliente@puntocreativo.com', 'Calle 9 # 10-11', 'CC', 3);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `detalleventa`
--

DROP TABLE IF EXISTS `detalleventa`;
CREATE TABLE `detalleventa` (
  `id` bigint(20) NOT NULL,
  `cantidad` int(10) UNSIGNED NOT NULL CHECK (`cantidad` >= 0),
  `precio_unitario` bigint(20) NOT NULL,
  `subtotal` bigint(20) NOT NULL,
  `producto_id` bigint(20) DEFAULT NULL,
  `venta_id` bigint(20) NOT NULL,
  `servicio_id` bigint(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `detalleventa`
--

INSERT INTO `detalleventa` (`id`, `cantidad`, `precio_unitario`, `subtotal`, `producto_id`, `venta_id`, `servicio_id`) VALUES
(1, 3, 8500, 25500, 1, 1, NULL),
(2, 1, 14500, 14500, 3, 1, NULL),
(3, 2, 19900, 39800, 2, 2, NULL),
(4, 1, 16900, 16900, 5, 3, NULL),
(5, 2, 4500, 9000, 7, 3, NULL),
(6, 2, 12900, 25800, 6, 4, NULL),
(7, 3, 3900, 11700, 8, 4, NULL),
(8, 2, 3500, 7000, NULL, 5, 2),
(9, 4, 6800, 27200, 4, 5, NULL),
(10, 2, 8500, 17000, 1, 6, NULL),
(11, 2, 14500, 29000, 3, 7, NULL),
(12, 50, 100, 5000, NULL, 7, 1),
(13, 1, 4500, 4500, 7, 8, NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `django_content_type`
--

INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
(2, 'auth', 'group'),
(1, 'auth', 'permission'),
(3, 'auth', 'user'),
(4, 'contenttypes', 'contenttype'),
(13, 'newproj', 'categoria'),
(6, 'newproj', 'cliente'),
(12, 'newproj', 'detalleventa'),
(7, 'newproj', 'mensajecontacto'),
(10, 'newproj', 'producto'),
(8, 'newproj', 'proveedor'),
(9, 'newproj', 'servicio'),
(11, 'newproj', 'venta'),
(5, 'sessions', 'session');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `django_migrations`
--

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
(1, 'contenttypes', '0001_initial', '2026-12-07 22:32:19.526811'),
(2, 'contenttypes', '0002_remove_content_type_name', '2026-12-07 22:32:19.540369'),
(3, 'auth', '0001_initial', '2026-12-07 22:32:19.598379'),
(4, 'auth', '0002_alter_permission_name_max_length', '2026-12-07 22:32:19.605825'),
(5, 'auth', '0003_alter_user_email_max_length', '2026-12-07 22:32:19.611506'),
(6, 'auth', '0004_alter_user_username_opts', '2026-12-07 22:32:19.615110'),
(7, 'auth', '0005_alter_user_last_login_null', '2026-12-07 22:32:19.621563'),
(8, 'auth', '0006_require_contenttypes_0002', '2026-12-07 22:32:19.622060'),
(9, 'auth', '0007_alter_validators_add_error_messages', '2026-12-07 22:32:19.625361'),
(10, 'auth', '0008_alter_user_username_max_length', '2026-12-07 22:32:19.632121'),
(11, 'auth', '0009_alter_user_last_name_max_length', '2026-12-07 22:32:19.655600'),
(12, 'auth', '0010_alter_group_name_max_length', '2026-12-07 22:32:19.661051'),
(13, 'auth', '0011_update_proxy_permissions', '2026-12-07 22:32:19.664587'),
(14, 'auth', '0012_alter_user_first_name_max_length', '2026-12-07 22:32:19.669676'),
(15, 'newproj', '0001_initial', '2026-12-07 22:32:19.704913'),
(16, 'newproj', '0002_roles_categorias_pedidos', '2026-12-07 22:32:19.790946'),
(17, 'newproj', '0003_crear_roles', '2026-12-07 22:32:19.803616'),
(18, 'sessions', '0001_initial', '2026-12-07 22:32:19.807956');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `django_session`
--

DROP TABLE IF EXISTS `django_session`;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `django_session`
--

INSERT INTO `django_session` (`session_key`, `session_data`, `expire_date`) VALUES
('dc6wcyhyzbzgj6h67yurk6qkth2zdicu', '.eJxVjEEOwiAQRe_C2pABmVJcuu8ZyAwwUjVtUtqV8e7apAvd_vfef6lI21rj1soSx6wuyqnT78aUHmXaQb7TdJt1mqd1GVnvij5o08Ocy_N6uH8HlVr91sWAyQjcJ99lcQEAyaBNiELIAsAsubep8xKS9RioiO-cOJAzsC_q_QHnnDgv:1xb11D:37n8CdpBBqpXCBb_t6a35Bg3o55SI7OVwVIyEjXHNwE', '2026-12-22 14:38:31.037420');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `mensajecontacto`
--

DROP TABLE IF EXISTS `mensajecontacto`;
CREATE TABLE `mensajecontacto` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(80) NOT NULL,
  `email` varchar(80) NOT NULL,
  `telefono` varchar(20) NOT NULL,
  `mensaje` longtext NOT NULL,
  `fecha` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `producto`
--

DROP TABLE IF EXISTS `producto`;
CREATE TABLE `producto` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(30) NOT NULL,
  `precio` bigint(20) NOT NULL,
  `foto` varchar(100) NOT NULL,
  `cantidad` bigint(20) NOT NULL,
  `descripcion` varchar(150) NOT NULL,
  `fecha` date NOT NULL,
  `visible` tinyint(1) NOT NULL,
  `proveedor_id` bigint(20) NOT NULL,
  `categoria_id` bigint(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `producto`
--

INSERT INTO `producto` (`id`, `nombre`, `precio`, `foto`, `cantidad`, `descripcion`, `fecha`, `visible`, `proveedor_id`, `categoria_id`) VALUES
(1, 'Cuaderno argollado 100 hojas', 8500, 'demo-producto-1.svg', 55, 'Cuaderno argollado cuadriculado con tapa dura.', '2026-12-08', 1, 1, 1),
(2, 'Resma papel carta 500 hojas', 19900, 'demo-producto-2.svg', 38, 'Papel blanco tamaño carta de 75 g, ideal para impresión.', '2026-12-08', 1, 1, 2),
(3, 'Caja de esferos x12', 14500, 'demo-producto-3.svg', 32, 'Esferos de tinta azul de punto medio, caja de 12 unidades.', '2026-12-08', 1, 1, 2),
(4, 'Carpeta legajadora oficio', 6800, 'demo-producto-4.svg', 46, 'Carpeta legajadora tamaño oficio con gancho metálico.', '2026-12-08', 1, 1, 2),
(5, 'Lápices de colores x24', 16900, 'demo-producto-5.svg', 27, 'Estuche de 24 lápices de colores de alta pigmentación.', '2026-12-08', 1, 2, 3),
(6, 'Marcadores permanentes x6', 12900, 'demo-producto-6.svg', 28, 'Set de 6 marcadores de colores surtidos de punta redonda.', '2026-12-08', 1, 2, 3),
(7, 'Tijeras escolares', 4500, 'demo-producto-7.svg', 43, 'Tijeras con punta redondeada y mango ergonómico.', '2026-12-08', 1, 2, 1),
(8, 'Pegante en barra 40 g', 3900, 'demo-producto-8.svg', 67, 'Pegante en barra no tóxico, fácil de aplicar.', '2026-12-08', 1, 2, 3);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `proveedor`
--

DROP TABLE IF EXISTS `proveedor`;
CREATE TABLE `proveedor` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(150) NOT NULL,
  `direccion` varchar(150) NOT NULL,
  `nit` varchar(20) NOT NULL,
  `email` varchar(50) NOT NULL,
  `observaciones` varchar(255) NOT NULL,
  `estado` varchar(10) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `proveedor`
--

INSERT INTO `proveedor` (`id`, `nombre`, `direccion`, `nit`, `email`, `observaciones`, `estado`) VALUES
(1, 'Distribuidora Papelera del Norte', 'Carrera 50 # 30-20, Medellín', '900123456', 'ventas@papeleradelnorte.com', 'Útiles escolares y de oficina al por mayor', 'Activo'),
(2, 'Útiles y Más S.A.S.', 'Calle 10 # 40-15, Itagüí', '900654321', 'pedidos@utilesymas.com', 'Marcadores, colores y arte', 'Activo');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `servicio`
--

DROP TABLE IF EXISTS `servicio`;
CREATE TABLE `servicio` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(60) NOT NULL,
  `descripcion` longtext NOT NULL,
  `precio` bigint(20) DEFAULT NULL,
  `foto` varchar(100) NOT NULL,
  `visible` tinyint(1) NOT NULL,
  `categoria_id` bigint(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `servicio`
--

INSERT INTO `servicio` (`id`, `nombre`, `descripcion`, `precio`, `foto`, `visible`, `categoria_id`) VALUES
(1, 'Fotocopias e impresiones', 'Copias e impresiones en blanco y negro o a color, en el momento y con buena calidad.', 100, 'demo-servicio-1.svg', 1, 4),
(2, 'Anillado y empastado', 'Anillamos y empastamos trabajos, tesis y documentos para que se vean impecables.', 3500, 'demo-servicio-2.svg', 1, 4),
(3, 'Plastificado de documentos', 'Protegemos carnés, diplomas y documentos con plastificado en varios tamaños.', 2500, 'demo-servicio-3.svg', 1, 4),
(4, 'Tarjetas e invitaciones', 'Diseño e impresión de tarjetas de presentación, invitaciones y afiches.', 25000, 'demo-servicio-4.svg', 1, 5);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `venta`
--

DROP TABLE IF EXISTS `venta`;
CREATE TABLE `venta` (
  `id` bigint(20) NOT NULL,
  `fecha` datetime(6) NOT NULL,
  `total` bigint(20) NOT NULL,
  `observaciones` varchar(255) NOT NULL,
  `cliente_id` bigint(20) NOT NULL,
  `vendedor_id` int(11) DEFAULT NULL,
  `estado` varchar(15) NOT NULL,
  `origen` varchar(10) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `venta`
--

INSERT INTO `venta` (`id`, `fecha`, `total`, `observaciones`, `cliente_id`, `vendedor_id`, `estado`, `origen`) VALUES
(1, '2026-12-02 10:30:00.000000', 40000, '', 1, 2, 'Entregado', 'Mostrador'),
(2, '2026-12-03 10:30:00.000000', 39800, '', 2, 2, 'Entregado', 'Mostrador'),
(3, '2026-12-04 10:30:00.000000', 25900, '', 4, NULL, 'Entregado', 'Web'),
(4, '2026-12-05 10:30:00.000000', 37500, '', 3, 2, 'Entregado', 'Mostrador'),
(5, '2026-12-06 10:30:00.000000', 34200, '', 4, NULL, 'En preparación', 'Web'),
(6, '2026-12-07 10:30:00.000000', 17000, '', 1, NULL, 'Confirmado', 'Web'),
(7, '2026-12-08 10:30:00.000000', 34000, '', 4, NULL, 'Pendiente', 'Web'),
(8, '2026-12-08 10:30:00.000000', 4500, '', 2, NULL, 'Cancelado', 'Web');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `auth_group`
--
ALTER TABLE `auth_group`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

--
-- Indices de la tabla `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  ADD KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`);

--
-- Indices de la tabla `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`);

--
-- Indices de la tabla `auth_user`
--
ALTER TABLE `auth_user`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- Indices de la tabla `auth_user_groups`
--
ALTER TABLE `auth_user_groups`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  ADD KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`);

--
-- Indices de la tabla `auth_user_user_permissions`
--
ALTER TABLE `auth_user_user_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  ADD KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`);

--
-- Indices de la tabla `categoria`
--
ALTER TABLE `categoria`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nombre` (`nombre`);

--
-- Indices de la tabla `cliente`
--
ALTER TABLE `cliente`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `documento` (`documento`),
  ADD UNIQUE KEY `usuario_id` (`usuario_id`);

--
-- Indices de la tabla `detalleventa`
--
ALTER TABLE `detalleventa`
  ADD PRIMARY KEY (`id`),
  ADD KEY `detalleventa_venta_id_d67b5168_fk_venta_id` (`venta_id`),
  ADD KEY `detalleventa_servicio_id_18c349e4_fk_servicio_id` (`servicio_id`),
  ADD KEY `detalleventa_producto_id_b26d2e0b_fk_producto_id` (`producto_id`);

--
-- Indices de la tabla `django_content_type`
--
ALTER TABLE `django_content_type`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`);

--
-- Indices de la tabla `django_migrations`
--
ALTER TABLE `django_migrations`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `django_session`
--
ALTER TABLE `django_session`
  ADD PRIMARY KEY (`session_key`),
  ADD KEY `django_session_expire_date_a5c62663` (`expire_date`);

--
-- Indices de la tabla `mensajecontacto`
--
ALTER TABLE `mensajecontacto`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `producto`
--
ALTER TABLE `producto`
  ADD PRIMARY KEY (`id`),
  ADD KEY `producto_proveedor_id_a09ce3bf_fk_proveedor_id` (`proveedor_id`),
  ADD KEY `producto_categoria_id_67131168_fk_categoria_id` (`categoria_id`);

--
-- Indices de la tabla `proveedor`
--
ALTER TABLE `proveedor`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nit` (`nit`);

--
-- Indices de la tabla `servicio`
--
ALTER TABLE `servicio`
  ADD PRIMARY KEY (`id`),
  ADD KEY `servicio_categoria_id_1ca6ae47_fk_categoria_id` (`categoria_id`);

--
-- Indices de la tabla `venta`
--
ALTER TABLE `venta`
  ADD PRIMARY KEY (`id`),
  ADD KEY `venta_cliente_id_23062742_fk_cliente_id` (`cliente_id`),
  ADD KEY `venta_vendedor_id_2a24288d_fk_auth_user_id` (`vendedor_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `auth_group`
--
ALTER TABLE `auth_group`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `auth_permission`
--
ALTER TABLE `auth_permission`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=53;

--
-- AUTO_INCREMENT de la tabla `auth_user`
--
ALTER TABLE `auth_user`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `auth_user_groups`
--
ALTER TABLE `auth_user_groups`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `auth_user_user_permissions`
--
ALTER TABLE `auth_user_user_permissions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `categoria`
--
ALTER TABLE `categoria`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `cliente`
--
ALTER TABLE `cliente`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `detalleventa`
--
ALTER TABLE `detalleventa`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT de la tabla `django_content_type`
--
ALTER TABLE `django_content_type`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT de la tabla `django_migrations`
--
ALTER TABLE `django_migrations`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;

--
-- AUTO_INCREMENT de la tabla `mensajecontacto`
--
ALTER TABLE `mensajecontacto`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `producto`
--
ALTER TABLE `producto`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT de la tabla `proveedor`
--
ALTER TABLE `proveedor`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `servicio`
--
ALTER TABLE `servicio`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `venta`
--
ALTER TABLE `venta`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`);

--
-- Filtros para la tabla `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`);

--
-- Filtros para la tabla `auth_user_groups`
--
ALTER TABLE `auth_user_groups`
  ADD CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  ADD CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`);

--
-- Filtros para la tabla `auth_user_user_permissions`
--
ALTER TABLE `auth_user_user_permissions`
  ADD CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`);

--
-- Filtros para la tabla `cliente`
--
ALTER TABLE `cliente`
  ADD CONSTRAINT `cliente_usuario_id_ff892797_fk_auth_user_id` FOREIGN KEY (`usuario_id`) REFERENCES `auth_user` (`id`);

--
-- Filtros para la tabla `detalleventa`
--
ALTER TABLE `detalleventa`
  ADD CONSTRAINT `detalleventa_producto_id_b26d2e0b_fk_producto_id` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`id`),
  ADD CONSTRAINT `detalleventa_servicio_id_18c349e4_fk_servicio_id` FOREIGN KEY (`servicio_id`) REFERENCES `servicio` (`id`),
  ADD CONSTRAINT `detalleventa_venta_id_d67b5168_fk_venta_id` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`id`);

--
-- Filtros para la tabla `producto`
--
ALTER TABLE `producto`
  ADD CONSTRAINT `producto_categoria_id_67131168_fk_categoria_id` FOREIGN KEY (`categoria_id`) REFERENCES `categoria` (`id`),
  ADD CONSTRAINT `producto_proveedor_id_a09ce3bf_fk_proveedor_id` FOREIGN KEY (`proveedor_id`) REFERENCES `proveedor` (`id`);

--
-- Filtros para la tabla `servicio`
--
ALTER TABLE `servicio`
  ADD CONSTRAINT `servicio_categoria_id_1ca6ae47_fk_categoria_id` FOREIGN KEY (`categoria_id`) REFERENCES `categoria` (`id`);

--
-- Filtros para la tabla `venta`
--
ALTER TABLE `venta`
  ADD CONSTRAINT `venta_cliente_id_23062742_fk_cliente_id` FOREIGN KEY (`cliente_id`) REFERENCES `cliente` (`id`),
  ADD CONSTRAINT `venta_vendedor_id_2a24288d_fk_auth_user_id` FOREIGN KEY (`vendedor_id`) REFERENCES `auth_user` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
