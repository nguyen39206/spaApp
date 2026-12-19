from flask import render_template

from eapp.models import DichVu
from eapp import app,dao



@app.route('/')
def index():
    return render_template('index.html', DichVu = dao.load_dichvu())

@app.route('/login')
def login_view():
    return render_template('login.html')

@app.route('/register')
def register_view():
    return render_template('register.html')


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True, port=5001)