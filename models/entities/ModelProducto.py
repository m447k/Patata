import os
import uuid
from flask import current_app, url_for
from werkzeug.utils import secure_filename


class ModelProducto():

    @classmethod
    def imagen(cls, nombre):
        # Ruta de la foto en static/img; si el archivo todavía no existe muestra sin-imagen.svg (sin JavaScript)
        nombre = os.path.basename(nombre or '')
        return url_for('static', filename='img/' + (nombre if os.path.isfile(os.path.join(current_app.static_folder, 'img', nombre)) else 'sin-imagen.svg'))

    @classmethod
    def guardar(cls, db, f, imagen, id=None):
        # INSERT (id=None) o UPDATE de un producto en la tabla `producto`. Devuelve el mensaje para flash().
        try:
            n, d, p, cat = f['nombre'].strip(), f['descripcion'].strip(), f['presentacion'].strip(), f['categoria']
            mxn, usd, stock = int(round(float(f['precio_mxn']))), int(round(float(f['precio_usd']))), int(f['stock'])
            nuevo = int(f['id_producto']) if f.get('id_producto', '').strip() else None
        except ValueError:
            return 'El ID, los precios y el stock deben ser números'
        if not n or not d or not p or max(len(n), len(d), len(p)) > 100 or cat not in ('Consumo humano', 'Uso agrícola') or min(mxn, usd, stock) < 0:
            return 'Datos no válidos: nombre, descripción y presentación (máx. 100 caracteres), categoría, precios y stock'
        archivo = ruta = None
        carpeta = os.path.join(current_app.static_folder, 'img')
        if imagen is not None and imagen.filename:
            base, ext = os.path.splitext(secure_filename(imagen.filename))
            if ext.lower() not in ('.png', '.jpg', '.jpeg', '.gif', '.webp'):
                return 'La imagen debe ser PNG, JPG, GIF o WEBP'
            archivo = base[:60] + ext.lower()
            if os.path.exists(os.path.join(carpeta, archivo)):  # no pisar una foto que ya existe
                archivo = base[:60] + '_' + uuid.uuid4().hex[:6] + ext.lower()
            ruta = os.path.join(carpeta, archivo)
            imagen.save(ruta)
        elif id is None:
            return 'Selecciona la imagen del producto'
        cursor = db.connection.cursor()
        try:
            if id is None:
                cursor.execute('INSERT INTO producto(id_producto, nombre, descripcion, presentacion, imagen, precio_mxn, precio_usd, stock, categoria) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)',
                               (nuevo, n, d, p, archivo, mxn, usd, stock, cat))
            else:
                cursor.execute('UPDATE producto SET nombre=%s, descripcion=%s, presentacion=%s, precio_mxn=%s, precio_usd=%s, stock=%s, categoria=%s WHERE id_producto=%s',
                               (n, d, p, mxn, usd, stock, cat, id))
                if archivo:
                    cursor.execute('UPDATE producto SET imagen=%s WHERE id_producto=%s', (archivo, id))
                # los carritos que ya tenían este producto pasan a cobrar el precio nuevo
                cursor.execute("UPDATE carrito SET precio_unitario = (SELECT CASE WHEN carrito.moneda = 'USD' THEN p.precio_usd ELSE p.precio_mxn END FROM producto p WHERE p.id_producto = carrito.id_producto) WHERE id_producto=%s", (id,))
            db.connection.commit()
            return 'Producto registrado con éxito' if id is None else 'La base de datos ha sido actualizada'
        except Exception as ex:
            db.connection.rollback()
            if ruta:
                os.remove(ruta)
            return 'No se pudo guardar el producto (¿el ID ya existe?)'
        finally:
            cursor.close()

    @classmethod
    def eliminar(cls, db, id):
        # DELETE. Los carritos con este producto se borran solos (ON DELETE CASCADE); los pedidos ya pagados conservan su historial.
        cursor = db.connection.cursor()
        cursor.execute("DELETE FROM producto WHERE id_producto=%s", (id,))
        db.connection.commit()
        cursor.close()
        return 'Producto eliminado'
