"""Pasa las cuentas de la tabla antigua `usuario` (id, nombre, correo, clave, perfil) a `cuenta` y
`credencial`, conservando los hashes. Antes importa static/sql/patata.sql."""
from patata import patataApp, db
from models.entities.User import User
from models.entities.ModelUser import ModelUser

with patataApp.app_context():
    cursor = db.connection.cursor()
    cursor.execute("SELECT nombre, correo, clave, perfil FROM usuario")
    cuentas = cursor.fetchall()
    cursor.close()
    modelo, pasadas = ModelUser(), 0
    for nombre, correo, clave_hash, perfil in cuentas:
        if modelo.check_exists(db, correo):
            continue
        usuario = User(0, correo, clave_hash, nombre, correo, perfil)
        (modelo.register_admin if perfil == 'A' else modelo.register)(db, usuario)
        pasadas += 1
    print(f"Cuentas migradas: {pasadas} de {len(cuentas)}")
