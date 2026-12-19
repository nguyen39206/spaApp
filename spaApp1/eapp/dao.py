from eapp.models import DichVu

def load_dichvu():
    query = DichVu.query
    return query.all()