import base64
import hashlib
import hmac

from cryptography.fernet import Fernet

from config import Config


def _fernet():
    # La llave de cifrado se deriva de SECRET_KEY (config.py).
    llave = base64.urlsafe_b64encode(hashlib.sha256(Config.SECRET_KEY.encode()).digest())
    return Fernet(llave)


def cifrar(texto):
    return _fernet().encrypt(texto.encode()).decode()


def descifrar(token):
    return _fernet().decrypt(token.encode()).decode()


def hash_correo(correo):
    """Huella estable del correo (sin distinguir mayúsculas) para buscarlo sin descifrar."""
    return hmac.new(Config.SECRET_KEY.encode(), correo.strip().lower().encode(), hashlib.sha256).hexdigest()
