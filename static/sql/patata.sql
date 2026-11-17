-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: localhost
-- Tiempo de generación: 10-11-2026 a las 21:56:50
-- Versión del servidor: 8.0.43
-- Versión de PHP: 7.4.9

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `patata`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `credencial`
--

CREATE TABLE `credencial` (
  `id_credencial` int NOT NULL,
  `id_cuenta` int NOT NULL,
  `correo_cifrado` varchar(500) COLLATE utf8mb4_spanish_ci NOT NULL,
  `correo_hash` char(64) COLLATE utf8mb4_spanish_ci NOT NULL,
  `clave_hash` varchar(255) COLLATE utf8mb4_spanish_ci NOT NULL,
  `fecha_actualizacion` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_spanish_ci;

--
-- Volcado de datos para la tabla `credencial`
--

INSERT INTO `credencial` (`id_credencial`, `id_cuenta`, `correo_cifrado`, `correo_hash`, `clave_hash`, `fecha_actualizacion`) VALUES
(1, 1, 'gAAAAABq68unQyPKUVJpx73GpYySc1VEc3mtHkB3n8qbJqqveC8uO21B3xAhbjbuW87dx6UL984Mf_Lg5nZZ784p4ilawi4TutChK4KbnDgi3PBUCc8zT8U=', '2dc1478c8d2524e436db489c1b554aa4c9a76d299a062ccd8622c82ffdd09aaa', 'scrypt:32768:8:1$5vB4USCMeKXUvIBh$f5de72eddf9f5e8ad2e8c48bdf797236468f77d7840af3ceec1135252830fbe4240c59d4652715661fdca4f8a0afd0a67c803b42fceed202422dea135c4e3be5', '2026-11-04 18:19:51'),
(2, 2, 'gAAAAABq68w5hLxTnybHs8NMKJs2JxAk-nD1I3YTMk4OSLi3XyzYh2_v8_6nkK9h-vhT-oQsbjC31ySc9QTaOeY7JPnMnJS9-sLNYEZFwGeKNVNRZsaDd0c=', 'bdd40105f573bb4003046d082dd552302646ff3bdcfdd8f4457b66f29c2341ff', 'scrypt:32768:8:1$HEtIR87Tol1uWiWC$d26e9ec24c494c8c81d5050a2617a23b42b736b4ba7b00cb9ce3e333c9a234efeb1c234d1d8a2dbff56601fed18015f6505107b5eb674900e96b3b5407871a1d', '2026-11-04 18:22:17');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cuenta`
--

CREATE TABLE `cuenta` (
  `id_cuenta` int NOT NULL,
  `rol` char(1) COLLATE utf8mb4_spanish_ci NOT NULL DEFAULT 'U' COMMENT 'A = administrador, U = usuario',
  `nombre` varchar(150) COLLATE utf8mb4_spanish_ci NOT NULL,
  `telefono` varchar(20) COLLATE utf8mb4_spanish_ci DEFAULT NULL,
  `direccion` varchar(255) COLLATE utf8mb4_spanish_ci DEFAULT NULL,
  `activo` tinyint(1) NOT NULL DEFAULT '1',
  `fecha_registro` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP
) ;

--
-- Volcado de datos para la tabla `cuenta`
--

INSERT INTO `cuenta` (`id_cuenta`, `rol`, `nombre`, `telefono`, `direccion`, `activo`, `fecha_registro`) VALUES
(1, 'A', 'miguel', NULL, NULL, 1, '2026-11-04 18:19:51');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `producto`
--

CREATE TABLE `producto` (
  `id_producto` int NOT NULL,
  `nombre` varchar(100) COLLATE utf8mb4_spanish_ci NOT NULL,
  `descripcion` varchar(100) COLLATE utf8mb4_spanish_ci NOT NULL,
  `presentacion` varchar(100) COLLATE utf8mb4_spanish_ci NOT NULL,
  `imagen` varchar(100) COLLATE utf8mb4_spanish_ci NOT NULL,
  `precio_mxn` decimal(10,0) NOT NULL,
  `precio_usd` decimal(10,0) NOT NULL,
  `stock` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_spanish_ci;

--
-- Volcado de datos para la tabla `producto`
--

INSERT INTO `producto` (`id_producto`, `nombre`, `descripcion`, `presentacion`, `imagen`, `precio_mxn`, `precio_usd`, `stock`) VALUES
(1, 'MaÃ­z criollo', 'Semilla de maÃ­z blanco criollo para grano, elote y tortilla; ciclo de 120 a 150 dÃ­as', 'Bolsa 1 kg', 'MaizZeamays.jpg', 85, 5, 300),
(2, 'Frijol negro', 'Frijol negro de mata, alto rendimiento; ideal para siembra de temporal y riego', 'Bolsa 1 kg', 'FrijolPhaseolus.jpg', 95, 5, 250),
(3, 'Tomate saladette', 'Tomate saladette de crecimiento determinado, fruto firme para mesa y salsa', 'Sobre 5 g', 'TomateSolanum.jpg', 45, 3, 400),
(4, 'Chile jalapeÃ±o', 'Chile jalapeÃ±o de fruto grueso y picor medio; se adapta a clima cÃ¡lido', 'Sobre 5 g', 'ChileCapsicum.jpg', 40, 2, 350),
(5, 'Calabacita italiana', 'Calabacita verde de producciÃ³n continua; cosecha a los 50 dÃ­as de sembrada', 'Sobre 10 g', 'CalabacitaPepo.jpg', 35, 2, 320),
(6, 'Cilantro', 'Cilantro de hoja ancha de rÃ¡pida germinaciÃ³n para consumo fresco', 'Bolsa 50 g', 'CilantroSativum.jpg', 30, 2, 500),
(7, 'Zanahoria', 'Zanahoria de raÃ­z larga y color naranja intenso para suelos sueltos', 'Sobre 10 g', 'ZanahoriaDaucus.jpg', 30, 2, 450),
(8, 'Cebolla blanca', 'Cebolla blanca de bulbo mediano; se siembra en almÃ¡cigo y se trasplanta', 'Sobre 5 g', 'CebollaAllium.jpg', 40, 2, 380),
(9, 'Lechuga romana', 'Lechuga romana de hojas crujientes; crece mejor en clima fresco', 'Sobre 5 g', 'LechugaLactuca.jpg', 28, 2, 420),
(10, 'RÃ¡bano rojo', 'RÃ¡bano de raÃ­z redonda y roja; cosecha rÃ¡pida en 25 a 30 dÃ­as', 'Sobre 10 g', 'RabanoRaphanus.jpg', 25, 1, 480),
(11, 'Pepino', 'Pepino de fruto verde oscuro para ensalada; requiere tutoreo o suelo amplio', 'Sobre 10 g', 'PepinoCucumis.jpg', 32, 2, 360),
(12, 'SandÃ­a Crimson', 'SandÃ­a de pulpa roja dulce y fruto grande para climas cÃ¡lidos', 'Sobre 10 g', 'SandiaCitrullus.jpg', 55, 3, 260),
(13, 'MelÃ³n cantaloupe', 'MelÃ³n de cÃ¡scara reticulada y pulpa naranja muy aromÃ¡tica', 'Sobre 10 g', 'MelonCucumis.jpg', 50, 3, 240),
(14, 'Espinaca', 'Espinaca de hoja lisa y verde oscuro; ideal para otoÃ±o e invierno', 'Bolsa 50 g', 'EspinacaSpinacia.jpg', 35, 2, 340),
(15, 'Betabel', 'Betabel de raÃ­z globosa y roja, para consumo en fresco o cocido', 'Sobre 10 g', 'BetabelBeta.jpg', 30, 2, 310),
(16, 'BrÃ³coli', 'BrÃ³coli de cabeza compacta verde azulada para clima templado', 'Sobre 5 g', 'BrocoliBrassica.jpg', 42, 2, 280),
(17, 'Repollo', 'Repollo de cabeza redonda y firme, buena conservaciÃ³n poscosecha', 'Sobre 5 g', 'RepolloBrassica.jpg', 38, 2, 300),
(18, 'Albahaca', 'Albahaca de hoja verde aromÃ¡tica para cocina, maceta o huerto', 'Sobre 5 g', 'AlbahacaOcimum.jpg', 30, 2, 400),
(19, 'Perejil', 'Perejil de hoja rizada para uso culinario; germinaciÃ³n lenta', 'Sobre 5 g', 'PerejilPetrosel.jpg', 28, 2, 370),
(20, 'Calabaza de Castilla', 'Calabaza de pulpa dulce y semilla comestible (pepita), vigorosa', 'Sobre 20 g', 'CalabazaMoschata.jpg', 45, 3, 290),
(21, 'Chile habanero', 'Chile habanero de picor muy alto y aroma frutal; clima cÃ¡lido', 'Sobre 3 g', 'HabaneroChinense.jpg', 55, 3, 220),
(22, 'Pimiento morrÃ³n', 'Pimiento morrÃ³n verde que madura a rojo; fruto grueso para mesa', 'Sobre 5 g', 'PimientoCapsicum.jpg', 48, 3, 270),
(23, 'Berenjena', 'Berenjena morada larga, planta productiva en clima cÃ¡lido', 'Sobre 5 g', 'BerenjenaSolanum.jpg', 42, 2, 230),
(24, 'ChÃ­charo', 'ChÃ­charo de vaina verde y semilla dulce; prefiere clima fresco', 'Bolsa 250 g', 'ChicharoPisum.jpg', 60, 3, 330),
(25, 'AjonjolÃ­', 'AjonjolÃ­ blanco para grano y consumo; resistente a la sequÃ­a', 'Bolsa 500 g', 'AjonjoliSesamum.jpg', 90, 5, 200),
(26, 'Trigo', 'Trigo harinero de grano duro para panificaciÃ³n; siembra otoÃ±o-invierno', 'Costal 25 kg', 'TrigoTriticum.jpg', 650, 36, 120),
(27, 'Arroz', 'Arroz de grano largo para cultivo en tierras con riego o inundadas', 'Costal 25 kg', 'ArrozOryza.jpg', 720, 40, 100),
(28, 'Sorgo grano', 'Sorgo de grano rojo tolerante a sequÃ­a, para alimento animal', 'Costal 25 kg', 'SorgoSorghum.jpg', 480, 27, 150),
(29, 'Cebada', 'Cebada maltera de ciclo corto, para cerveza y forraje', 'Costal 25 kg', 'CebadaHordeum.jpg', 560, 31, 130),
(30, 'Avena', 'Avena de grano y forraje, de rÃ¡pido establecimiento y buen macollo', 'Costal 25 kg', 'AvenaSativa.jpg', 420, 24, 160),
(31, 'Soya', 'Soya de alto contenido de proteÃ­na y aceite; fija nitrÃ³geno al suelo', 'Costal 25 kg', 'SoyaGlycine.jpg', 780, 43, 110),
(32, 'Cacahuate', 'Cacahuate de vaina corta, para aceite, botana y mantequilla', 'Bolsa 5 kg', 'CacahuateArachis.jpg', 350, 19, 140),
(33, 'Girasol', 'Girasol de semilla oleaginosa y flor grande, de buena floraciÃ³n', 'Bolsa 1 kg', 'GirasolHelianth.jpg', 120, 7, 210),
(34, 'Alfalfa', 'Alfalfa perenne de alto valor forrajero y gran contenido proteico', 'Bolsa 10 kg', 'AlfalfaMedicago.jpg', 890, 49, 90),
(35, 'Garbanzo', 'Garbanzo blanco tipo kabuli, de alto valor comercial y buena sanidad', 'Bolsa 5 kg', 'GarbanzoCicer.jpg', 420, 23, 115),
(36, 'Lenteja', 'Lenteja de grano pequeÃ±o y ciclo corto; tolera suelos pobres', 'Bolsa 5 kg', 'LentejaLens.jpg', 380, 21, 105),
(37, 'Haba', 'Haba de grano grande para consumo seco o verde; clima fresco', 'Bolsa 5 kg', 'HabaViciafaba.jpg', 310, 17, 125),
(38, 'Canola', 'Canola de semilla oleaginosa de bajo contenido de Ã¡cido erÃºcico', 'Bolsa 5 kg', 'CanolaBrassica.jpg', 450, 25, 95),
(39, 'AlgodÃ³n', 'AlgodÃ³n de fibra larga y buen rendimiento; clima cÃ¡lido y seco', 'Bolsa 10 kg', 'AlgodonGossypium.jpg', 950, 53, 80),
(40, 'Amaranto', 'Amaranto de grano nutritivo, sin gluten, tradicional en MÃ©xico', 'Bolsa 1 kg', 'AmarantoAmarant.jpg', 110, 6, 185),
(41, 'ChÃ­a', 'ChÃ­a de semilla rica en omega 3, de cultivo en clima templado', 'Bolsa 1 kg', 'ChiaSalvia.jpg', 140, 8, 175),
(42, 'CÃ¡rtamo', 'CÃ¡rtamo oleaginoso resistente a sequÃ­a, para aceite y forraje', 'Bolsa 10 kg', 'CartamoCarthamus.jpg', 520, 29, 85),
(43, 'Ryegrass', 'Ryegrass perenne para pasto y cobertura; germinaciÃ³n rÃ¡pida', 'Bolsa 10 kg', 'RaygrasLolium.jpg', 480, 27, 140),
(44, 'TrÃ©bol blanco', 'TrÃ©bol blanco rastrero que fija nitrÃ³geno, ideal para praderas', 'Bolsa 1 kg', 'TrebolTrifolium.jpg', 260, 14, 120),
(45, 'Pasto SudÃ¡n', 'Pasto SudÃ¡n de crecimiento veloz, para forraje y ensilado', 'Bolsa 10 kg', 'PastoSudan.jpg', 430, 24, 130),
(46, 'Triticale', 'Triticale hÃ­brido de trigo y centeno, para grano y forraje', 'Costal 25 kg', 'TriticaleHibrido.jpg', 520, 29, 75),
(47, 'Linaza', 'Linaza de semilla oleaginosa y fibra, de ciclo anual', 'Bolsa 1 kg', 'LinazaLinum.jpg', 95, 5, 190),
(48, 'Mostaza', 'Mostaza blanca para grano, abono verde y control de plagas del suelo', 'Bolsa 1 kg', 'MostazaSinapis.jpg', 80, 4, 160),
(49, 'CempasÃºchil', 'CempasÃºchil de flor naranja, usado como cultivo trampa y ornamental', 'Sobre 10 g', 'CempasuchilTage.jpg', 35, 2, 300),
(50, 'Centeno', 'Centeno de grano y abono verde; tolera frÃ­o y suelos pobres', 'Costal 25 kg', 'CentenoSecale.jpg', 460, 26, 70);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuario`
--

CREATE TABLE `usuario` (
  `id` int NOT NULL,
  `nombre` varchar(150) COLLATE utf8mb4_spanish_ci NOT NULL,
  `correo` varchar(150) COLLATE utf8mb4_spanish_ci NOT NULL,
  `clave` varchar(200) COLLATE utf8mb4_spanish_ci NOT NULL,
  `perfil` char(1) CHARACTER SET utf8mb4 COLLATE utf8mb4_spanish_ci NOT NULL DEFAULT 'u'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_spanish_ci;

--
-- Volcado de datos para la tabla `usuario`
--

INSERT INTO `usuario` (`id`, `nombre`, `correo`, `clave`, `perfil`) VALUES
(1, 'patata', 'patata123@alumnos.udg.mx', 'scrypt:32768:8:1$7bh51chgulTeZ3BN$2f745218ce5a69ef00b07aabd1795cb410837f6b2a00e81910d39fb522dc1f14d7a5f4f2b3bbd3dd9862513ccd6c28ae619a9032e7df94f1e2a43c14ba902029', 'u'),
(3, 'patatisima', 'patata@gmail.com', 'scrypt:32768:8:1$MYN8fHD4GrRo3K8H$4ad00013888a500540adbb08b014d119cadd8743b6f35c169703ac096648e164877ca649b58712bdf4773af5740a117e7e7bb808b5d2aa414d578c0e7c62ecfc', 'U'),
(4, 'Miguel', 'miguel.avila5094@alumnos.udg.mx', 'scrypt:32768:8:1$oVzpIZnTxz2e68BY$9a5905331f53270aaece8bf637d4559b8fa8ff5cfe9835e01de184867760a56cec210d8830a6515e2a77b303bbb909effac9f12eb7f43d5fdfecc72772c093d3', 'A');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `credencial`
--
ALTER TABLE `credencial`
  ADD PRIMARY KEY (`id_credencial`),
  ADD UNIQUE KEY `uq_credencial_cuenta` (`id_cuenta`),
  ADD UNIQUE KEY `uq_credencial_correo` (`correo_hash`);

--
-- Indices de la tabla `cuenta`
--
ALTER TABLE `cuenta`
  ADD PRIMARY KEY (`id_cuenta`);

--
-- Indices de la tabla `producto`
--
ALTER TABLE `producto`
  ADD PRIMARY KEY (`id_producto`);

--
-- Indices de la tabla `usuario`
--
ALTER TABLE `usuario`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `correo` (`correo`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `credencial`
--
ALTER TABLE `credencial`
  MODIFY `id_credencial` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `cuenta`
--
ALTER TABLE `cuenta`
  MODIFY `id_cuenta` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `producto`
--
ALTER TABLE `producto`
  MODIFY `id_producto` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=51;

--
-- AUTO_INCREMENT de la tabla `usuario`
--
ALTER TABLE `usuario`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
