from flask import redirect
from eapp.models import DichVu,UserRoleEnum,Category
from flask_admin.contrib.sqla import ModelView
from flask_admin import Admin,BaseView,expose,AdminIndexView
from eapp import app,db,dao
from flask_login import logout_user,current_user


class MyAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self):
        if not current_user.is_authenticated or current_user.user_role != UserRoleEnum.ADMIN:
            return self.render('admin/index.html', stats=None)
        return self.render('admin/index.html', stats=dao.count_dichvu_by_cate())

admin = Admin(app=app, name="SPA Web's Admin",index_view=MyAdminIndexView())




class AdminModelView(ModelView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated and current_user.user_role == UserRoleEnum.ADMIN

class AuthenticatedView(BaseView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated

class LogoutView(AuthenticatedView):
    @expose('/')
    def index(self):
        logout_user()
        return redirect('/admin')

class DichVuView(AdminModelView):
    column_list = ['id','tenDV','thoiLuongDV','moTa','trangThai']
    column_searchable_list = ['tenDV']
    can_export = True
    column_filters = ['id','tenDV']
    edit_modal = True
    column_editable_list = [ 'tenDV', 'thoiLuongDV', 'moTa', 'trangThai']

class CategoryView(AdminModelView):
    column_list = ['id','name']
    column_editable_list = ['name']

admin.add_view(DichVuView(DichVu,db.session))
admin.add_view(CategoryView(Category,db.session))
admin.add_view(LogoutView(name='Đăng xuất'))
