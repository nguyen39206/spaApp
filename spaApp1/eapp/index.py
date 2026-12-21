import math

from flask import render_template,request

from eapp.models import DichVu
from eapp import app,dao



@app.route('/')
def index():
    dichvus = dao.load_dichvu(kw = request.args.get('kw'),page = int(request.args.get('page',1)))
    page_size = app.config['PAGE_SIZE']

    return render_template('index.html',DichVu = dichvus,pages= math.ceil(dao.dichvu_count()/page_size))


@app.route('/login')
def login_view():
    return render_template('login.html')

@app.route('/register')
def register_view():
    return render_template('register.html')





if __name__ == '__main__':
    with app.app_context():
        from eapp import admin

        app.run(debug=True, port=5001)