from flask import Flask, render_template, request, redirect, url_for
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


