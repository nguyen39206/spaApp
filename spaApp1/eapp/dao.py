from eapp.models import DichVu, NguoiDung
from eapp import app, db
import hashlib
import cloudinary.uploader

def load_dichvu(kw=None,page=1):
    query = DichVu.query

    if kw:
        query = query.filter(DichVu.tenDV.contains(kw))


    page_size = app.config['PAGE_SIZE']
    start = (page-1)*page_size
    query = query.slice(start, start+page_size)

    return query.all()


def add_user(name, username, password, avatar):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())

    u = NguoiDung(name=name.strip(), username=username.strip(), password=password)

    if avatar:
        res = cloudinary.uploader.upload(avatar)
        u.avatar = res['secure_url']

    db.session.add(u)
    db.session.commit()


def dichvu_count():
    return DichVu.query.count()