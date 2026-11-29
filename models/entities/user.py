from flask_login import UserMixin


class User(UserMixin):
    # Mismo orden con el que patata.py lo crea: User(0, None, correo, clave, None)
    def __init__(self, id, nombre, correo, clave, perfil) -> None:
        self.id = id          # id de la tabla `usuario`
        self.nombre = nombre
        self.correo = correo
        self.clave = clave    # en signin(): True/False según la contraseña escrita coincida con el hash guardado
        self.perfil = perfil  # 'A' administrador, 'U' usuario
