-- =====================================================================================================
-- patata.sql — base de datos `patata` para IMPORTAR en phpMyAdmin (pestaña "Importar").
-- Tablas (6):  usuario · producto · carrito · tarjeta · pedido · detalle_pedido
--
-- QUÉ HACE AL IMPORTARLO
--   * usuario: NO se borra. Si ya existe se conserva con todas sus cuentas; si no existe se crea con tus
--     3 cuentas de siempre (con su contraseña hasheada). Los perfiles quedan en mayúscula: A = administrador,
--     U = usuario final.
--   * producto, carrito, tarjeta, pedido y detalle_pedido SÍ se vuelven a crear (se borran y se cargan de nuevo).
--     El catálogo vuelve a cargar los 50 productos de static/csv/productos.csv con los acentos corregidos
--     (antes los acentos se veían como caracteres raros). Si agregaste productos a mano desde la página, vuelve a agregarlos después.
--   * Las tablas viejas `cuenta` y `credencial` ya no las usa la página y no se tocan; puedes borrarlas desde
--     phpMyAdmin cuando quieras.
--
-- RELACIONES (todas con llave foránea):
--   usuario 1 ──< carrito >── 1 producto          (carrito es la tabla de relación usuario ↔ producto)
--   usuario 1 ──< tarjeta
--   usuario 1 ──< pedido >── 1 tarjeta
--   pedido  1 ──< detalle_pedido >── 1 producto   (detalle_pedido es la tabla de relación pedido ↔ producto)
-- =====================================================================================================

CREATE DATABASE IF NOT EXISTS `patata` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_spanish_ci;
USE `patata`;
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- Se borran primero las tablas que dependen de otras (hijas) y al final producto.
DROP TABLE IF EXISTS `detalle_pedido`, `pedido`, `tarjeta`, `carrito`, `producto`;

-- -----------------------------------------------------------------------------------------------------
-- 1. USUARIO: administradores y compradores en una sola tabla.
--    nombre y correo van tal cual; la clave se guarda SOLO como hash (scrypt de Werkzeug).
--    perfil: 'A' = administrador, 'U' = usuario final.
-- -----------------------------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `usuario` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(150) NOT NULL,
  `correo` varchar(150) NOT NULL,
  `clave` varchar(255) NOT NULL COMMENT 'hash de la contraseña, nunca el texto',
  `perfil` char(1) NOT NULL DEFAULT 'U' COMMENT 'A = administrador, U = usuario',
  PRIMARY KEY (`id`),
  UNIQUE KEY `correo` (`correo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_spanish_ci;

-- Si la tabla ya existía con perfil 'u' minúscula por defecto, se corrige.
ALTER TABLE `usuario` ALTER COLUMN `perfil` SET DEFAULT 'U';
UPDATE `usuario` SET `perfil` = UPPER(`perfil`);

-- Tus cuentas actuales (INSERT IGNORE: si ya están, no se duplican).
INSERT IGNORE INTO `usuario` (`id`, `nombre`, `correo`, `clave`, `perfil`) VALUES
(1, 'patata', 'patata123@alumnos.udg.mx', 'scrypt:32768:8:1$7bh51chgulTeZ3BN$2f745218ce5a69ef00b07aabd1795cb410837f6b2a00e81910d39fb522dc1f14d7a5f4f2b3bbd3dd9862513ccd6c28ae619a9032e7df94f1e2a43c14ba902029', 'U'),
(3, 'patatisima', 'patata@gmail.com', 'scrypt:32768:8:1$MYN8fHD4GrRo3K8H$4ad00013888a500540adbb08b014d119cadd8743b6f35c169703ac096648e164877ca649b58712bdf4773af5740a117e7e7bb808b5d2aa414d578c0e7c62ecfc', 'U'),
(4, 'Miguel', 'miguel.avila5094@alumnos.udg.mx', 'scrypt:32768:8:1$oVzpIZnTxz2e68BY$9a5905331f53270aaece8bf637d4559b8fa8ff5cfe9835e01de184867760a56cec210d8830a6515e2a77b303bbb909effac9f12eb7f43d5fdfecc72772c093d3', 'A');

-- -----------------------------------------------------------------------------------------------------
-- 2. PRODUCTO: inventario. Es la tabla que el administrador edita desde el botón "Productos".
--    categoria: 'Consumo humano' o 'Uso agrícola' (va al final para que SELECT * entregue las columnas en este orden:
--    id_producto, nombre, descripcion, presentacion, imagen, precio_mxn, precio_usd, stock, categoria).
--    imagen: archivo dentro de static/img/.
-- -----------------------------------------------------------------------------------------------------
CREATE TABLE `producto` (
  `id_producto` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(100) NOT NULL,
  `presentacion` varchar(100) NOT NULL,
  `imagen` varchar(100) NOT NULL COMMENT 'archivo dentro de static/img/',
  `precio_mxn` decimal(10,0) NOT NULL,
  `precio_usd` decimal(10,0) NOT NULL,
  `stock` int NOT NULL DEFAULT 0,
  `categoria` varchar(50) NOT NULL DEFAULT 'Consumo humano',
  PRIMARY KEY (`id_producto`),
  CONSTRAINT `ck_producto_categoria` CHECK (`categoria` IN ('Consumo humano', 'Uso agrícola')),
  CONSTRAINT `ck_producto_precio` CHECK (`precio_mxn` >= 0 AND `precio_usd` >= 0),
  CONSTRAINT `ck_producto_stock` CHECK (`stock` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_spanish_ci;

-- -----------------------------------------------------------------------------------------------------
-- 3. CARRITO: una fila por producto de cada comprador (tabla de relación usuario ↔ producto).
--    Agregar el mismo producto otra vez suma la cantidad (UNIQUE por usuario + producto + moneda).
--    Si se borra el usuario o el producto, sus filas del carrito se borran solas (ON DELETE CASCADE).
-- -----------------------------------------------------------------------------------------------------
CREATE TABLE `carrito` (
  `id_carrito` int NOT NULL AUTO_INCREMENT,
  `id_usuario` int NOT NULL,
  `id_producto` int NOT NULL,
  `cantidad` int NOT NULL,
  `precio_unitario` decimal(10,0) NOT NULL,
  `moneda` char(3) NOT NULL DEFAULT 'MXN',
  `fecha_agregado` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_carrito`),
  UNIQUE KEY `uq_carrito_item` (`id_usuario`, `id_producto`, `moneda`),
  KEY `ix_carrito_producto` (`id_producto`),
  CONSTRAINT `fk_carrito_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_carrito_producto` FOREIGN KEY (`id_producto`) REFERENCES `producto` (`id_producto`) ON DELETE CASCADE,
  CONSTRAINT `ck_carrito_cantidad` CHECK (`cantidad` > 0),
  CONSTRAINT `ck_carrito_moneda` CHECK (`moneda` IN ('MXN', 'USD'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_spanish_ci;

-- -----------------------------------------------------------------------------------------------------
-- 4. TARJETA: tarjetas de PRUEBA que se guardan al pagar desde la modal del carrito.
--    Número, vencimiento y CVV se guardan solo como hash (no se pueden leer). Se ve titular, marca y últimos 4.
-- -----------------------------------------------------------------------------------------------------
CREATE TABLE `tarjeta` (
  `id_tarjeta` int NOT NULL AUTO_INCREMENT,
  `id_usuario` int NOT NULL,
  `titular` varchar(100) NOT NULL,
  `marca` varchar(20) NOT NULL,
  `ultimos4` char(4) NOT NULL,
  `numero_hash` varchar(255) NOT NULL,
  `vencimiento_hash` varchar(255) NOT NULL,
  `cvv_hash` varchar(255) NOT NULL,
  `fecha_registro` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_tarjeta`),
  KEY `ix_tarjeta_usuario` (`id_usuario`),
  CONSTRAINT `fk_tarjeta_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_spanish_ci;

-- -----------------------------------------------------------------------------------------------------
-- 5. PEDIDO: una compra pagada (un pedido por moneda). Guarda quién pagó, con qué tarjeta y el total.
-- -----------------------------------------------------------------------------------------------------
CREATE TABLE `pedido` (
  `id_pedido` int NOT NULL AUTO_INCREMENT,
  `id_usuario` int NOT NULL,
  `id_tarjeta` int DEFAULT NULL,
  `moneda` char(3) NOT NULL,
  `total` decimal(12,0) NOT NULL,
  `fecha_pedido` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_pedido`),
  KEY `ix_pedido_usuario` (`id_usuario`),
  KEY `ix_pedido_tarjeta` (`id_tarjeta`),
  CONSTRAINT `fk_pedido_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_pedido_tarjeta` FOREIGN KEY (`id_tarjeta`) REFERENCES `tarjeta` (`id_tarjeta`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_spanish_ci;

-- -----------------------------------------------------------------------------------------------------
-- 6. DETALLE_PEDIDO: productos de cada pedido (tabla de relación pedido ↔ producto).
--    Guarda nombre y precio de ese momento; si el producto se borra después, el historial se conserva
--    (id_producto pasa a NULL).
-- -----------------------------------------------------------------------------------------------------
CREATE TABLE `detalle_pedido` (
  `id_detalle` int NOT NULL AUTO_INCREMENT,
  `id_pedido` int NOT NULL,
  `id_producto` int DEFAULT NULL,
  `nombre` varchar(100) NOT NULL,
  `cantidad` int NOT NULL,
  `precio_unitario` decimal(10,0) NOT NULL,
  PRIMARY KEY (`id_detalle`),
  KEY `ix_detalle_pedido` (`id_pedido`),
  KEY `ix_detalle_producto` (`id_producto`),
  CONSTRAINT `fk_detalle_pedido` FOREIGN KEY (`id_pedido`) REFERENCES `pedido` (`id_pedido`) ON DELETE CASCADE,
  CONSTRAINT `fk_detalle_producto` FOREIGN KEY (`id_producto`) REFERENCES `producto` (`id_producto`) ON DELETE SET NULL,
  CONSTRAINT `ck_detalle_cantidad` CHECK (`cantidad` > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_spanish_ci;

-- -----------------------------------------------------------------------------------------------------
-- DATOS: los 50 productos (mismos de static/csv/productos.csv). Las categorías las asigné yo:
-- 1-25, 40, 41 y 47 = Consumo humano; el resto = Uso agrícola. Se pueden cambiar desde "Productos" > Editar.
-- -----------------------------------------------------------------------------------------------------
INSERT INTO `producto` (`id_producto`, `categoria`, `nombre`, `descripcion`, `presentacion`, `imagen`, `precio_mxn`, `precio_usd`, `stock`) VALUES
(1, 'Consumo humano', 'Maíz criollo', 'Semilla de maíz blanco criollo para grano, elote y tortilla; ciclo de 120 a 150 días', 'Bolsa 1 kg', 'MaizZeamays.jpg', 85, 5, 300),
(2, 'Consumo humano', 'Frijol negro', 'Frijol negro de mata, alto rendimiento; ideal para siembra de temporal y riego', 'Bolsa 1 kg', 'FrijolPhaseolus.jpg', 95, 5, 250),
(3, 'Consumo humano', 'Tomate saladette', 'Tomate saladette de crecimiento determinado, fruto firme para mesa y salsa', 'Sobre 5 g', 'TomateSolanum.jpg', 45, 3, 400),
(4, 'Consumo humano', 'Chile jalapeño', 'Chile jalapeño de fruto grueso y picor medio; se adapta a clima cálido', 'Sobre 5 g', 'ChileCapsicum.jpg', 40, 2, 350),
(5, 'Consumo humano', 'Calabacita italiana', 'Calabacita verde de producción continua; cosecha a los 50 días de sembrada', 'Sobre 10 g', 'CalabacitaPepo.jpg', 35, 2, 320),
(6, 'Consumo humano', 'Cilantro', 'Cilantro de hoja ancha de rápida germinación para consumo fresco', 'Bolsa 50 g', 'CilantroSativum.jpg', 30, 2, 500),
(7, 'Consumo humano', 'Zanahoria', 'Zanahoria de raíz larga y color naranja intenso para suelos sueltos', 'Sobre 10 g', 'ZanahoriaDaucus.jpg', 30, 2, 450),
(8, 'Consumo humano', 'Cebolla blanca', 'Cebolla blanca de bulbo mediano; se siembra en almácigo y se trasplanta', 'Sobre 5 g', 'CebollaAllium.jpg', 40, 2, 380),
(9, 'Consumo humano', 'Lechuga romana', 'Lechuga romana de hojas crujientes; crece mejor en clima fresco', 'Sobre 5 g', 'LechugaLactuca.jpg', 28, 2, 420),
(10, 'Consumo humano', 'Rábano rojo', 'Rábano de raíz redonda y roja; cosecha rápida en 25 a 30 días', 'Sobre 10 g', 'RabanoRaphanus.jpg', 25, 1, 480),
(11, 'Consumo humano', 'Pepino', 'Pepino de fruto verde oscuro para ensalada; requiere tutoreo o suelo amplio', 'Sobre 10 g', 'PepinoCucumis.jpg', 32, 2, 360),
(12, 'Consumo humano', 'Sandía Crimson', 'Sandía de pulpa roja dulce y fruto grande para climas cálidos', 'Sobre 10 g', 'SandiaCitrullus.jpg', 55, 3, 260),
(13, 'Consumo humano', 'Melón cantaloupe', 'Melón de cáscara reticulada y pulpa naranja muy aromática', 'Sobre 10 g', 'MelonCucumis.jpg', 50, 3, 240),
(14, 'Consumo humano', 'Espinaca', 'Espinaca de hoja lisa y verde oscuro; ideal para otoño e invierno', 'Bolsa 50 g', 'EspinacaSpinacia.jpg', 35, 2, 340),
(15, 'Consumo humano', 'Betabel', 'Betabel de raíz globosa y roja, para consumo en fresco o cocido', 'Sobre 10 g', 'BetabelBeta.jpg', 30, 2, 310),
(16, 'Consumo humano', 'Brócoli', 'Brócoli de cabeza compacta verde azulada para clima templado', 'Sobre 5 g', 'BrocoliBrassica.jpg', 42, 2, 280),
(17, 'Consumo humano', 'Repollo', 'Repollo de cabeza redonda y firme, buena conservación poscosecha', 'Sobre 5 g', 'RepolloBrassica.jpg', 38, 2, 300),
(18, 'Consumo humano', 'Albahaca', 'Albahaca de hoja verde aromática para cocina, maceta o huerto', 'Sobre 5 g', 'AlbahacaOcimum.jpg', 30, 2, 400),
(19, 'Consumo humano', 'Perejil', 'Perejil de hoja rizada para uso culinario; germinación lenta', 'Sobre 5 g', 'PerejilPetrosel.jpg', 28, 2, 370),
(20, 'Consumo humano', 'Calabaza de Castilla', 'Calabaza de pulpa dulce y semilla comestible (pepita), vigorosa', 'Sobre 20 g', 'CalabazaMoschata.jpg', 45, 3, 290),
(21, 'Consumo humano', 'Chile habanero', 'Chile habanero de picor muy alto y aroma frutal; clima cálido', 'Sobre 3 g', 'HabaneroChinense.jpg', 55, 3, 220),
(22, 'Consumo humano', 'Pimiento morrón', 'Pimiento morrón verde que madura a rojo; fruto grueso para mesa', 'Sobre 5 g', 'PimientoCapsicum.jpg', 48, 3, 270),
(23, 'Consumo humano', 'Berenjena', 'Berenjena morada larga, planta productiva en clima cálido', 'Sobre 5 g', 'BerenjenaSolanum.jpg', 42, 2, 230),
(24, 'Consumo humano', 'Chícharo', 'Chícharo de vaina verde y semilla dulce; prefiere clima fresco', 'Bolsa 250 g', 'ChicharoPisum.jpg', 60, 3, 330),
(25, 'Consumo humano', 'Ajonjolí', 'Ajonjolí blanco para grano y consumo; resistente a la sequía', 'Bolsa 500 g', 'AjonjoliSesamum.jpg', 90, 5, 200),
(26, 'Uso agrícola', 'Trigo', 'Trigo harinero de grano duro para panificación; siembra otoño-invierno', 'Costal 25 kg', 'TrigoTriticum.jpg', 650, 36, 120),
(27, 'Uso agrícola', 'Arroz', 'Arroz de grano largo para cultivo en tierras con riego o inundadas', 'Costal 25 kg', 'ArrozOryza.jpg', 720, 40, 100),
(28, 'Uso agrícola', 'Sorgo grano', 'Sorgo de grano rojo tolerante a sequía, para alimento animal', 'Costal 25 kg', 'SorgoSorghum.jpg', 480, 27, 150),
(29, 'Uso agrícola', 'Cebada', 'Cebada maltera de ciclo corto, para cerveza y forraje', 'Costal 25 kg', 'CebadaHordeum.jpg', 560, 31, 130),
(30, 'Uso agrícola', 'Avena', 'Avena de grano y forraje, de rápido establecimiento y buen macollo', 'Costal 25 kg', 'AvenaSativa.jpg', 420, 24, 160),
(31, 'Uso agrícola', 'Soya', 'Soya de alto contenido de proteína y aceite; fija nitrógeno al suelo', 'Costal 25 kg', 'SoyaGlycine.jpg', 780, 43, 110),
(32, 'Uso agrícola', 'Cacahuate', 'Cacahuate de vaina corta, para aceite, botana y mantequilla', 'Bolsa 5 kg', 'CacahuateArachis.jpg', 350, 19, 140),
(33, 'Uso agrícola', 'Girasol', 'Girasol de semilla oleaginosa y flor grande, de buena floración', 'Bolsa 1 kg', 'GirasolHelianth.jpg', 120, 7, 210),
(34, 'Uso agrícola', 'Alfalfa', 'Alfalfa perenne de alto valor forrajero y gran contenido proteico', 'Bolsa 10 kg', 'AlfalfaMedicago.jpg', 890, 49, 90),
(35, 'Uso agrícola', 'Garbanzo', 'Garbanzo blanco tipo kabuli, de alto valor comercial y buena sanidad', 'Bolsa 5 kg', 'GarbanzoCicer.jpg', 420, 23, 115),
(36, 'Uso agrícola', 'Lenteja', 'Lenteja de grano pequeño y ciclo corto; tolera suelos pobres', 'Bolsa 5 kg', 'LentejaLens.jpg', 380, 21, 105),
(37, 'Uso agrícola', 'Haba', 'Haba de grano grande para consumo seco o verde; clima fresco', 'Bolsa 5 kg', 'HabaViciafaba.jpg', 310, 17, 125),
(38, 'Uso agrícola', 'Canola', 'Canola de semilla oleaginosa de bajo contenido de ácido erúcico', 'Bolsa 5 kg', 'CanolaBrassica.jpg', 450, 25, 95),
(39, 'Uso agrícola', 'Algodón', 'Algodón de fibra larga y buen rendimiento; clima cálido y seco', 'Bolsa 10 kg', 'AlgodonGossypium.jpg', 950, 53, 80),
(40, 'Consumo humano', 'Amaranto', 'Amaranto de grano nutritivo, sin gluten, tradicional en México', 'Bolsa 1 kg', 'AmarantoAmarant.jpg', 110, 6, 185),
(41, 'Consumo humano', 'Chía', 'Chía de semilla rica en omega 3, de cultivo en clima templado', 'Bolsa 1 kg', 'ChiaSalvia.jpg', 140, 8, 175),
(42, 'Uso agrícola', 'Cártamo', 'Cártamo oleaginoso resistente a sequía, para aceite y forraje', 'Bolsa 10 kg', 'CartamoCarthamus.jpg', 520, 29, 85),
(43, 'Uso agrícola', 'Ryegrass', 'Ryegrass perenne para pasto y cobertura; germinación rápida', 'Bolsa 10 kg', 'RaygrasLolium.jpg', 480, 27, 140),
(44, 'Uso agrícola', 'Trébol blanco', 'Trébol blanco rastrero que fija nitrógeno, ideal para praderas', 'Bolsa 1 kg', 'TrebolTrifolium.jpg', 260, 14, 120),
(45, 'Uso agrícola', 'Pasto Sudán', 'Pasto Sudán de crecimiento veloz, para forraje y ensilado', 'Bolsa 10 kg', 'PastoSudan.jpg', 430, 24, 130),
(46, 'Uso agrícola', 'Triticale', 'Triticale híbrido de trigo y centeno, para grano y forraje', 'Costal 25 kg', 'TriticaleHibrido.jpg', 520, 29, 75),
(47, 'Consumo humano', 'Linaza', 'Linaza de semilla oleaginosa y fibra, de ciclo anual', 'Bolsa 1 kg', 'LinazaLinum.jpg', 95, 5, 190),
(48, 'Uso agrícola', 'Mostaza', 'Mostaza blanca para grano, abono verde y control de plagas del suelo', 'Bolsa 1 kg', 'MostazaSinapis.jpg', 80, 4, 160),
(49, 'Uso agrícola', 'Cempasúchil', 'Cempasúchil de flor naranja, usado como cultivo trampa y ornamental', 'Sobre 10 g', 'CempasuchilTage.jpg', 35, 2, 300),
(50, 'Uso agrícola', 'Centeno', 'Centeno de grano y abono verde; tolera frío y suelos pobres', 'Costal 25 kg', 'CentenoSecale.jpg', 460, 26, 70);

SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================================================================
-- CONSULTAS DE EJEMPLO CON INNER JOIN (las mismas ideas que usa la página; pruébalas en la pestaña SQL)
-- =====================================================================================================
-- Carrito de cada usuario con el nombre del producto (INNER JOIN de 3 tablas):
--   SELECT u.nombre AS comprador, p.nombre AS producto, c.cantidad, c.precio_unitario, c.moneda,
--          c.cantidad * c.precio_unitario AS subtotal
--   FROM carrito c
--   INNER JOIN usuario  u ON u.id = c.id_usuario
--   INNER JOIN producto p ON p.id_producto = c.id_producto
--   ORDER BY u.nombre;
--
-- Qué se compró en cada pedido y con qué tarjeta:
--   SELECT pe.id_pedido, u.nombre, t.marca, t.ultimos4, d.nombre AS producto, d.cantidad, pe.total, pe.moneda
--   FROM pedido pe
--   INNER JOIN usuario        u ON u.id = pe.id_usuario
--   INNER JOIN detalle_pedido d ON d.id_pedido = pe.id_pedido
--   LEFT  JOIN tarjeta        t ON t.id_tarjeta = pe.id_tarjeta;
