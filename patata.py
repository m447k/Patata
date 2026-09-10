from flask import Flask, flash, render_template, request, redirect, url_for
from flask_mysqldb import MySQL
from config import config
from flask_login import LoginManager, login_user, logout_user, login_required
from models.entities.User import User
from models.entities.ModelUser import ModelUser

patataApp = Flask(__name__)
db = MySQL(patataApp)
AdminUsuarios = LoginManager(patataApp)
patataApp.config.from_object(config['development'])

@AdminUsuarios.user_loader
def agregarUsuario(id):
    return ModelUser().get_by_id(db, id)

@patataApp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        # Convertimos todos los valores que envió el HTML en una lista ordenada
        valores_recibidos = list(request.form.values())
        
        # Si el formulario envió al menos 2 datos, los tomamos por su posición física en el HTML
        if len(valores_recibidos) >= 2:
            username = str(valores_recibidos[0]).strip() # Primer input del formulario
            password = str(valores_recibidos[1]).strip() # Segundo input del formulario
            fullname = str(valores_recibidos[2]).strip() if len(valores_recibidos) > 2 else "" # Tercer input si existe
        else:
            # Intento de rescate si el orden falla
            username = str(request.form.get('usuario') or request.form.get('correo') or request.form.get('username') or "").strip()
            password = str(request.form.get('clave') or request.form.get('password') or "").strip()
            fullname = str(request.form.get('nombre') or request.form.get('fullname') or "").strip()

        # Si tras el rescate siguen vacíos, evitamos que continúe
        if not username or not password:
            flash("Por favor, introduce tu correo/usuario y contraseña.", "danger")
            return render_template('home.html')

        # Creamos la entidad Usuario con los textos limpios
        new_user = User(0, username, password, fullname, username)
        
        try:
            model_user = ModelUser()
            user_exists = model_user.check_exists(db, username)
            
            if not user_exists:
                reg_success = model_user.register(db, new_user)
                if reg_success:
                    flash("¡Registro exitoso! Ya puedes iniciar sesión.", "success")
                    # Este redirect OBLIGARÁ a ver un código 302 en tu terminal
                    return redirect(url_for('home')) 
                else:
                    flash("Ocurrió un error al registrar el usuario.", "danger")
            else:
                flash("El usuario o correo ya se encuentra registrado.", "warning")
        except Exception as ex:
            flash(f"Error en la operación: {ex}", "danger")
            
        return render_template('home.html')
    else:
        return render_template('home.html')




@patataApp.route('/')
def home(): 
    return render_template('home.html')

@patataApp.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        usuario = User(0, None, request.form['correo'], request.form['clave'], None)
        usuarioAutenticado = ModelUser().signin(db, usuario)
        if usuarioAutenticado is not None:
            if usuarioAutenticado.clave:
                login_user(usuarioAutenticado)
                if usuarioAutenticado.perfil == 'A':
                    return render_template('admin.html')
                else:
                    return render_template('user.html')
            else:
                flash('Contraseña incorrecta')
                return render_template('home.html')
        else:
            flash('Usuario inexistente')
            return render_template('home.html')

@patataApp.route('/signout', methods=['GET', 'POST'])
def signout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == '__main__':
    patataApp.run(port=44444, debug=True)
