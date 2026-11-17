class Config:
    SECRET_KEY   = 'KSDFHOOINFOIHOIHEOUHBEOFNKLOSUPEITTPOFPKSNC'
    DEBUG        = True 


class DevelopmentConfig(Config):
    MYSQL_HOST      = 'localhost'
    MYSQL_USER      = 'root'
    MYSQL_PASSWORD  = 'mysql'
    MYSQL_DB        = 'patata'

class MailConfig(Config):
    MAIL_SERVER     = 'smtp.gmail.com'
    MAIL_PORT       = 587
    MAIL_USE_TLS    = True
    MAIL_USERNAME   = 'miguel.avila5094@alumnos.udg.mx'
    MAIL_PASSWORD   = 'kqft wslw suyg bvjs'
    MAIL_DEFAULT_SENDER = 'miguel.avila5094@alumnos.udg.mx'
    MAIL_ASCII_ATTACHMENTS = True

config = {
    'development': DevelopmentConfig,
    'mail': MailConfig 
}





