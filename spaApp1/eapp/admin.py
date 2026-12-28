from flask import redirect
from eapp.models import (DichVu, UserRoleEnum, Category, LichHen, KhachHang,
                         NhanVien, HoaDon, QuyDinh)
from wtforms.validators import NumberRange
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
    column_list = ['id','tenDV','giaDV','thoiLuongDV','moTa','trangThai']
    column_labels = {
        'id': 'Mã dịch vụ',
        'category': 'Danh mục',
        'tenDV': 'Tên dịch vụ',
        'giaDV': 'Giá dịch vụ',
        'thoiLuongDV': 'Thời lượng (phút)',
        'moTa': 'Mô tả',
        'trangThai': 'Trạng thái'
    }
    form_columns = ['category', 'tenDV', 'giaDV', 'thoiLuongDV', 'moTa', 'trangThai']
    column_searchable_list = ['tenDV']
    can_export = True
    column_filters = ['id','tenDV']
    edit_modal = True
    column_editable_list = [ 'tenDV', 'thoiLuongDV', 'moTa', 'trangThai']
    form_args = {
        'giaDV': {'validators': [NumberRange(min=1, message='Giá phải lớn hơn 0.')]},
        'thoiLuongDV': {'validators': [NumberRange(15, 120, 'Thời lượng phải từ 15 đến 120 phút.')]},
    }


class CategoryView(AdminModelView):
    column_list = ['id','name']
    column_editable_list = ['name']
    column_labels = {
        'id': 'Mã danh mục',
        'name': 'Tên danh mục'
    }


class ReadOnlyView(AdminModelView):
    can_create = can_edit = can_delete = False
    can_view_details = True


class LichHenView(ReadOnlyView):
    column_list = ['id', 'khachHang.name', 'thoiGianBatDau', 'thoiGianKetThuc',
                   'kyThuatVien_id', 'trangThai']
    column_details_list = column_list + ['ngayTao', 'hinhThucDat', 'leTan_id']
    column_searchable_list = ['khachHang.name', 'khachHang.soDienThoai']
    column_filters = ['thoiGianBatDau', 'trangThai', 'kyThuatVien_id']
    column_default_sort = ('thoiGianBatDau', True)
    column_labels = {
        'id': 'Mã lịch hẹn',
        'khachHang.name': 'Khách hàng',
        'khachHang.soDienThoai': 'Số điện thoại',
        'thoiGianBatDau': 'Thời gian bắt đầu',
        'thoiGianKetThuc': 'Thời gian kết thúc',
        'kyThuatVien_id': 'Mã kỹ thuật viên',
        'trangThai': 'Trạng thái',
        'ngayTao': 'Ngày tạo',
        'hinhThucDat': 'Hình thức đặt',
        'leTan_id': 'Mã lễ tân'
    }


class KhachHangView(ReadOnlyView):
    column_list = column_details_list = ['id', 'name', 'soDienThoai', 'ngayDangKy']
    column_searchable_list = ['name', 'soDienThoai']
    form_excluded_columns = ['password']
    column_labels = {
        'id': 'Mã khách hàng',
        'name': 'Họ tên khách hàng',
        'soDienThoai': 'Số điện thoại',
        'ngayDangKy': 'Ngày đăng ký'
    }

class NhanVienView(KhachHangView):
    column_list = column_details_list = ['id', 'name', 'soDienThoai', 'user_role',
                                         'ngayVaoLam', 'trangThai']
    column_labels = {
        'id': 'Mã nhân viên',
        'name': 'Họ tên nhân viên',
        'soDienThoai': 'Số điện thoại',
        'user_role': 'Chức vụ',
        'ngayVaoLam': 'Ngày vào làm',
        'trangThai': 'Trạng thái làm việc'
    }
    column_filters = ['user_role', 'trangThai']


class HoaDonView(ReadOnlyView):
    column_list = ['id', 'lichHen_id', 'ngayLap', 'tongTien', 'trangThai']
    column_labels = {
        'id': 'Mã hóa đơn',
        'lichHen_id': 'Mã lịch hẹn',
        'ngayLap': 'Ngày lập',
        'tongTien': 'Tổng thanh toán',
        'trangThai': 'Trạng thái',
        'thuNgan_id': 'Mã thu ngân',
        'tongTienDV': 'Tổng tiền dịch vụ',
        'chiTiet': 'Mã giảm theo dịch vụ',
        'tienGiam': 'Tiền giảm giá',
        'tienVAT': 'Tiền VAT'
    }
    column_details_list = column_list + ['thuNgan_id', 'tongTienDV', 'chiTiet',
                                         'tienGiam', 'tienVAT']

    def hien_ma_giam(view, context, model, name):
        return '; '.join(f'{ct.tenDV}: {ct.maGiamGia.ma} ({ct.tyLeGiam}%)'
                         for ct in model.chiTiet if ct.maGiamGia) or '—'

    column_formatters_detail = {'chiTiet': hien_ma_giam}
    column_filters = ['ngayLap', 'trangThai', 'lichHen_id']
    column_default_sort = ('ngayLap', True)


class QuyDinhView(AdminModelView):
    can_edit = can_delete = False
    form_columns = ['vat', 'gioiHan', 'giamToiDa', 'choGiam']
    column_list = ['id', 'ngayCapNhat'] + form_columns
    column_labels = {
        'id': 'Mã quy định',
        'ngayCapNhat': 'Ngày cập nhật',
        'vat': 'Thuế VAT (%)',
        'gioiHan': 'Số khách tối đa/ngày',
        'giamToiDa': 'Giảm giá tối đa (%)',
        'choGiam': 'Cho phép giảm giá'
    }
    column_default_sort = ('id', True)
    form_args = {
        'vat': {'validators': [NumberRange(0, 100)]},
        'giamToiDa': {'validators': [NumberRange(0, 100)]},
        'gioiHan': {'validators': [NumberRange(min=1)]},
    }


admin.add_view(LichHenView(LichHen, db.session, name='Lịch hẹn'))
admin.add_view(KhachHangView(KhachHang, db.session, name='Khách hàng'))
admin.add_view(DichVuView(DichVu, db.session, name='Dịch vụ'))
admin.add_view(CategoryView(Category, db.session, name='Danh mục'))
admin.add_view(NhanVienView(NhanVien, db.session, name='Nhân viên'))
admin.add_view(HoaDonView(HoaDon, db.session, name='Hóa đơn'))
admin.add_view(QuyDinhView(QuyDinh, db.session, name='Quy định'))
admin.add_view(LogoutView(name='Đăng xuất'))
