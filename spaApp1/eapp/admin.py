from eapp.models import DichVu
from flask_admin.contrib.sqla import ModelView
from flask_admin import Admin
from eapp import app,db

admin = Admin(app=app, name="SPA Web's Admin")

class DichVuView(ModelView):
    column_list = ['maDV','tenDV','thoiLuongDV','moTa','trangThai']
    column_searchable_list = ['tenDV']
    can_export = True
    column_filters = ['maDV','tenDV']
    edit_modal = True
    column_editable_list = [ 'tenDV', 'thoiLuongDV', 'moTa', 'trangThai']

admin.add_view(DichVuView(DichVu,db.session))