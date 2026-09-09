from flask import Flask, app, flash, render_template, request, redirect, url_for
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


@patataApp.route('/')
def home(): 
    return render_template('home.html')


if __name__ == '__main__':
    patataApp.run(port=44444, debug=True)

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
    patataApp.run()




