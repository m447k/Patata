# Dentro de models/entities/ModelUser.py

class ModelUser: # <--- Asegúrate de que esta línea esté escrita exactamente así
    
    @classmethod
    def signin(self, db, user):
        # Aquí tienes tu código existente para el inicio de sesión...
        pass

    @classmethod
    def get_by_id(self, db, id):
        # Aquí tienes tu código existente para cargar usuario por ID...
        pass

    def check_exists(self, db, usuario_o_correo):
        try:
            # Usamos db.connection para conectar con tu localhost de XAMPP/WAMP
            cursor = db.connection.cursor()
            sql = "SELECT id FROM usuario WHERE usuario = %s OR correo = %s"
            cursor.execute(sql, (usuario_o_correo, usuario_o_correo))
            row = cursor.fetchone()
            cursor.close()
            return row is not None
        except Exception as ex:
            raise Exception(ex)

    def register(self, db, user):
        try:
            cursor = db.connection.cursor()
            # Insertamos directamente en tu tabla 'usuario'
            sql = "INSERT INTO usuario (usuario, clave, nombre, correo, perfil) VALUES (%s, %s, %s, %s, 'U')"
            cursor.execute(sql, (user.usuario, user.clave, user.nombre, user.correo))
            
            # EL PASO MÁS IMPORTANTE: Esto obliga a phpMyAdmin a guardar físicamente los datos
            db.connection.commit() 
            cursor.close()
            return True
        except Exception as ex:
            # Si algo falla, cancela la operación de forma segura
            db.connection.rollback()
            raise Exception(ex)

