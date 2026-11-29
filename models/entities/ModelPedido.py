import re
from datetime import date
from werkzeug.security import check_password_hash, generate_password_hash


class ModelPedido():

    @classmethod
    def listar(cls, db):
        # Pedidos pagados (INNER JOIN con usuario, LEFT JOIN con tarjeta) y los productos de cada uno (detalle_pedido)
        cursor = db.connection.cursor()
        cursor.execute("""SELECT pe.id_pedido, u.nombre, u.correo, pe.moneda, pe.total, pe.fecha_pedido, t.marca, t.ultimos4
                          FROM pedido pe INNER JOIN usuario u ON u.id = pe.id_usuario
                          LEFT JOIN tarjeta t ON t.id_tarjeta = pe.id_tarjeta ORDER BY pe.id_pedido DESC""")
        pedidos = cursor.fetchall()
        cursor.execute("""SELECT d.id_pedido, d.nombre, d.cantidad, d.precio_unitario FROM detalle_pedido d
                          INNER JOIN pedido pe ON pe.id_pedido = d.id_pedido ORDER BY d.id_detalle""")
        detalles = cursor.fetchall()
        cursor.close()
        return pedidos, detalles

    @classmethod
    def pagar(cls, db, id_usuario, f):
        # Cobra el carrito con una tarjeta de PRUEBA: la guarda hasheada en `tarjeta`, crea un pedido por moneda
        # (pedido + detalle_pedido), descuenta el stock y vacía el carrito. Devuelve el mensaje para flash().
        titular, numero = ' '.join(f['titular'].split()), re.sub(r'[\s-]', '', f['numero'])
        venc, cvv = f['vencimiento'].strip(), f['cvv'].strip()
        m = re.fullmatch(r'(0[1-9]|1[0-2])\s*/\s*(\d{2}|\d{4})', venc)
        if not 3 <= len(titular) <= 100 or not numero.isdigit() or not 13 <= len(numero) <= 19 or not m or not cvv.isdigit() or len(cvv) not in (3, 4):
            return 'Revisa los datos de la tarjeta (titular, 13 a 19 dígitos, vencimiento MM/AA y CVV de 3 o 4 dígitos)'
        mes, anio = int(m.group(1)), int(m.group(2)) % 100 + 2000
        if (anio, mes) < (date.today().year, date.today().month):
            return 'La tarjeta está vencida'
        marca = 'Visa' if numero[0] == '4' else 'Mastercard' if re.match(r'5[1-5]', numero) else 'American Express' if numero[:2] in ('34', '37') else 'Tarjeta'
        cursor = db.connection.cursor()
        try:
            # FOR UPDATE bloquea esas filas mientras se cobra, para no vender más unidades de las que hay
            cursor.execute("""SELECT c.id_producto, p.nombre, c.cantidad, c.precio_unitario, c.moneda, p.stock
                              FROM carrito c INNER JOIN producto p ON p.id_producto = c.id_producto
                              WHERE c.id_usuario=%s ORDER BY c.id_carrito FOR UPDATE""", (id_usuario,))
            items = cursor.fetchall()
            if not items:
                return 'Tu carrito está vacío'
            for i in items:
                if i[2] > i[5]:
                    return 'Solo hay ' + str(i[5]) + ' unidades de ' + i[1] + '; ajusta tu carrito'
            cursor.execute("SELECT id_tarjeta, numero_hash FROM tarjeta WHERE id_usuario=%s AND ultimos4=%s", (id_usuario, numero[-4:]))
            id_tarjeta = next((t[0] for t in cursor.fetchall() if check_password_hash(t[1], numero)), None)  # reutiliza la tarjeta si ya existe
            if id_tarjeta is None:
                cursor.execute("INSERT INTO tarjeta(id_usuario, titular, marca, ultimos4, numero_hash, vencimiento_hash, cvv_hash) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                               (id_usuario, titular, marca, numero[-4:], generate_password_hash(numero), generate_password_hash('%02d/%02d' % (mes, anio % 100)), generate_password_hash(cvv)))
                id_tarjeta = cursor.lastrowid
            pedidos = []
            for moneda in sorted({i[4] for i in items}):
                filas = [i for i in items if i[4] == moneda]
                cursor.execute("INSERT INTO pedido(id_usuario, id_tarjeta, moneda, total) VALUES (%s, %s, %s, %s)", (id_usuario, id_tarjeta, moneda, sum(i[2] * i[3] for i in filas)))
                id_pedido = cursor.lastrowid
                pedidos.append('#' + str(id_pedido))
                for i in filas:
                    cursor.execute("INSERT INTO detalle_pedido(id_pedido, id_producto, nombre, cantidad, precio_unitario) VALUES (%s, %s, %s, %s, %s)", (id_pedido, i[0], i[1], i[2], i[3]))
                    cursor.execute("UPDATE producto SET stock = stock - %s WHERE id_producto=%s AND stock >= %s", (i[2], i[0], i[2]))
                    if cursor.rowcount != 1:
                        raise Exception('Sin stock suficiente de ' + i[1])
            cursor.execute("DELETE FROM carrito WHERE id_usuario=%s", (id_usuario,))
            db.connection.commit()
            return 'Pago recibido. Pedido ' + ', '.join(pedidos)
        except Exception as ex:
            db.connection.rollback()
            return 'No se pudo procesar el pago: ' + str(ex)
        finally:
            cursor.close()
