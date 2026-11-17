class ModelProducto:

    @classmethod
    def listar(cls, db, moneda='MXN'):
        """Productos activos agrupados por categoría: {'comestible': [...], 'agricola': [...]}"""
        columna = 'precio_usd' if moneda == 'USD' else 'precio_mxn'
        cursor = db.connection.cursor()
        try:
            cursor.execute(
                f"SELECT p.id_producto, p.categoria, p.nombre, p.descripcion, p.presentacion, p.imagen, p.{columna}, p.stock "
                "FROM producto p WHERE p.activo = 1 ORDER BY p.id_producto")
            grupos = {'comestible': [], 'agricola': []}
            for id_p, cat, nombre, desc, pres, img, precio, stock in cursor.fetchall():
                grupos.setdefault(cat, []).append({
                    'id': id_p, 'categoria': cat, 'nombre': nombre, 'descripcion': desc,
                    'presentacion': pres, 'imagen': img, 'precio': f"{precio:,.2f}", 'stock': stock})
            return grupos
        finally:
            cursor.close()
