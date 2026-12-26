import json
from pathlib import Path
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import cloudinary

app = Flask(__name__)

app.secret_key = 'aefuh;qòih8903yr089qj3r32'
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:KHOI%40123456@localhost/spadb?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
app.config['PAGE_SIZE'] = 8

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.login_view = 'login_view'

# Other installations can set CLOUDINARY_URL before starting Flask.
cloudinary_file = Path(__file__).with_name("cloudinary.local.json")
if cloudinary_file.is_file():
    cloudinary.config(**json.loads(cloudinary_file.read_text(encoding="utf-8")))
