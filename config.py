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

