from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import cloudinary

app = Flask(__name__)

app.secret_key = 'aefuh;qòih8903yr089qj3r32'
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://DxfMVNQgGHB9yPJ.root:uK6RdUZdNPdtE4MF@gateway01.ap-northeast-1.prod.aws.tidbcloud.com:4000/spadb?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
app.config['PAGE_SIZE'] = 8

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.login_view = 'login_view'

cloudinary.config(
    cloud_name='oimxqqya',
    api_key='893833782267611',
    api_secret='l49DbNrqVx_j94fPQ2YkNunoRgE')




from eapp import admin,index
