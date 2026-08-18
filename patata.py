from flask import Flask

patataApp = Flask(__name__)

@patataApp.route('/')
def home(): 
    return '<h1>Texto</h1>'

if __name__ == '__main__':
    patataApp.run(port=44444, debug=True)
    