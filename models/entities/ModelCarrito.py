class ModelCarrito():

    @classmethod
    def listar(cls, db, id_usuario):
        # Carrito de un comprador: INNER JOIN de carrito + producto. Devuelve (filas, {moneda: total})
        cursor = db.connection.cursor()
        cursor.execute("""SELECT c.id_carrito, c.id_producto, p.nombre, p.imagen, c.cantidad, c.precio_unitario, c.moneda, p.stock
                          FROM carrito c INNER JOIN producto p ON p.id_producto = c.id_producto
                          WHERE c.id_usuario = %s ORDER BY c.id_carrito""", (id_usuario,))
        filas = cursor.fetchall()
        cursor.close()
        totales = {}
        for c in filas:
            totales[c[6]] = totales.get(c[6], 0) + c[4] * c[5]
        return filas, totales

    @classmethod
    def listar_admin(cls, db):
        # Todos los carritos: INNER JOIN de carrito + usuario + producto (más las listas para los <select>)
        cursor = db.connection.cursor()
        cursor.execute("""SELECT c.id_carrito, u.id, u.nombre, u.correo, p.id_producto, p.nombre, p.stock,
                                 c.cantidad, c.precio_unitario, c.moneda, c.fecha_agregado
                          FROM carrito c INNER JOIN usuario u ON u.id = c.id_usuario
                          INNER JOIN producto p ON p.id_producto = c.id_producto ORDER BY c.id_carrito""")
        registros = cursor.fetchall()
        cursor.execute("SELECT id, nombre, correo FROM usuario WHERE perfil = 'U' ORDER BY id")
        compradores = cursor.fetchall()
        cursor.execute("SELECT id_producto, nombre, stock FROM producto ORDER BY id_producto")
        productos = cursor.fetchall()
        cursor.close()
        return dict(registros=registros, compradores=compradores, productos=productos)

    @classmethod
    def agregar(cls, db, id_usuario, id_producto, cantidad, moneda):
        # INSERT en carrito; si el producto ya estaba (misma moneda) suma la cantidad. Devuelve el mensaje para flash().
        try:
            id_usuario, id_producto, cantidad = int(id_usuario), int(id_producto), int(cantidad)
        except ValueError:
            return 'Datos no válidos'
        if cantidad < 1 or moneda not in ('MXN', 'USD'):
            return 'La cantidad debe ser al menos 1 y la moneda MXN o USD'
        cursor = db.connection.cursor()
        try:
            cursor.execute("SELECT id FROM usuario WHERE id=%s AND perfil='U'", (id_usuario,))
            if cursor.fetchone() is None:
                return 'Elige un usuario comprador válido'
            cursor.execute("SELECT nombre, stock, precio_usd, precio_mxn FROM producto WHERE id_producto=%s", (id_producto,))
            prod = cursor.fetchone()
            if prod is None:
                return 'El producto no existe'
            cursor.execute("SELECT id_carrito, cantidad FROM carrito WHERE id_usuario=%s AND id_producto=%s AND moneda=%s", (id_usuario, id_producto, moneda))
            previo = cursor.fetchone()
            total = cantidad + (previo[1] if previo else 0)
            if total > prod[1]:
                return 'Solo hay ' + str(prod[1]) + ' unidades de ' + prod[0]
            precio = prod[2] if moneda == 'USD' else prod[3]
            if previo:
                cursor.execute("UPDATE carrito SET cantidad=%s, precio_unitario=%s WHERE id_carrito=%s", (total, precio, previo[0]))
            else:
                cursor.execute("INSERT INTO carrito(id_usuario, id_producto, cantidad, precio_unitario, moneda) VALUES (%s, %s, %s, %s, %s)", (id_usuario, id_producto, cantidad, precio, moneda))
            db.connection.commit()
            return prod[0] + ' agregado al carrito'
        finally:
            cursor.close()

    @classmethod
    def actualizar(cls, db, id, cantidad, moneda, usuario):
        # UPDATE: el comprador cambia la cantidad de SUS filas; el admin cambia cantidad y moneda de cualquiera.
        admin = usuario.perfil == 'A'
        try:
            cantidad = int(cantidad)
        except ValueError:
            return 'La cantidad debe ser un número'
        cursor = db.connection.cursor()
        try:
            cursor.execute("""SELECT p.stock, p.precio_usd, p.precio_mxn, c.moneda FROM carrito c
                              INNER JOIN producto p ON p.id_producto = c.id_producto
                              WHERE c.id_carrito=%s AND (c.id_usuario=%s OR %s)""", (id, usuario.id, admin))
            fila = cursor.fetchone()
            moneda = moneda if admin and moneda else (fila[3] if fila else None)
            if fila is None or moneda not in ('MXN', 'USD'):
                return 'Ese artículo no está en el carrito'
            if cantidad < 1 or cantidad > fila[0]:
                return 'La cantidad debe estar entre 1 y ' + str(fila[0])
            try:
                cursor.execute("UPDATE carrito SET cantidad=%s, moneda=%s, precio_unitario=%s WHERE id_carrito=%s",
                               (cantidad, moneda, fila[1] if moneda == 'USD' else fila[2], id))
                db.connection.commit()
            except Exception:
                db.connection.rollback()
                return 'Ese producto ya está en el carrito en esa moneda'
            return 'La base de datos ha sido actualizada'
        finally:
            cursor.close()

    @classmethod
    def quitar(cls, db, id, usuario):
        # DELETE: el comprador solo borra SUS filas; el admin cualquiera.
        cursor = db.connection.cursor()
        cursor.execute("DELETE FROM carrito WHERE id_carrito=%s AND (id_usuario=%s OR %s)", (id, usuario.id, usuario.perfil == 'A'))
        db.connection.commit()
        cursor.close()
        return 'Artículo quitado del carrito'
