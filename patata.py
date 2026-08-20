from flask import Flask, render_template, request, redirect, url_for

patataApp = Flask(__name__)

@patataApp.route('/')
def home(): 
    return render_template('home.html')


if __name__ == '__main__':
    patataApp.run(port=44444, debug=True)
    