from werkzeug.security import check_password_hash

from models.crypto import cifrar, descifrar, hash_correo
from models.entities.User import User


class ModelUser:

    @classmethod
    def signin(cls, db, user):
        """Devuelve None si el correo no existe; si la clave no coincide, user.clave queda en None."""
        cursor = db.connection.cursor()
        try:
            cursor.execute(
                "SELECT c.id_cuenta, c.nombre, c.rol, k.clave_hash FROM credencial k "
                "JOIN cuenta c ON c.id_cuenta = k.id_cuenta "
                "WHERE k.correo_hash = %s AND c.activo = 1", (hash_correo(user.correo),))
            fila = cursor.fetchone()
            if fila is None:
                return None
            id_cuenta, nombre, rol, clave_hash = fila
            autenticado = User(str(id_cuenta), user.correo, clave_hash, nombre, user.correo, rol, id_cuenta)
            if not check_password_hash(clave_hash, user.clave):
                autenticado.clave = None
            return autenticado
        finally:
            cursor.close()

    @classmethod
    def get_by_id(cls, db, id):
        try:
            id_cuenta = int(id)
        except (TypeError, ValueError):
            return None
        cursor = db.connection.cursor()
        try:
            cursor.execute(
                "SELECT c.nombre, c.rol, k.correo_cifrado FROM cuenta c "
                "JOIN credencial k ON k.id_cuenta = c.id_cuenta "
                "WHERE c.id_cuenta = %s AND c.activo = 1", (id_cuenta,))
            fila = cursor.fetchone()
            if fila is None:
                return None
            nombre, rol, correo_cifrado = fila
            correo = descifrar(correo_cifrado)
            return User(str(id_cuenta), correo, None, nombre, correo, rol, id_cuenta)
        finally:
            cursor.close()

    def check_exists(self, db, correo):
        cursor = db.connection.cursor()
        try:
            cursor.execute("SELECT id_credencial FROM credencial WHERE correo_hash = %s", (hash_correo(correo),))
            return cursor.fetchone() is not None
        finally:
            cursor.close()

    def _crear_cuenta(self, db, rol, nombre, correo, clave_hash):
        cursor = db.connection.cursor()
        try:
            cursor.execute("INSERT INTO cuenta (rol, nombre) VALUES (%s, %s)", (rol, nombre))
            id_cuenta = cursor.lastrowid
            cursor.execute(
                "INSERT INTO credencial (id_cuenta, correo_cifrado, correo_hash, clave_hash) VALUES (%s, %s, %s, %s)",
                (id_cuenta, cifrar(correo.strip()), hash_correo(correo), clave_hash))
            db.connection.commit()
            return True
        except Exception as ex:
            db.connection.rollback()
            raise Exception(ex)
        finally:
            cursor.close()

    def register(self, db, user):
        """Registra un usuario final. user.clave ya debe venir con hash."""
        return self._crear_cuenta(db, 'U', user.nombre, user.correo, user.clave)

    def register_admin(self, db, user):
        """Registra un administrador. user.clave ya debe venir con hash."""
        return self._crear_cuenta(db, 'A', user.nombre, user.correo, user.clave)
