from werkzeug.security import check_password_hash
from .user import User


class ModelUser():

    @classmethod
    def signin(cls, db, user):
        # Busca el correo en la tabla `usuario`. Devuelve None si no existe; si existe devuelve un User cuya
        # propiedad `clave` es True/False según coincida la contraseña con el hash guardado.
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT id, nombre, correo, clave, perfil FROM usuario WHERE correo = %s", (user.correo,))
            row = cursor.fetchone()
            cursor.close()
            if row != None:
                # perfil en mayúscula: en la BD pudo quedar alguna cuenta con 'u' minúscula
                return User(row[0], row[1], row[2], check_password_hash(row[3], user.clave), str(row[4]).upper())
            else:
                return None
        except Exception as ex:
            raise Exception(ex)

    @classmethod
    def get_by_id(cls, db, id):
        # Flask-Login la llama en cada página para saber quién tiene la sesión iniciada.
        try:
            cursor = db.connection.cursor()
            cursor.execute("SELECT id, nombre, correo, perfil FROM usuario WHERE id = %s", (id,))
            row = cursor.fetchone()
            cursor.close()
            if row != None:
                return User(row[0], row[1], row[2], None, str(row[3]).upper())
            else:
                return None
        except Exception as ex:
            raise Exception(ex)
