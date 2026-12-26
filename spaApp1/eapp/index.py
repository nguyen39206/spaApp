import math
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from eapp.models import (ThongTinLichHen, TrangThaiLichHen, LichHen, KhachHang, KyThuatVien,
                         ChiTietLichHen, QuyDinh, MaGiamGia, HoaDon, TuChoiLich, PhieuDichVu)
from datetime import datetime, timedelta

from flask import render_template, request, redirect, abort, flash
from sqlalchemy.exc import SQLAlchemyError
from flask_login import login_user, logout_user, current_user, login_required
from eapp.models import DichVu, Category, UserRoleEnum
from eapp import app,dao,login,db



@app.route('/')
def index():
    dichvu = dao.load_dichvu(kw = request.args.get('kw'),page = int(request.args.get('page',1)),id = request.args.get('category_id'))
    page_size = app.config['PAGE_SIZE']


    return render_template('index.html',Categories = dao.load_category(),DichVu = dichvu,pages= math.ceil(dao.dichvu_count()/page_size))


@app.route('/letan', methods=['GET', 'POST'])
@login_required
def letan():
    if current_user.user_role != UserRoleEnum.LETAN:
        abort(403)
    if request.args.get('datlich') != '1':
        return render_template('letan/index.html')

    if request.method == 'GET':
        return redirect('/lichhen?trang=dat')
    form = request.form

    ten = form.get('hoTen', '').strip()
    sdt = re.sub(r'[ .-]', '', form.get('soDienThoai', ''))
    if not ten or len(ten) > 50 or not re.fullmatch(r'\+?[0-9]{9,15}', sdt):
        return render_template('letan/index.html', err_msg='Vui lòng kiểm tra họ tên và số điện thoại (9–15 chữ số).')

    dsDichVu = dao.load_dichvu_datlich()
    daChon = set(form.getlist('dichVu'))
    dichVu = [dv for dv in dsDichVu if str(dv.id) in daChon]
    err_msg = None
    thoiLuong = ketThuc = None
    dsNhanVien = []
    if form.get('buoc') in ('kiemtra', 'xacnhan'):
        if not daChon or len(dichVu) != len(daChon):
            err_msg = 'Vui lòng chọn ít nhất một dịch vụ đang hoạt động.'
        elif any(not 15 <= dv.thoiLuongDV <= 120 for dv in dichVu):
            err_msg = 'Thời lượng mỗi dịch vụ phải từ 15 đến 120 phút.'
        else:
            try:
                batDau = datetime.strptime(form.get('ngayHen', '') + ' ' + form.get('gioHen', ''),
                                           '%Y-%m-%d %H:%M')
                if batDau <= datetime.now():
                    err_msg = 'Vui lòng chọn giờ hẹn trong tương lai.'
                else:
                    thoiLuong = sum(dv.thoiLuongDV for dv in dichVu)
                    ketThuc = batDau + timedelta(minutes=thoiLuong)
            except (ValueError, OverflowError):
                err_msg = 'Ngày hoặc giờ hẹn không hợp lệ.'

    if ketThuc:
        try:
            maNV = form.get('kyThuatVien_id', type=int)
            if form.get('buoc') == 'xacnhan' and maNV:
                maLH = dao.add_lichhen(ten, sdt, current_user.id, maNV, batDau, ketThuc, dichVu)
                if maLH:
                    flash(f'Đặt lịch thành công. Mã lịch hẹn #{maLH}, lúc {batDau:%H:%M ngày %d/%m/%Y}.', 'datlich')
                    return redirect('/letan')
                err_msg = 'Kỹ thuật viên vừa chọn không còn trống. Vui lòng tìm lại.'
            else:
                dsNhanVien = dao.load_kythuatvien_trong(batDau, ketThuc)
                if not dsNhanVien:
                    err_msg = 'Không có kỹ thuật viên phù hợp. Hãy chọn lại dịch vụ hoặc giờ hẹn.'
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception('Lỗi đặt lịch trực tiếp')
            err_msg = 'Đặt lịch thất bại. Vui lòng thử lại.'

    return render_template('letan/index.html', dsDichVu=dsDichVu, daChon=daChon, dsNhanVien=dsNhanVien,
                           err_msg=err_msg, thoiLuong=thoiLuong, ketThuc=ketThuc)


@app.route('/kythuatvien')
@login_required
def kythuatvien():
    if current_user.user_role == UserRoleEnum.KYTHUATVIEN:
        return render_template('kythuatvien/index.html')
    abort(403)


@app.route('/thungan')
@login_required
def thungan():
    if current_user.user_role == UserRoleEnum.THUNGAN:
        return render_template('thungan/index.html')
    abort(403)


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
    return render_template('quanly/index.html', qd=qd, dv=DichVu.query.all(),
                           dsMa=MaGiamGia.query.all())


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
    password = request.form.get('password')
    confirm = request.form.get('confirm')

    err_msg=None
    if password != confirm or not password or not confirm:
        err_msg = "Mật khẩu không khớp"
    else:
        data = request.form.copy()
        del data['confirm']

        avatar = request.files.get('avatar')

        try:
            dao.add_nguoidung(**data, avatar=avatar)
            return redirect('/login')
        except Exception as ex:
            err_msg = str(ex)


    return render_template('register.html',err_msg=err_msg)

@app.template_global()
def lich_cho_cua_toi():
    if current_user.is_authenticated and current_user.user_role == UserRoleEnum.KHACHHANG:
        return dao.lich_cho_xac_nhan(current_user.id).order_by(LichHen.thoiGianBatDau).all()
    return []


@app.route('/lichhen', methods=['GET', 'POST'])
@login_required
def lichhen():
    try:
        return xu_ly_lich_hen()
    except (ValueError, OverflowError, InvalidOperation) as err:
        db.session.rollback()
        flash(str(err) if isinstance(err, ValueError) and str(err)[:1].isupper()
              else 'Kiểm tra lại số liệu hoặc ngày giờ.')
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception('Lỗi xử lý nghiệp vụ')
        flash('Không lưu được dữ liệu. Vui lòng kiểm tra và thử lại.')
    return redirect(request.full_path if request.method == 'POST' else '/lichhen')


def xu_ly_lich_hen():
    role = current_user.user_role
    f = request.form
    post = request.method == 'POST'
    ma = request.args.get('id', type=int)
    trang = request.args.get('trang', 'ds')
    qd = dao.quy_dinh()
    dsTuChoi = {r.lichHen_id for r in TuChoiLich.query.all()}

    def hien(**data):
        return render_template('lichhen.html', role=role, R=UserRoleEnum, TT=TrangThaiLichHen, qd=qd,
                               tuChoi=dsTuChoi, trang=trang, **data)

    def luu(msg, link='/lichhen'):
        db.session.commit()
        flash(msg)
        return redirect(link)

    if role == UserRoleEnum.QUANLY:
        return redirect('/quanly', code=307 if post else 302)

    if role == UserRoleEnum.ADMIN:
        thang = request.args.get('thang') or date.today().strftime('%Y-%m')
        dau = datetime.strptime(thang, '%Y-%m')
        cuoi = (dau + timedelta(days=32)).replace(day=1)
        ds = HoaDon.query.filter(HoaDon.ngayLap >= dau, HoaDon.ngayLap < cuoi,
                                 HoaDon.trangThai == 'DA_THANH_TOAN').all()
        thongKe = {}
        phieu = PhieuDichVu.query.join(PhieuDichVu.lichHen).filter(
            LichHen.trangThai == TrangThaiLichHen.HOAN_THANH, PhieuDichVu.ngayLap >= dau,
            PhieuDichVu.ngayLap < cuoi).all()
        for p in phieu:
            for dong in p.chiTiet:
                ten = dong.chiTietLichHen.dichVu.tenDV
                thongKe[ten] = thongKe.get(ten, 0) + 1
        return hien(thang=thang, doanhThu=sum(h.tongTien for h in ds), thongKe=thongKe)

    query = LichHen.query
    if role == UserRoleEnum.KHACHHANG:
        query = dao.lich_cho_xac_nhan(current_user.id)
    elif role == UserRoleEnum.KYTHUATVIEN:
        query = query.filter_by(kyThuatVien_id=current_user.id)
    elif role == UserRoleEnum.THUNGAN:
        query = query.filter(LichHen.trangThai == TrangThaiLichHen.HOAN_THANH, LichHen.chiTietLichHen.any())
    elif role != UserRoleEnum.LETAN:
        abort(403)

    if trang == 'ds':
        if post:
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
        if tt == 'TU_CHOI':
            query = query.filter(LichHen.id.in_(dsTuChoi))
        elif tt in TrangThaiLichHen.__members__:
            query = query.filter(LichHen.trangThai == TrangThaiLichHen[tt], ~LichHen.id.in_(dsTuChoi))
        ds = query.order_by(LichHen.thoiGianBatDau.desc()).all()
        if role == UserRoleEnum.THUNGAN:
            ds = [lh for lh in ds if dao.phieu_day_du(lh)]
            if request.args.get('thanhtoan') == 'cho':
                ds = [lh for lh in ds if not lh.hoaDon]
            elif request.args.get('thanhtoan') == 'xong':
                ds = [lh for lh in ds if lh.hoaDon]
        return hien(ds=ds, nv=KyThuatVien.query.all() if role == UserRoleEnum.LETAN else [])

    lh = None
    if ma:
        q = query.filter(LichHen.id == ma)
        lh = (q.with_for_update() if post else q).first_or_404()
    elif trang != 'dat':
        abort(404)

    if trang == 'xacnhan':
        if role != UserRoleEnum.LETAN:
            abort(403)
        if lh.trangThai != TrangThaiLichHen.CHO_XAC_NHAN:
            return redirect('/lichhen?trang=chitiet&id=' + str(lh.id))
        if post:
            if f.get('nut') == 'tuchoi':
                db.session.add(TuChoiLich(lichHen_id=lh.id))
                lh.trangThai = TrangThaiLichHen.DA_HUY
                lh.leTan_id = current_user.id
                return luu('Đã từ chối lịch #' + str(lh.id))
            dao.xac_nhan_lich(lh, f.get('nv', type=int), current_user.id, qd)
            return luu('Đã xác nhận lịch #' + str(lh.id))
        dsNV = dao.ds_nhan_vien(lh.thoiGianBatDau, lh.thoiGianKetThuc, qd.gioiHan, lh.id)
        return hien(lh=lh, dsNV=dsNV)

    if trang == 'dat':
        if role not in (UserRoleEnum.KHACHHANG, UserRoleEnum.LETAN) or (lh and role != UserRoleEnum.LETAN):
            abort(403)
        if lh and lh.trangThai == TrangThaiLichHen.CHO_XAC_NHAN:
            return redirect('/lichhen?trang=xacnhan&id=' + str(lh.id))
        if lh and lh.trangThai != TrangThaiLichHen.DA_XAC_NHAN:
            abort(403)
        dsNV = None
        if post:
            xem = role == UserRoleEnum.LETAN and f.get('nut') == 'tim'
            try:
                if xem:
                    dsNV = dao.dat_lich(f, current_user, lh, qd, xem=True)
                else:
                    lich = dao.dat_lich(f, current_user, lh, qd)
                    db.session.flush()
                    if ma:
                        return luu('Đã lưu chỉnh sửa.', '/lichhen?trang=chitiet&id=' + str(ma))
                    msg = 'Chờ xác nhận' if role == UserRoleEnum.KHACHHANG else 'Đã xác nhận'
                    return luu(f'Đặt lịch thành công. Lịch #{lich.id} · {msg}.')
            except (ValueError, OverflowError) as e:
                db.session.rollback()
                flash(str(e) if str(e)[:1].isupper() else 'Ngày giờ không hợp lệ.')
        elif lh:
            dsNV = dao.ds_nhan_vien(lh.thoiGianBatDau, lh.thoiGianKetThuc, qd.gioiHan, lh.id)
        return hien(lh=lh, dv=dao.load_dichvu_datlich(), dsNV=dsNV)

    if trang == 'chitiet':
        if post:
            if role == UserRoleEnum.KHACHHANG:
                if lh.khachHang_id != current_user.id or lh.trangThai != TrangThaiLichHen.CHO_XAC_NHAN:
                    abort(403)
                dao.kiem_tra('dongY' in f, 'Vui lòng xác nhận hủy lịch.')
                lh.trangThai = TrangThaiLichHen.DA_HUY
                return luu(f'Đã hủy lịch hẹn #{lh.id}.')
            if role != UserRoleEnum.LETAN or lh.trangThai not in (TrangThaiLichHen.CHO_XAC_NHAN, TrangThaiLichHen.DA_XAC_NHAN):
                abort(403)
            dao.kiem_tra('dongY' in f, 'Vui lòng xác nhận thao tác.')
            if lh.trangThai == TrangThaiLichHen.CHO_XAC_NHAN:
                db.session.add(TuChoiLich(lichHen_id=lh.id))
            lh.trangThai, lh.leTan_id = TrangThaiLichHen.DA_HUY, current_user.id
            return luu('Đã cập nhật trạng thái lịch.')
        return hien(lh=lh)

    if trang == 'phieu' and role == UserRoleEnum.KYTHUATVIEN:
        if post:
            dao.lap_phieu(lh, f)
            return luu('Đã lưu phiếu dịch vụ.')
        return hien(lh=lh)

    if trang == 'hoadon' and role == UserRoleEnum.THUNGAN:
        if lh.hoaDon:
            return hien(lh=lh, hd=lh.hoaDon[0])
        code = f.get('ma', '').strip().upper()
        tra = f.get('nut') == 'tra'
        hd = dao.tinh_tien(lh, code, qd, tra)
        if tra:
            dao.kiem_tra(f.get('tong') == format(hd.tongTien, '.2f'), 'Số tiền đã thay đổi. Kiểm tra lại hóa đơn.')
            hd.thuNgan_id = current_user.id
            db.session.add(hd)
            return luu('Đã thanh toán.', request.full_path)
        return hien(lh=lh, hd=hd)
    abort(403)


@login.user_loader
def load_nguoiDung(user_id):
    return dao.get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        from eapp import admin

        app.run(debug=True, port=5001)
