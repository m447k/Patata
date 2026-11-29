from flask import Flask, render_template, url_for, request, redirect, flash
from flask_mysqldb import MySQL
from config import config
from werkzeug.security import generate_password_hash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models.entities.user import User
from models.entities.ModelUser import ModelUser
from models.entities.ModelProducto import ModelProducto
from models.entities.ModelCarrito import ModelCarrito
from models.entities.ModelPedido import ModelPedido
from flask_mail import Mail, Message

patataApp     = Flask(__name__)
adminUsuarios = LoginManager(patataApp)
patataApp.config.from_object(config['development'])
patataApp.config.from_object(config['mail'])
db            = MySQL(patataApp)
mail          = Mail(patataApp)
adminUsuarios.login_view = 'home'  # AGREGADO: antes error 401
patataApp.add_template_global(ModelProducto.imagen, 'imagen_producto')  # AGREGADO: foto o sin-imagen.svg si falta
RUTAS_ADMIN = 'sUsuario iUsuario uUsuario dUsuario sProducto iProducto uProducto dProducto sPedido carrito_admin'.split()


@adminUsuarios.user_loader
def agregarUsuario(id):
    return ModelUser.get_by_id(db, id)

@patataApp.before_request
def solo_admin():  # AGREGADO: solo el perfil A
    if request.endpoint in RUTAS_ADMIN and getattr(current_user, 'perfil', None) != 'A':
        return redirect(url_for('home'))

@patataApp.route('/')
def home():
    return render_template('home.html')

@patataApp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        clave = request.form['clave']
        claveCifrada = generate_password_hash(clave)
        regUsuario = db.connection.cursor()
        try:
            regUsuario.execute('INSERT INTO usuario(nombre, correo, clave) VALUES (%s, %s, %s)',(nombre, correo, claveCifrada))
            db.connection.commit()
        except Exception as e:
            flash('Correo ya registrado')
            return redirect(url_for('home'))  # CORREGIDO: antes url_for('request.url')
        usuario = User(0, None, correo, clave, None)
        usuarioAutenticado = ModelUser.signin(db, usuario)
        login_user(usuarioAutenticado)
        msg = Message(subject='Bienvenido a Patata', recipients=[correo])
        msg.html = render_template('user_mail.html', nombre_cliente=nombre)
        try:  # CORREGIDO: no truena si falla el correo
            mail.send(msg)
        except Exception as e:
            flash('Cuenta creada; no se pudo enviar el correo')
        return redirect(url_for('home_user'))  # CORREGIDO: antes render_template('home_user.html')
    else:
        return render_template('home.html')

@patataApp.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        usuario = User(0, None, request.form['correo'], request.form['clave'], None)
        usuarioAutenticado = ModelUser.signin(db,usuario)
        if usuarioAutenticado is not None:
            if usuarioAutenticado.clave:
                login_user(usuarioAutenticado)
                if usuarioAutenticado.perfil == 'A':
                    return redirect(url_for('home_admin'))
                else:
                    return redirect(url_for('home_user'))
            else:
                flash('Contraseña incorrecta')
                return render_template('home.html')
        else:
            flash('usuario no encontrado')
            return render_template('home.html')
    else:
        return redirect(url_for('home'))  # CORREGIDO: antes url_for('home.html')

@patataApp.route('/signout', methods=['GET', 'POST'])
def signout():
    logout_user()
    return redirect(url_for('home'))

@patataApp.route('/home_admin', methods=['GET', 'POST'])
@login_required
def home_admin():
    if current_user.perfil == 'A':
        return render_template('admin.html')
    else:
        return redirect(url_for('home_user'))  # CORREGIDO: antes home_admin.html

@patataApp.route('/home_user', methods=['GET', 'POST'])
@login_required
def home_user():
    if current_user.perfil == 'U':
        selProducto = db.connection.cursor()
        selProducto.execute("SELECT * FROM producto")
        p = selProducto.fetchall()
        selProducto.close()
        return render_template('user.html', productos=p)
    else:
        return render_template('home.html')

@patataApp.route('/sUsuario', methods=['GET', 'POST'])
@login_required
def sUsuario():
    selUsuario = db.connection.cursor()
    selUsuario.execute("SELECT * FROM usuario")
    usuarios = selUsuario.fetchall()
    selUsuario.close()
    return render_template('users.html', usuarios=usuarios)

@patataApp.route('/iUsuario', methods=['POST'])
@login_required
def iUsuario():
    f = request.form
    regUsuario = db.connection.cursor()
    try:  # CORREGIDO: correo repetido daba error 500
        regUsuario.execute('INSERT INTO usuario(nombre, correo, clave, perfil) VALUES (%s, %s, %s, %s)',(f['nombre'], f['correo'], generate_password_hash(f['clave']), f['perfil']))
        db.connection.commit()
        flash('Usuario registrado con éxito')
    except Exception as e:
        flash('Correo repetido o perfil no válido')
    regUsuario.close()
    return redirect(url_for('sUsuario'))

@patataApp.route('/uUsuario/<int:id>', methods=['POST'])
@login_required
def uUsuario(id):
    f = request.form
    actUsuario = db.connection.cursor()
    try:  # CORREGIDO: igual que iUsuario
        actUsuario.execute("UPDATE usuario SET nombre=%s, correo=%s, perfil=%s WHERE id=%s",(f['updateNombre'], f['updateCorreo'], f['updatePerfil'], id))
        db.connection.commit()
        flash('La base de datos ha sido actualizada')
    except Exception as e:
        flash('Correo repetido o perfil no válido')
    actUsuario.close()
    return redirect(url_for('sUsuario'))

@patataApp.route('/dUsuario/<int:id>', methods=['POST'])
@login_required
def dUsuario(id):
    delUsuario = db.connection.cursor()
    delUsuario.execute("DELETE FROM usuario WHERE id=%s", (id,))
    db.connection.commit()
    delUsuario.close()
    flash('Usuario eliminado')
    return redirect(url_for('sUsuario'))

@patataApp.route('/sProducto', methods=['GET', 'POST'])
@login_required
def sProducto():
    selProducto = db.connection.cursor()
    selProducto.execute("SELECT * FROM producto")
    productos = selProducto.fetchall()
    selProducto.close()
    return render_template('producto.html', productos=productos)

@patataApp.route('/sPedido', methods=['GET', 'POST'])
@login_required
def sPedido():  # CORREGIDO: antes lanzaba una Exception
    pedidos, detalles = ModelPedido.listar(db)
    return render_template('pedido.html', pedidos=pedidos, detalles=detalles)

@patataApp.route('/carrito_admin')
@login_required
def carrito_admin():  # CORREGIDO: antes "SELECT * c."
    return render_template('carrito_admin.html', **ModelCarrito.listar_admin(db))

# ---- AGREGADO: inventario, carrito y pago ----
@patataApp.route('/iProducto', methods=['POST'], defaults={'id': None})
@patataApp.route('/uProducto/<int:id>', methods=['POST'], endpoint='uProducto')
@login_required
def iProducto(id):  # INSERT si no llega id, UPDATE si llega
    flash(ModelProducto.guardar(db, request.form, request.files.get('imagen'), id))
    return redirect(url_for('sProducto'))

@patataApp.route('/dProducto/<int:id>', methods=['POST'])
@login_required
def dProducto(id):
    flash(ModelProducto.eliminar(db, id))
    return redirect(url_for('sProducto'))

@patataApp.route('/sCarrito')
@login_required
def sCarrito():
    carrito, totales = ModelCarrito.listar(db, current_user.id)
    return render_template('carrito.html', carrito=carrito, totales=totales)

@patataApp.route('/iCarrito', methods=['POST'])
@login_required
def iCarrito():  # el admin elige id_usuario
    f = request.form
    flash(ModelCarrito.agregar(db, f['id_usuario'] if current_user.perfil == 'A' else current_user.id, f['id_producto'], f['cantidad'], f['moneda']))
    return redirect(request.referrer or url_for('home_user'))

@patataApp.route('/uCarrito/<int:id>', methods=['POST'])
@login_required
def uCarrito(id):
    flash(ModelCarrito.actualizar(db, id, request.form['updateCantidad'], request.form.get('updateMoneda'), current_user))
    return redirect(request.referrer or url_for('home_user'))

@patataApp.route('/dCarrito/<int:id>', methods=['POST'])
@login_required
def dCarrito(id):
    flash(ModelCarrito.quitar(db, id, current_user))
    return redirect(request.referrer or url_for('home_user'))

@patataApp.route('/iPedido', methods=['POST'])
@login_required
def iPedido():
    flash(ModelPedido.pagar(db, current_user.id, request.form))
    return redirect(url_for('sCarrito'))

if __name__ == '__main__':
    patataApp.run(port=44444 )
