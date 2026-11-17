-- Opcional: patata.py ya agrega esta columna sola la primera vez que se guarda un producto desde la modal.
-- Si prefieres hacerlo a mano en phpMyAdmin (pestaña SQL, base de datos `patata`), ejecuta:
ALTER TABLE `producto`
  ADD COLUMN `categoria` varchar(50) NOT NULL DEFAULT 'Consumo humano';
