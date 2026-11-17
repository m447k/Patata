import os
from datetime import datetime  # CORREO: fecha que se muestra en user_mail.html
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from flask import Flask, flash, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL
from config import config
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from models.entities.User import User
from models.entities.ModelUser import ModelUser
from models.entities.ModelProducto import ModelProducto
from models.entities.ModelCarrito import ModelCarrito
from flask_mail import Mail, Message

patataApp = Flask(__name__)
db = MySQL(patataApp)
AdminUsuarios = LoginManager(patataApp)
AdminUsuarios.login_view = 'home'
AdminUsuarios.login_message = "Inicia sesión para usar el carrito."
AdminUsuarios.login_message_category = "warning"
patataApp.config.from_object(config['development'])
# CORREO (CAMBIO): antes esta línea iba DESPUÉS de Mail(patataApp). Flask-Mail lee MAIL_SERVER, MAIL_PORT,
# usuario y contraseña en el momento de crearse, así que con el orden anterior intentaba enviar por
# localhost:25 y nunca llegaba nada. Ahora primero se carga la configuración y luego se crea Mail.
patataApp.config.from_object(config['mail'])  # Carga la configuración de correo desde config.py
Mail    = Mail(patataApp)  # Inicializa la extensión Flask-Mail con la configuración de correo


@AdminUsuarios.user_loader
def agregarUsuario(id):
    return ModelUser().get_by_id(db, id)


def moneda_actual():
    return session.get('moneda', 'MXN')


def es_comprador():
    return current_user.is_authenticated and current_user.perfil == 'U'


@patataApp.context_processor
def datos_globales():
    """Datos disponibles en todas las plantillas: catálogo, moneda y artículos del carrito."""
    moneda = moneda_actual()
    datos = {'moneda': moneda, 'productos_comestibles': [], 'productos_agricolas': [], 'carrito_items': 0}
    try:
        grupos = ModelProducto.listar(db, moneda)
        datos['productos_comestibles'] = grupos.get('comestible', [])
        datos['productos_agricolas'] = grupos.get('agricola', [])
        if es_comprador():
            datos['carrito_items'] = ModelCarrito.contar(db, current_user.id_numerico)
    except Exception as ex:
        print("Error al cargar productos:", ex)    
    return datos


# ----------------------------- CORREO (NUEVO) -----------------------------
# Envía templates/user_mail.html al correo del usuario. Si el envío falla (sin internet, contraseña
# de aplicación incorrecta, etc.) solo avisa con un mensaje; no bloquea el inicio de sesión ni el registro.
def enviar_correo_usuario(nombre, correo, asunto, titulo, mensaje):
    try:
        msg = Message(asunto, recipients=[correo])
        msg.body = f"{titulo}\n\n{mensaje}"  # versión en texto por si el correo no muestra HTML
        msg.html = render_template('user_mail.html', nombre=nombre, titulo=titulo, mensaje=mensaje,
                                   fecha=datetime.now().strftime('%d/%m/%Y %H:%M'),
                                   url=url_for('home', _external=True))
        Mail.send(msg)
        return True
    except Exception as ex:
        print("Error al enviar correo:", ex)
        flash("No se pudo enviar el correo de aviso.", "warning")
        return False


@patataApp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        nombre = str(request.form.get('nombre') or "").strip()
        correo = str(request.form.get('correo') or "").strip()
        clave = str(request.form.get('clave') or "").strip()

        if not nombre or not correo or not clave:
            flash("Por favor, completa nombre, correo y contraseña.", "danger")
            return redirect(url_for('home'))

        # La contraseña se guarda solo como hash; el correo se guarda cifrado.
        clave_hash = generate_password_hash(clave)
        new_user = User(0, correo, clave_hash, nombre, correo)

        # CORREO (CAMBIO): se quitaron de aquí ModelUser(nombre, correo, clave_hash, 'U') (ModelUser no recibe
        # argumentos: siempre lanzaba error y el registro nunca se completaba), el signin/login_user previos
        # (se ejecutaban antes de crear la cuenta) y el Message sin enviar. El registro lo hace el bloque de abajo.
        try:
            model_user = ModelUser()
            if not model_user.check_exists(db, correo):
                if model_user.register(db, new_user):
                    flash("¡Registro exitoso! Ya puedes iniciar sesión.", "success")
                    # CORREO (NUEVO): correo de bienvenida con user_mail.html
                    enviar_correo_usuario(nombre, correo, "¡Bienvenido a Patata!", "¡Bienvenido a Patata!",
                                          "Tu cuenta se creó correctamente. Ya puedes iniciar sesión y explorar nuestro catálogo de semillas.")
                else:
                    flash("Ocurrió un error al registrar el usuario.", "danger")
            else:
                flash("El correo ya se encuentra registrado.", "warning")
        except Exception as ex:
            flash(f"Error en la operación: {ex}", "danger")
        return redirect(url_for('home'))
    return redirect(url_for('home'))


@patataApp.route('/')
def home():
    p = []
    if current_user.is_authenticated:
        selProducto = db.connection.cursor()
        selProducto.execute("SELECT * FROM producto")
        p = selProducto.fetchall()
        selProducto.close()
    return render_template('home.html', productos=p)


@patataApp.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        usuario = User(0, None, request.form['clave'], None, request.form['correo'])
        usuarioAutenticado = ModelUser().signin(db, usuario)
        if usuarioAutenticado is not None:
            if usuarioAutenticado.clave:
                login_user(usuarioAutenticado)
                # CORREO (NUEVO): aviso de inicio de sesión con user_mail.html
                enviar_correo_usuario(usuarioAutenticado.nombre, usuarioAutenticado.correo, "Inicio de sesión en Patata",
                                      "Iniciaste sesión en Patata",
                                      "Se inició sesión en tu cuenta. Si no fuiste tú, cambia tu contraseña lo antes posible.")
            else:
                flash('Contraseña incorrecta', 'warning')
        else:
            flash('Usuario inexistente', 'warning')

        # Los productos se consultan en home(), que es la ruta que dibuja home.html.
    return redirect(url_for('home'))



@patataApp.route('/signout', methods=['GET', 'POST'])
def signout():
    logout_user()
    return redirect(url_for('home'))


@patataApp.route('/moneda/<codigo>')
def cambiar_moneda(codigo):
    codigo = codigo.upper()
    if codigo in ('MXN', 'USD'):
        session['moneda'] = codigo
    return redirect(url_for('home') + '#catalogo')


# ----------------------------- CARRITO -----------------------------

def _solo_compradores():
    if not es_comprador():
        flash("El carrito es solo para cuentas de comprador.", "warning")
        return redirect(url_for('home'))
    return None


def _entero(valor, defecto=0):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return defecto


@patataApp.route('/carrito')
@login_required
def carrito():
    bloqueo = _solo_compradores()
    if bloqueo:
        return bloqueo
    items, totales = ModelCarrito.listar(db, current_user.id_numerico)
    return render_template('carrito.html', items=items, totales=totales)


@patataApp.route('/carrito/agregar', methods=['POST'])
@login_required
def carrito_agregar():
    bloqueo = _solo_compradores()
    if bloqueo:
        return bloqueo
    cantidad = _entero(request.form.get('cantidad'), 1)
    id_producto = str(request.form.get('id_producto') or "").strip()
    if cantidad < 1:
        flash("La cantidad debe ser al menos 1.", "warning")
    else:
        try:
            ok, mensaje = ModelCarrito.agregar(db, current_user.id_numerico, id_producto, cantidad, moneda_actual())
            flash(mensaje, "success" if ok else "warning")
        except Exception as ex:
            flash(f"No se pudo agregar al carrito: {ex}", "danger")
    destino = url_for('home') + '#producto-' + id_producto if id_producto else url_for('home')
    return redirect(destino)


@patataApp.route('/carrito/actualizar', methods=['POST'])
@login_required
def carrito_actualizar():
    bloqueo = _solo_compradores()
    if bloqueo:
        return bloqueo
    id_carrito = _entero(request.form.get('id_carrito'))
    cantidad = _entero(request.form.get('cantidad'))
    if cantidad < 1:
        ModelCarrito.quitar(db, current_user.id_numerico, id_carrito)
        flash("Artículo quitado del carrito.", "success")
    else:
        ok, mensaje = ModelCarrito.actualizar(db, current_user.id_numerico, id_carrito, cantidad)
        flash(mensaje, "success" if ok else "warning")
    return redirect(url_for('carrito'))


@patataApp.route('/carrito/quitar', methods=['POST'])
@login_required
def carrito_quitar():
    bloqueo = _solo_compradores()
    if bloqueo:
        return bloqueo
    ModelCarrito.quitar(db, current_user.id_numerico, _entero(request.form.get('id_carrito')))
    flash("Artículo quitado del carrito.", "success")
    return redirect(url_for('carrito'))



# ----------------------------- PRODUCTOS (ADMIN) -----------------------------
# El botón "Productos" de navbar_admin.html llega aquí. GET muestra los productos y la modal
# "Agregar" (producto.html); POST recibe esa modal y hace el INSERT en la tabla `producto`.

EXTENSIONES_IMAGEN = ('png', 'jpg', 'jpeg', 'gif', 'webp')
TAMANO_MAX_IMAGEN = 5 * 1024 * 1024  # 5 MB


def es_admin():
    return current_user.is_authenticated and current_user.perfil == 'A'


def _precio_entero(valor):
    """precio_mxn y precio_usd son decimal(10,0) en phpMyAdmin: se guardan como números enteros."""
    try:
        numero = Decimal(str(valor).strip())
    except (InvalidOperation, ValueError):
        return None
    if not numero.is_finite() or numero < 0:
        return None
    numero = int(numero.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    return numero if numero <= 9999999999 else None


def asegurar_categoria():
    """La modal pide `categoria`; si la tabla producto todavía no tiene esa columna, se agrega."""
    cursor = db.connection.cursor()
    try:
        cursor.execute("SHOW COLUMNS FROM producto LIKE 'categoria'")
        if cursor.fetchone() is None:
            cursor.execute(
                "ALTER TABLE producto ADD COLUMN categoria varchar(50) NOT NULL DEFAULT 'Consumo humano'")
            db.connection.commit()
    finally:
        cursor.close()


@patataApp.route('/sProducto', methods=['GET', 'POST'])
@login_required
def sProducto():
    if not es_admin():
        flash("Solo los administradores pueden gestionar productos.", "warning")
        return redirect(url_for('home'))

    if request.method == 'POST':
        id_producto = _entero(request.form.get('id_producto'), 0)
        nombre = str(request.form.get('nombre') or "").strip()
        descripcion = str(request.form.get('descripcion') or "").strip()
        presentacion = str(request.form.get('presentacion') or "").strip()
        categoria = str(request.form.get('categoria') or "").strip()
        precio_mxn = _precio_entero(request.form.get('precio_mxn'))
        precio_usd = _precio_entero(request.form.get('precio_usd'))
        stock = _entero(request.form.get('stock'), -1)
        imagen = request.files.get('imagen')

        # ---- validaciones (los mismos límites de las columnas de la tabla) ----
        if id_producto < 1 or id_producto > 2147483647:
            flash("El ID del producto debe ser un número entero mayor que 0.", "danger")
            return redirect(url_for('sProducto'))
        if not nombre or not descripcion or not presentacion or not categoria:
            flash("Completa nombre, descripción, presentación y categoría.", "danger")
            return redirect(url_for('sProducto'))
        if len(nombre) > 100 or len(descripcion) > 100 or len(presentacion) > 100 or len(categoria) > 50:
            flash("Nombre, descripción y presentación admiten máximo 100 caracteres; categoría, 50.", "danger")
            return redirect(url_for('sProducto'))
        if precio_mxn is None or precio_usd is None:
            flash("Los precios deben ser números válidos (0 o mayores).", "danger")
            return redirect(url_for('sProducto'))
        if stock < 0 or stock > 2147483647:
            flash("El stock debe ser un número entero (0 o mayor).", "danger")
            return redirect(url_for('sProducto'))
        if imagen is None or not imagen.filename:
            flash("Selecciona la imagen del producto.", "danger")
            return redirect(url_for('sProducto'))

        extension = imagen.filename.rsplit('.', 1)[-1].lower() if '.' in imagen.filename else ''
        if extension not in EXTENSIONES_IMAGEN:
            flash("La imagen debe ser " + ", ".join(EXTENSIONES_IMAGEN).upper() + ".", "danger")
            return redirect(url_for('sProducto'))
        imagen.stream.seek(0, os.SEEK_END)
        tamano = imagen.stream.tell()
        imagen.stream.seek(0)
        if tamano == 0 or tamano > TAMANO_MAX_IMAGEN:
            flash("La imagen debe pesar entre 1 byte y 5 MB.", "danger")
            return redirect(url_for('sProducto'))

        # ---- nombre del archivo: sin espacios ni caracteres raros, y sin pisar otro archivo ----
        base = secure_filename(imagen.filename).rsplit('.', 1)[0][:80] or ("producto" + str(id_producto))
        archivo = base + "." + extension
        carpeta = os.path.join(patataApp.static_folder, 'img')
        os.makedirs(carpeta, exist_ok=True)
        if os.path.exists(os.path.join(carpeta, archivo)):
            archivo = str(id_producto) + "_" + archivo
        ruta = os.path.join(carpeta, archivo)

        insProducto = None
        imagenGuardada = False
        try:
            asegurar_categoria()
            insProducto = db.connection.cursor()
            insProducto.execute("SELECT id_producto FROM producto WHERE id_producto = %s", (id_producto,))
            if insProducto.fetchone() is not None:
                flash(f"Ya existe un producto con el ID {id_producto}.", "warning")
                return redirect(url_for('sProducto'))
            insProducto.execute(
                "INSERT INTO producto (id_producto, nombre, descripcion, presentacion, imagen, "
                "precio_mxn, precio_usd, stock, categoria) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (id_producto, nombre, descripcion, presentacion, archivo,
                 precio_mxn, precio_usd, stock, categoria))
            imagen.save(ruta)
            imagenGuardada = True
            db.connection.commit()
            flash(f"Producto \"{nombre}\" agregado correctamente.", "success")
        except Exception as ex:
            db.connection.rollback()
            if imagenGuardada and os.path.exists(ruta):
                os.remove(ruta)
            flash(f"No se pudo agregar el producto: {ex}", "danger")
        finally:
            if insProducto is not None:
                insProducto.close()
        return redirect(url_for('sProducto'))

    selProducto = db.connection.cursor()
    selProducto.execute(
        "SELECT id_producto, nombre, descripcion, presentacion, imagen, precio_mxn, precio_usd, stock "
        "FROM producto ORDER BY id_producto")
    p = selProducto.fetchall()
    selProducto.close()
    return render_template('producto.html', productos=p)


if __name__ == '__main__':
    patataApp.run(port=44444, debug=True)
