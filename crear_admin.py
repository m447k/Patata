"""Crea un administrador:  python crear_admin.py "Nombre" correo@ejemplo.com clave"""
import sys

from werkzeug.security import generate_password_hash

from patata import patataApp, db
from models.entities.User import User
from models.entities.ModelUser import ModelUser

if len(sys.argv) != 4:
    sys.exit('Uso: python crear_admin.py "Nombre" correo@ejemplo.com clave')

nombre, correo, clave = sys.argv[1:4]
with patataApp.app_context():
    modelo = ModelUser()
    if modelo.check_exists(db, correo):
        sys.exit("Ese correo ya está registrado.")
    modelo.register_admin(db, User(0, correo, generate_password_hash(clave), nombre, correo, 'A'))
    print(f"Administrador creado: {nombre}")
