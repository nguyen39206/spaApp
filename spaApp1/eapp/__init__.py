from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.secret_key = 'aefuh;qòih8903yr089qj3r32'
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:KHOI%40123456@localhost/spadb?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
app.config['PAGE_SIZE'] = 8

db = SQLAlchemy(app=app)