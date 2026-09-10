from flask_login import UserMixin

class User(UserMixin):
    def __init__(self, id, usuario, clave, nombre="", correo="", perfil="U") -> None:
        self.id = id
        self.usuario = usuario
        self.clave = clave
        self.nombre = nombre
        self.correo = correo
        self.perfil = perfil