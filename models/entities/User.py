from flask_login import UserMixin


class User(UserMixin):
    def __init__(self, id, usuario, clave, nombre="", correo="", perfil="U", id_numerico=None) -> None:
        self.id = id                    # id de la cuenta (como texto): lo usa Flask-Login
        self.usuario = usuario
        self.clave = clave
        self.nombre = nombre
        self.correo = correo
        self.perfil = perfil            # 'A' administrador, 'U' usuario
        self.id_numerico = id_numerico  # id_cuenta
