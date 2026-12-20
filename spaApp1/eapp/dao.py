from eapp.models import DichVu
from eapp import app

def load_dichvu(kw=None,page=1):
    query = DichVu.query

    if kw:
        query = query.filter(DichVu.tenDV.contains(kw))


    page_size = app.config['PAGE_SIZE']
    start = (page-1)*page_size
    query = query.slice(start, start+page_size)

    return query.all()

def dichvu_count():
    return DichVu.query.count()