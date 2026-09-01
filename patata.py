from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL
from config import config

patataApp = Flask(__name__)
db = MySQL(patataApp)
patataApp.config.from_object(config['development'])

@patataApp.route('/')
def home(): 
    return render_template('home.html')


if __name__ == '__main__':
    patataApp.run(port=44444)


