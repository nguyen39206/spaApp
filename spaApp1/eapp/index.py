import math
from datetime import date
from decimal import Decimal, InvalidOperation
from eapp.models import (ThongTinLichHen, TrangThaiLichHen, LichHen, KhachHang, KyThuatVien,
                         QuyDinh, MaGiamGia)
from datetime import datetime, timedelta

from flask import render_template, request, redirect, abort, flash
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from flask_login import login_user, logout_user, current_user, login_required
from eapp.models import DichVu, UserRoleEnum
from eapp import app,dao,login,db



@app.route('/')
def index():
    kw = request.args.get('kw')
    category_id = request.args.get('category_id', type=int)
    page = max(request.args.get('page', 1, type=int), 1)
    pages = math.ceil(dao.dichvu_count(kw, category_id) / app.config['PAGE_SIZE'])
    return render_template('index.html', Categories=dao.load_category(),
                           DichVu=dao.load_dichvu(kw=kw, page=page, id=category_id),
                           pages=pages, kw=kw, category_id=category_id)


# --- Các hàm dùng chung cho nghiệp vụ lịch hẹn ---

def xu_ly_loi_lich(ham, trang_chu):
    try:
        return ham()
    except (ValueError, OverflowError, InvalidOperation) as err:
        db.session.rollback()
        flash(str(err) if isinstance(err, ValueError) and str(err)[:1].isupper()
              else 'Kiểm tra lại số liệu hoặc ngày giờ.')
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception('Lỗi xử lý nghiệp vụ')
        flash('Không lưu được dữ liệu. Vui lòng kiểm tra và thử lại.')
    return redirect(request.full_path if request.method == 'POST' else trang_chu)


def hien_lich(template, trang, qd, **data):
    return render_template(template, role=current_user.user_role,
                           R=UserRoleEnum, TT=TrangThaiLichHen, qd=qd,
                           trang=trang, **data)


def luu_lich(msg, link):
    db.session.commit()
    flash(msg)
    return redirect(link)


def loc_lich(query):
    if request.method == 'POST':
        abort(405)

    kw = request.args.get('kw', '').strip()
    if kw:
        query = query.join(LichHen.khachHang).outerjoin(LichHen.thongTin).filter(
            db.func.coalesce(ThongTinLichHen.hoTen, KhachHang.name).contains(kw) |
            db.func.coalesce(ThongTinLichHen.soDienThoai, KhachHang.soDienThoai).contains(kw))

    if request.args.get('ngay'):
        ngay = datetime.strptime(request.args['ngay'], '%Y-%m-%d')
        query = query.filter(LichHen.thoiGianBatDau >= ngay,
                             LichHen.thoiGianBatDau < ngay + timedelta(days=1))

    if request.args.get('nv'):
        query = query.filter(LichHen.kyThuatVien_id == int(request.args['nv']))

    tt = request.args.get('tt')
    if tt in TrangThaiLichHen.__members__:
        query = query.filter(LichHen.trangThai == TrangThaiLichHen[tt])

    return query.order_by(LichHen.thoiGianBatDau.desc()).all()


def lay_lich(query, trang):
    ma = request.args.get('id', type=int)
    if ma:
        q = query.filter(LichHen.id == ma)
        return (q.with_for_update() if request.method == 'POST' else q).first_or_404()
    if trang != 'dat':
        abort(404)
    return None


def xu_ly_dat_lich(lh, qd, trang_chu, template):
    # Dùng chung cho lễ tân và khách hàng vì cùng gọi dao.dat_lich().
    role = current_user.user_role
    f = request.form
    if role not in (UserRoleEnum.LETAN, UserRoleEnum.KHACHHANG):
        abort(403)
    if lh and role != UserRoleEnum.LETAN:
        abort(403)
    if lh and lh.trangThai == TrangThaiLichHen.CHO_XAC_NHAN:
        return redirect(trang_chu + '?trang=xacnhan&id=' + str(lh.id))
    if lh and lh.trangThai != TrangThaiLichHen.DA_XAC_NHAN:
        abort(403)

    dsNV = None
    if request.method == 'POST':
        xem = role == UserRoleEnum.LETAN and f.get('nut') == 'tim'
        try:
            if xem:
                dsNV = dao.dat_lich(f, current_user, lh, qd, xem=True)
            else:
                lich = dao.dat_lich(f, current_user, lh, qd)
                db.session.flush()
                if lh:
                    return luu_lich('Đã lưu chỉnh sửa.',
                                    trang_chu + '?trang=chitiet&id=' + str(lh.id))
                msg = 'Chờ xác nhận' if role == UserRoleEnum.KHACHHANG else 'Đã xác nhận'
                return luu_lich(f'Đặt lịch thành công. Lịch #{lich.id} · {msg}.', trang_chu)
        except (ValueError, OverflowError) as err:
            db.session.rollback()
            flash(str(err) if str(err)[:1].isupper() else 'Ngày giờ không hợp lệ.')
    elif lh:
        dsNV = dao.ds_nhan_vien(lh.thoiGianBatDau, lh.thoiGianKetThuc, qd.gioiHan, lh.id)

    return hien_lich(template, 'dat', qd, lh=lh,
                     dv=dao.load_dichvu_datlich(), dsNV=dsNV)


# --- Lễ tân ---

@app.route('/letan', methods=['GET', 'POST'])
@login_required
def letan():
    if current_user.user_role != UserRoleEnum.LETAN:
        abort(403)
    # Đường dẫn GET cũ vẫn đưa đến form đang sử dụng.
    if request.args.get('datlich') == '1':
        if request.method != 'GET':
            abort(405)
        return redirect('/letan?trang=dat')
    return xu_ly_loi_lich(xu_ly_letan, '/letan')


def xu_ly_letan():
    template = 'letan/index.html'
    trang = request.args.get('trang', 'ds')
    qd = dao.quy_dinh()
    query = LichHen.query

    if trang == 'ds':
        return hien_lich(template, trang, qd,
                         ds=loc_lich(query), nv=KyThuatVien.query.all())

    lh = lay_lich(query, trang)
    if trang == 'dat':
        return xu_ly_dat_lich(lh, qd, '/letan', template)

    if trang == 'xacnhan':
        if lh.trangThai != TrangThaiLichHen.CHO_XAC_NHAN:
            return redirect('/letan?trang=chitiet&id=' + str(lh.id))
        if request.method == 'POST':
            if request.form.get('nut') == 'tuchoi':
                lh.trangThai = TrangThaiLichHen.TU_CHOI
                lh.leTan_id = current_user.id
                return luu_lich('Đã từ chối lịch #' + str(lh.id), '/letan')
            dao.xac_nhan_lich(lh, request.form.get('nv', type=int), current_user.id, qd)
            return luu_lich('Đã xác nhận lịch #' + str(lh.id), '/letan')
        dsNV = dao.ds_nhan_vien(lh.thoiGianBatDau, lh.thoiGianKetThuc, qd.gioiHan, lh.id)
        return hien_lich(template, trang, qd, lh=lh, dsNV=dsNV)

    if trang == 'chitiet':
        if request.method == 'POST':
            if lh.trangThai not in (TrangThaiLichHen.CHO_XAC_NHAN,
                                    TrangThaiLichHen.DA_XAC_NHAN):
                abort(403)
            dao.kiem_tra('dongY' in request.form, 'Vui lòng xác nhận thao tác.')
            if lh.trangThai == TrangThaiLichHen.CHO_XAC_NHAN:
                lh.trangThai = TrangThaiLichHen.TU_CHOI
            else:
                lh.trangThai = TrangThaiLichHen.DA_HUY
            lh.leTan_id = current_user.id
            return luu_lich('Đã cập nhật trạng thái lịch.', '/letan')
        return hien_lich(template, trang, qd, lh=lh)

    abort(403)


# --- Khách hàng ---

@app.route('/khachhang', methods=['GET', 'POST'])
@login_required
def khachhang():
    if current_user.user_role != UserRoleEnum.KHACHHANG:
        abort(403)
    return xu_ly_loi_lich(xu_ly_khachhang, '/khachhang')


def xu_ly_khachhang():
    template = 'khachhang/index.html'
    trang = request.args.get('trang', 'ds')
    qd = dao.quy_dinh()
    query = LichHen.query.filter_by(khachHang_id=current_user.id)

    if trang == 'ds':
        return hien_lich(template, trang, qd, ds=loc_lich(query), nv=[])

    lh = lay_lich(query, trang)
    if trang == 'dat':
        return xu_ly_dat_lich(lh, qd, '/khachhang', template)

    if trang == 'chitiet':
        if request.method == 'POST':
            if lh.khachHang_id != current_user.id or lh.trangThai != TrangThaiLichHen.CHO_XAC_NHAN:
                abort(403)
            dao.kiem_tra('dongY' in request.form, 'Vui lòng xác nhận hủy lịch.')
            lh.trangThai = TrangThaiLichHen.DA_HUY
            return luu_lich(f'Đã hủy lịch hẹn #{lh.id}.', '/khachhang')
        return hien_lich(template, trang, qd, lh=lh)

    abort(403)


# --- Kỹ thuật viên ---

@app.route('/kythuatvien', methods=['GET', 'POST'])
@login_required
def kythuatvien():
    if current_user.user_role != UserRoleEnum.KYTHUATVIEN:
        abort(403)
    return xu_ly_loi_lich(xu_ly_kythuatvien, '/kythuatvien')


def xu_ly_kythuatvien():
    template = 'kythuatvien/index.html'
    trang = request.args.get('trang', 'ds')
    qd = dao.quy_dinh()
    query = LichHen.query.filter_by(kyThuatVien_id=current_user.id)

    if trang == 'ds':
        return hien_lich(template, trang, qd, ds=loc_lich(query), nv=[])

    lh = lay_lich(query, trang)
    if trang == 'chitiet':
        if request.method == 'POST':
            abort(403)
        return hien_lich(template, trang, qd, lh=lh)

    if trang == 'phieu':
        if request.method == 'POST':
            dao.lap_phieu(lh, request.form)
            return luu_lich('Đã lưu phiếu dịch vụ.', '/kythuatvien')
        return hien_lich(template, trang, qd, lh=lh)

    abort(403)


# --- Thu ngân ---

@app.route('/thungan', methods=['GET', 'POST'])
@login_required
def thungan():
    if current_user.user_role != UserRoleEnum.THUNGAN:
        abort(403)
    return xu_ly_loi_lich(xu_ly_thungan, '/thungan')


def xu_ly_thungan():
    template = 'thungan/index.html'
    trang = request.args.get('trang', 'ds')
    qd = dao.quy_dinh()
    query = LichHen.query.filter(LichHen.trangThai == TrangThaiLichHen.HOAN_THANH,
                                LichHen.chiTietLichHen.any())

    if trang == 'ds':
        ds = [lh for lh in loc_lich(query) if dao.phieu_day_du(lh)]
        if request.args.get('thanhtoan') == 'cho':
            ds = [lh for lh in ds if not lh.hoaDon]
        elif request.args.get('thanhtoan') == 'xong':
            ds = [lh for lh in ds if lh.hoaDon]
        return hien_lich(template, trang, qd, ds=ds, nv=[])

    lh = lay_lich(query, trang)

    if trang == 'chitiet':
        if request.method == 'POST':
            abort(403)
        return hien_lich(template, trang, qd, lh=lh)

    if trang == 'hoadon':
        if lh.hoaDon:
            return hien_lich(template, trang, qd, lh=lh, hd=lh.hoaDon[0])

        f = request.form
        tra = f.get('nut') == 'tra'
        hd = dao.tinh_tien(lh, f, qd, tra)

        if tra:
            dao.kiem_tra(f.get('tong') == format(hd.tongTien, '.2f'),
                         'Số tiền đã thay đổi. Kiểm tra lại hóa đơn.')
            hd.thuNgan_id = current_user.id
            db.session.add(hd)
            return luu_lich('Đã thanh toán.', request.full_path)

        return hien_lich(template, trang, qd, lh=lh, hd=hd)

    abort(403)


# --- Admin: thống kê theo tháng ---

@app.route('/admin/thongke', methods=['GET', 'POST'])
@login_required
def thongke():
    if current_user.user_role != UserRoleEnum.ADMIN:
        abort(403)
    return xu_ly_loi_lich(xu_ly_thongke, '/admin/thongke')


def xu_ly_thongke():
    thang = request.args.get('thang') or date.today().strftime('%Y-%m')
    stats, doanhThu = dao.thong_ke_thang(thang)
    from eapp.admin import admin
    return admin.index_view.render('admin/index.html', stats=stats, thang=thang,
                                   doanhThu=doanhThu)


# --- Tương thích URL /lichhen cũ ---

@app.route('/lichhen', methods=['GET', 'POST'])
@login_required
def lichhen():
    duong_dan = {
        UserRoleEnum.KHACHHANG: '/khachhang',
        UserRoleEnum.LETAN: '/letan',
        UserRoleEnum.KYTHUATVIEN: '/kythuatvien',
        UserRoleEnum.THUNGAN: '/thungan',
        UserRoleEnum.QUANLY: '/quanly',
        UserRoleEnum.ADMIN: '/admin/thongke'
    }.get(current_user.user_role)
    if not duong_dan:
        abort(403)
    if request.query_string:
        duong_dan += '?' + request.query_string.decode('latin-1')
    # 307 giữ nguyên phương thức POST và nội dung form đối với URL cũ.
    return redirect(duong_dan, code=307 if request.method == 'POST' else 302)


@app.route('/quanly', methods=['GET', 'POST'])
@login_required
def quanly():
    if current_user.user_role != UserRoleEnum.QUANLY:
        abort(403)

    qd = dao.quy_dinh()
    if request.method == 'POST':
        f = request.form
        try:
            if 'vat' in f:
                vat, gioiHan, giam = int(f['vat']), int(f['gioiHan']), int(f['giam'])
                dao.kiem_tra(0 <= vat <= 100 and 1 <= gioiHan <= 1000 and 0 <= giam <= 20,
                         'Kiểm tra VAT, giới hạn khách và giảm giá tối đa 20%.')
                db.session.add(QuyDinh(vat=vat, gioiHan=gioiHan, giamToiDa=giam,
                                       choGiam='bat' in f, quanLy_id=current_user.id))
            elif 'gia' in f:
                dv = db.get_or_404(DichVu, int(f['dv']))
                gia = Decimal(f['gia'])
                dao.kiem_tra(gia.is_finite() and 0 < gia < 10**10, 'Giá không hợp lệ.')
                dv.giaDV = gia
            else:
                code = f['ma'].strip().upper()
                tyLe = int(f['tyLe'])
                dao.kiem_tra(0 < len(code) <= 30 and 0 < tyLe <= qd.giamToiDa, 'Kiểm tra mã và tỷ lệ giảm.')
                m = MaGiamGia.query.filter_by(ma=code).first() or MaGiamGia(ma=code)
                m.tyLe, m.hanDung, m.trangThai = tyLe, date.fromisoformat(f['han']), 'bat' in f
                db.session.add(m)
            db.session.commit()
            flash('Đã cập nhật.', 'success')
        except (ValueError, InvalidOperation, KeyError) as err:
            db.session.rollback()
            flash(str(err) if isinstance(err, ValueError) and str(err)[:1].isupper()
                  else 'Vui lòng kiểm tra dữ liệu đã nhập.', 'danger')
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception('Lỗi cập nhật quy định')
            flash('Không lưu được thay đổi. Vui lòng thử lại.', 'danger')
        return redirect('/quanly')
    return render_template('quanly/index.html', qd=qd, dv=DichVu.query.all(), dsMa=MaGiamGia.query.all())


@app.route('/login')
def login_view():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login_process():
    if not request.form.get('username', '').strip() or not request.form.get('password', '').strip():
        return render_template('login.html', err_msg='Nhập đầy đủ tên đăng nhập và mật khẩu.')
    username = request.form.get('username', '')
    password = request.form.get('password', '')
    u = dao.authenticate(username=username, password=password)
    if u:
        login_user(user=u)

        if u.user_role == UserRoleEnum.ADMIN:
            return redirect('/admin')

        if u.user_role == UserRoleEnum.LETAN:
            return redirect('/letan')

        if u.user_role == UserRoleEnum.KYTHUATVIEN:
            return redirect('/kythuatvien')

        if u.user_role == UserRoleEnum.THUNGAN:
            return redirect('/thungan')

        if u.user_role == UserRoleEnum.QUANLY:
            return redirect('/quanly')

        if u.user_role == UserRoleEnum.KHACHHANG:
            return redirect('/')

    return render_template('login.html', err_msg='Sai tên đăng nhập hoặc mật khẩu')

@app.route('/logout')
def logout_view():
    logout_user()
    return redirect('/login')

@app.route('/register')
def register_view():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register_process():
    name = request.form.get('name', '').strip()
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    confirm = request.form.get('confirm', '')

    err_msg = None
    if not name or not username:
        err_msg = 'Vui lòng nhập họ tên và tên đăng nhập.'
    elif len(name) > 50 or len(username) > 50:
        err_msg = 'Họ tên và tên đăng nhập tối đa 50 ký tự.'
    elif len(password.strip()) < 6:
        err_msg = 'Mật khẩu phải có ít nhất 6 ký tự.'
    elif password != confirm:
        err_msg = 'Mật khẩu không khớp'
    else:
        data = request.form.copy()
        del data['confirm']

        avatar = request.files.get('avatar')

        try:
            dao.add_nguoidung(**data, avatar=avatar)
            return redirect('/login')
        except IntegrityError:
            db.session.rollback()
            err_msg = 'Tên đăng nhập đã tồn tại. Vui lòng chọn tên khác.'
        except Exception:
            db.session.rollback()
            app.logger.exception('Lỗi đăng ký')
            err_msg = 'Không đăng ký được. Vui lòng kiểm tra và thử lại.'


    return render_template('register.html',err_msg=err_msg)

@app.template_global()
def lich_cho_cua_toi():
    if current_user.is_authenticated and current_user.user_role == UserRoleEnum.KHACHHANG:
        return dao.lich_cho_xac_nhan(current_user.id).order_by(LichHen.thoiGianBatDau).all()
    return []


@login.user_loader
def load_nguoiDung(user_id):
    return dao.get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        from eapp import admin
        app.run(debug=True, port=5001)
