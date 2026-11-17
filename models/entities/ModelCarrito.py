class ModelCarrito:

    @classmethod
    def agregar(cls, db, id_comprador, id_producto, cantidad, moneda):
        """Devuelve (ok, mensaje)."""
        columna = 'precio_usd' if moneda == 'USD' else 'precio_mxn'
        cursor = db.connection.cursor()
        try:
            cursor.execute(
                f"SELECT nombre, stock, {columna} FROM producto WHERE id_producto = %s AND activo = 1",
                (id_producto,))
            prod = cursor.fetchone()
            if prod is None:
                return False, "El producto no existe."
            nombre, stock, precio = prod
            cursor.execute(
                "SELECT id_carrito, cantidad FROM carrito WHERE id_comprador = %s AND id_producto = %s AND moneda = %s",
                (id_comprador, id_producto, moneda))
            fila = cursor.fetchone()
            total = cantidad + (fila[1] if fila else 0)
            if total > stock:
                return False, f"Solo hay {stock} unidades de {nombre}."
            if fila:
                cursor.execute("UPDATE carrito SET cantidad = %s, precio_unitario = %s WHERE id_carrito = %s",
                               (total, precio, fila[0]))
            else:
                cursor.execute(
                    "INSERT INTO carrito (id_comprador, id_producto, cantidad, precio_unitario, moneda) "
                    "VALUES (%s, %s, %s, %s, %s)", (id_comprador, id_producto, cantidad, precio, moneda))
            db.connection.commit()
            return True, f"{nombre} agregado al carrito."
        except Exception:
            db.connection.rollback()
            raise
        finally:
            cursor.close()

    @classmethod
    def listar(cls, db, id_comprador):
        cursor = db.connection.cursor()
        try:
            cursor.execute(
                "SELECT c.id_carrito, c.id_producto, p.nombre, p.imagen, c.cantidad, c.precio_unitario, c.moneda, p.stock "
                "FROM carrito c JOIN producto p ON p.id_producto = c.id_producto "
                "WHERE c.id_comprador = %s ORDER BY c.fecha_agregado, c.id_carrito", (id_comprador,))
            items, totales = [], {}
            for id_c, id_p, nombre, img, cant, precio, moneda, stock in cursor.fetchall():
                subtotal = cant * precio
                totales[moneda] = totales.get(moneda, 0) + subtotal
                items.append({'id_carrito': id_c, 'id_producto': id_p, 'nombre': nombre, 'imagen': img,
                              'cantidad': cant, 'stock': stock, 'moneda': moneda,
                              'precio': f"{precio:,.2f}", 'subtotal': f"{subtotal:,.2f}"})
            return items, {m: f"{t:,.2f}" for m, t in totales.items()}
        finally:
            cursor.close()

    @classmethod
    def actualizar(cls, db, id_comprador, id_carrito, cantidad):
        cursor = db.connection.cursor()
        try:
            cursor.execute(
                "SELECT p.stock FROM carrito c JOIN producto p ON p.id_producto = c.id_producto "
                "WHERE c.id_carrito = %s AND c.id_comprador = %s", (id_carrito, id_comprador))
            fila = cursor.fetchone()
            if fila is None:
                return False, "Ese artículo no está en tu carrito."
            if cantidad > fila[0]:
                return False, f"Solo hay {fila[0]} unidades disponibles."
            cursor.execute("UPDATE carrito SET cantidad = %s WHERE id_carrito = %s AND id_comprador = %s",
                           (cantidad, id_carrito, id_comprador))
            db.connection.commit()
            return True, "Cantidad actualizada."
        except Exception:
            db.connection.rollback()
            raise
        finally:
            cursor.close()

    @classmethod
    def quitar(cls, db, id_comprador, id_carrito):
        cursor = db.connection.cursor()
        try:
            cursor.execute("DELETE FROM carrito WHERE id_carrito = %s AND id_comprador = %s", (id_carrito, id_comprador))
            db.connection.commit()
        except Exception:
            db.connection.rollback()
            raise
        finally:
            cursor.close()

    @classmethod
    def contar(cls, db, id_comprador):
        cursor = db.connection.cursor()
        try:
            cursor.execute("SELECT COALESCE(SUM(cantidad), 0) FROM carrito WHERE id_comprador = %s", (id_comprador,))
            return int(cursor.fetchone()[0])
        finally:
            cursor.close()
