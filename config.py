class Config:
    SECRET_KEY   = 'KSDFHOOINFOIHOIHEOUHBEOFNKLOSUPEITTPOFPKSNC'
    DEBUG        = True 

class DevelopmentConfig(Config):
    MYSQL_HOST      = 'localhost'
    MYSQL_USER      = 'root'
    MYSQL_PASSWORD  = 'mysql'
    MYSQL_DB        = 'patata'

config = {
    'development': DevelopmentConfig 
}

MYSQL_PORT = 3307  # Cambia por 3307 si tu XAMPP/WAMP usa ese puerto

