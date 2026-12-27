from eapp.models import (DichVu, NguoiDung, Category, KhachHang, KyThuatVien,
                         LichHen, ChiTietLichHen, TrangThaiLichHen, HinhThucDat)
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
import re
from eapp.models import (ThongTinLichHen, QuyDinh, PhieuDichVu, ChiTietPhieuDichVu, HoaDon, ChiTietHoaDon,
                         MaGiamGia, UserRoleEnum)
from datetime import timedelta
from uuid import uuid4
from eapp import app,db
import hashlib
from sqlalchemy import func
import cloudinary.uploader


def loc_dichvu(kw=None, id=None):
    query = DichVu.query.filter(DichVu.trangThai == True)
    if kw:
        query = query.filter(DichVu.tenDV.contains(kw))
    if id:
        query = query.filter(DichVu.category_id == id)
    return query


def load_dichvu(kw=None, page=1, id=None):
    page_size = app.config['PAGE_SIZE']
    start = (page - 1) * page_size
    return loc_dichvu(kw, id).slice(start, start + page_size).all()

def load_category():
    query = Category.query
    return query.all()


def dichvu_count(kw=None, id=None):
    return loc_dichvu(kw, id).count()


def authenticate(username,password):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())

    return NguoiDung.query.filter(NguoiDung.username.__eq__(username.strip()),NguoiDung.password.__eq__(password)).first()

def get_user_by_id(user_id):
    return NguoiDung.query.get(user_id)

def thong_ke_thang(thang):
    dau = datetime.strptime(thang, '%Y-%m')
    cuoi = (dau + timedelta(days=32)).replace(day=1)
    ds = HoaDon.query.filter(HoaDon.ngayLap >= dau, HoaDon.ngayLap < cuoi,
                             HoaDon.trangThai == 'DA_THANH_TOAN').all()
    thongKe = {}
    phieu = PhieuDichVu.query.join(PhieuDichVu.lichHen).filter(
        LichHen.trangThai == TrangThaiLichHen.HOAN_THANH,
        PhieuDichVu.ngayLap >= dau, PhieuDichVu.ngayLap < cuoi).all()
    for p in phieu:
        for dong in p.chiTiet:
            ten = dong.chiTietLichHen.dichVu.tenDV
            thongKe[ten] = thongKe.get(ten, 0) + 1
    stats = [(i, ten, count) for i, (ten, count) in enumerate(thongKe.items(), 1)]
    return stats, sum(h.tongTien for h in ds)

def count_dichvu_by_cate():
    return (db.session.query(Category.id,Category.name,func.count(DichVu.id))
            .join(DichVu,DichVu.category_id == Category.id, isouter=True).group_by(Category.id).all())

def add_nguoidung(name ,username,password, avatar):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())

    u = KhachHang(name=name.strip() ,username=username.strip(),password=password)

    if avatar:
        res = cloudinary.uploader.upload(avatar)
        u.avatar = res['secure_url']
    db.session.add(u)
    db.session.commit()

def load_dichvu_datlich():
    return DichVu.query.filter(DichVu.trangThai == True).all()




def lich_cho_xac_nhan(khachHang_id):
    return LichHen.query.filter_by(khachHang_id=khachHang_id,
                                   trangThai=TrangThaiLichHen.CHO_XAC_NHAN)


def quy_dinh():
    return QuyDinh.query.order_by(QuyDinh.id.desc()).first() or QuyDinh(
        vat=10, gioiHan=5, giamToiDa=20, choGiam=True)


def kiem_tra(dung, loi):
    if not dung:
        raise ValueError(loi)


def ds_nhan_vien(batDau, ketThuc, gioiHan, boQua=None, maNV=None):
    dauNgay = batDau.replace(hour=0, minute=0, second=0, microsecond=0)
    cuoiNgay = dauNgay + timedelta(days=1)
    query = KyThuatVien.query.filter_by(trangThai=True)
    if maNV:
        query = query.filter_by(id=maNV).with_for_update()
    ds = []
    for nv in query.all():
        lich = LichHen.query.filter(LichHen.kyThuatVien_id == nv.id,
                                    LichHen.trangThai.notin_((TrangThaiLichHen.DA_HUY,
                                                              TrangThaiLichHen.TU_CHOI)),
                                    LichHen.thoiGianKetThuc > dauNgay,
                                    LichHen.thoiGianBatDau < max(cuoiNgay, ketThuc))
        if boQua:
            lich = lich.filter(LichHen.id != boQua)
        if maNV:
            lich = lich.with_for_update()
        dsLich = lich.all()
        soKhach = sum(dauNgay <= l.thoiGianBatDau < cuoiNgay for l in dsLich)
        trung = any(l.thoiGianBatDau < ketThuc and l.thoiGianKetThuc > batDau for l in dsLich)
        lyDo = 'Trùng giờ' if trung else 'Đủ khách' if soKhach >= gioiHan else ''
        ds.append((nv, soKhach, lyDo))
    return ds


def kiem_tra_phan_cong(maNV, batDau, ketThuc, gioiHan, boQua=None):
    kiem_tra(maNV and maNV > 0, 'Hãy chọn kỹ thuật viên.')
    ds = ds_nhan_vien(batDau, ketThuc, gioiHan, boQua, maNV)
    kiem_tra(ds and not ds[0][2], 'Kỹ thuật viên không còn trống. Vui lòng chọn lại.')


def xac_nhan_lich(lh, maNV, leTan_id, qd):
    kiem_tra(lh.thoiGianBatDau > datetime.now(), 'Lịch đã quá giờ hẹn.')
    kiem_tra(lh.chiTietLichHen and all(ct.dichVu.trangThai and 15 <= ct.thoiLuong <= 120
                                       for ct in lh.chiTietLichHen), 'Dịch vụ không còn hợp lệ.')
    kiem_tra_phan_cong(maNV, lh.thoiGianBatDau, lh.thoiGianKetThuc, qd.gioiHan, lh.id)
    lh.kyThuatVien_id = maNV
    lh.leTan_id = leTan_id
    lh.trangThai = TrangThaiLichHen.DA_XAC_NHAN


def dat_lich(form, user, lh, qd, xem=False):
    online = user.user_role == UserRoleEnum.KHACHHANG
    ten = user.name if online else form.get('ten', '').strip()
    sdt = re.sub(r'[ .-]', '', form.get('sdt', ''))
    kiem_tra(0 < len(ten) <= 50 and re.fullmatch(r'\+?[0-9]{9,15}', sdt) and len(sdt) <= 15,
             'Kiểm tra lại họ tên và số điện thoại.')
    ids = set(form.getlist('dv'))
    dv = DichVu.query.filter(DichVu.trangThai == True, DichVu.id.in_(ids)).all()
    kiem_tra(dv and ids == {str(d.id) for d in dv}, 'Hãy chọn dịch vụ đang hoạt động.')
    kiem_tra(all(15 <= d.thoiLuongDV <= 120 for d in dv), 'Thời lượng phải từ 15 đến 120 phút.')
    gio = form.get('gio', '')
    if 'ngay' in form:
        gio = form['ngay'] + 'T' + gio
    batDau = datetime.strptime(gio, '%Y-%m-%dT%H:%M')
    kiem_tra(batDau > datetime.now(), 'Giờ hẹn phải ở tương lai.')
    ketThuc = batDau + timedelta(minutes=sum(d.thoiLuongDV for d in dv))
    maNV = form.get('nv', type=int)
    if not online:
        if xem:
            return ds_nhan_vien(batDau, ketThuc, qd.gioiHan, lh.id if lh else None)
        kiem_tra_phan_cong(maNV, batDau, ketThuc, qd.gioiHan, lh.id if lh else None)
    if online:
        kh = db.session.get(KhachHang, user.id)
    elif lh and lh.hinhThucDat == HinhThucDat.TRUC_TUYEN:
        kh = lh.khachHang
    else:
        kh = KhachHang.query.filter_by(name=ten, soDienThoai=sdt).first()
        if not kh:
            kh = KhachHang(name=ten, soDienThoai=sdt, username='khach_' + uuid4().hex, password='!')
    if not lh:
        lh = LichHen(hinhThucDat=HinhThucDat.TRUC_TUYEN if online else HinhThucDat.TRUC_TIEP)
        db.session.add(lh)
    lh.khachHang = kh
    if not lh.thongTin:
        lh.thongTin = ThongTinLichHen()
    lh.thongTin.hoTen = ten
    lh.thongTin.soDienThoai = sdt
    lh.thongTin.ghiChu = form.get('ghiChu', '').strip()[:500]
    lh.thoiGianBatDau, lh.thoiGianKetThuc = batDau, ketThuc
    if not online:
        lh.kyThuatVien_id, lh.leTan_id = maNV, user.id
        lh.trangThai = TrangThaiLichHen.DA_XAC_NHAN
    # Giữ đơn giá đã hẹn cho các dịch vụ không thay đổi.
    cu = {ct.dichVu_id: ct for ct in lh.chiTietLichHen}
    for d in dv:
        ct = cu.pop(d.id, None)
        if ct:
            ct.thoiLuong = d.thoiLuongDV
        else:
            lh.chiTietLichHen.append(ChiTietLichHen(dichVu_id=d.id, thoiLuong=d.thoiLuongDV,
                                                     donGiaDuKien=d.giaDV))
    for ct in cu.values():
        db.session.delete(ct)
    return lh


def lap_phieu(lh, form):
    kiem_tra(lh.trangThai in (TrangThaiLichHen.DA_XAC_NHAN, TrangThaiLichHen.DANG_THUC_HIEN) and lh.chiTietLichHen,
             'Lịch không đủ điều kiện lập phiếu.')
    kiem_tra(lh.thoiGianBatDau.date() <= date.today(), 'Chưa tới ngày hẹn nên chưa thể lập phiếu.')
    tt = form.get('trangThai')
    kiem_tra(tt in ('DANG_THUC_HIEN', 'HOAN_THANH'), 'Chọn trạng thái thực hiện.')
    phieu = lh.phieuDichVu
    if not phieu:
        phieu = PhieuDichVu(lichHen=lh, kyThuatVien_id=lh.kyThuatVien_id)
        db.session.add(phieu)
    phieu.phanHoiKH = form.get('phanHoi', '').strip()
    for ct in lh.chiTietLichHen:
        phut = form.get('phut' + str(ct.id), type=int)
        kiem_tra(phut and 15 <= phut <= 120, 'Thời lượng từng dịch vụ phải từ 15 đến 120 phút.')
        dong = ct.chiTietPhieu
        if not dong:
            dong = ChiTietPhieuDichVu(phieuDichVu=phieu, chiTietLichHen=ct, giaDV=ct.donGiaDuKien)
            db.session.add(dong)
        dong.thoiLuong = phut
        dong.ghiChu = form.get('ghiChu' + str(ct.id), '').strip()
    lh.trangThai = TrangThaiLichHen[tt]


def phieu_day_du(lh):
    if not lh.phieuDichVu or not lh.chiTietLichHen:
        return False
    return {ct.id for ct in lh.chiTietLichHen} == {
        dong.chiTietLichHen_id for dong in lh.phieuDichVu.chiTiet
    }


def tinh_tien(lh, form, qd, luu=False):
    kiem_tra(lh.trangThai == TrangThaiLichHen.HOAN_THANH and phieu_day_du(lh),
             'Cần hoàn thành lịch và lập đủ chi tiết phiếu dịch vụ.')
    kiem_tra(not lh.hoaDon, 'Lịch đã thanh toán.')
    ma_theo_dong = {dong.id: form.get(f'ma_{dong.id}', '').strip().upper()
                    for dong in lh.phieuDichVu.chiTiet}
    ds_ma = {}
    for ma in sorted(set(ma_theo_dong.values()) - {''}):
        query = MaGiamGia.query.filter_by(ma=ma, trangThai=True)
        m = query.with_for_update().first() if luu else query.first()
        kiem_tra(qd.choGiam and m and m.hanDung >= date.today(), 'Mã không hợp lệ, hết hạn hoặc đang tắt.')
        kiem_tra(0 < m.tyLe <= min(20, qd.giamToiDa), 'Mức giảm vượt quy định.')
        ds_ma[ma] = m
    hd = HoaDon(lichHen_id=lh.id, tongTienDV=0, tienGiam=0, tienVAT=0, tongTien=0)
    for dong in lh.phieuDichVu.chiTiet:
        m = ds_ma.get(ma_theo_dong.get(dong.id))
        giam = m.tyLe if m else 0
        gia = dong.giaDV
        tienGiam = (gia * giam / 100).quantize(Decimal('0.01'), ROUND_HALF_UP)
        vat = ((gia - tienGiam) * qd.vat / 100).quantize(Decimal('0.01'), ROUND_HALF_UP)
        tien = gia - tienGiam + vat
        hd.chiTiet.append(ChiTietHoaDon(chiTietPhieu_id=dong.id, tenDV=dong.chiTietLichHen.dichVu.tenDV, donGia=gia,
                                        maGiamGia=m, tyLeGiam=giam, tyLeVAT=qd.vat, tienGiam=tienGiam,
                                        tienVAT=vat, thanhTien=tien))
        hd.tongTienDV += gia
        hd.tienGiam += tienGiam
        hd.tienVAT += vat
        hd.tongTien += tien
    return hd
