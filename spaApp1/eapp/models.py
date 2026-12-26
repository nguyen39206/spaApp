from os import name
from string import hexdigits
from sqlalchemy import Date
from datetime import datetime
from sqlalchemy import  Column, Integer, String, DateTime, ForeignKey, Boolean,Text,Float,DECIMAL,Enum
from sqlalchemy.orm import relationship
from enum import Enum as RoleEnum

from sqlalchemy.testing.pickleable import User

from eapp import db,app
from flask_login import UserMixin

class BaseModel(db.Model):
    __abstract__ = True
    id = Column(Integer, primary_key=True,autoincrement=True)

class UserRoleEnum(RoleEnum):
    ADMIN = 1
    KHACHHANG = 2
    LETAN = 3
    KYTHUATVIEN = 4
    THUNGAN = 5
    QUANLY = 6

class TrangThaiLichHen(RoleEnum):
    CHO_XAC_NHAN = 1
    DA_XAC_NHAN = 2
    DANG_THUC_HIEN = 3
    HOAN_THANH = 4
    DA_HUY = 5

class HinhThucDat(RoleEnum):
    TRUC_TIEP = 1
    TRUC_TUYEN = 2





class Category(BaseModel):
    name = Column(String(50), nullable=False,unique=True)
    dichVu =  relationship('DichVu', backref='category', lazy=True)

class NguoiDung(BaseModel, UserMixin):
    name = Column(String(50), nullable=False)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(100), nullable=False)
    avatar = Column(String(100))
    soDienThoai = Column(String(15))
    user_role = Column(Enum(UserRoleEnum), default=UserRoleEnum.KHACHHANG)

    __mapper_args__ = {
        'polymorphic_on': user_role,
        'polymorphic_abstract': True
    }

    def __str__(self):
        return self.name

class AdminUser(NguoiDung):
    __mapper_args__ = {
        'polymorphic_identity': UserRoleEnum.ADMIN
    }

class KhachHang(NguoiDung):
    id = Column(Integer, ForeignKey(NguoiDung.id), primary_key=True)
    ngayDangKy = Column(DateTime, default=datetime.now)
    lichHen = relationship('LichHen', backref='khachHang', lazy=True)

    __mapper_args__ = {
        'polymorphic_identity': UserRoleEnum.KHACHHANG
    }

class NhanVien(NguoiDung):
    id = Column(Integer, ForeignKey(NguoiDung.id), primary_key=True)

    ngayVaoLam = Column(DateTime, default=datetime.now)
    luong = Column(DECIMAL(12, 2), nullable=False)
    trangThai = Column(Boolean, default=True, nullable=False)

    __mapper_args__ = {
        'polymorphic_abstract': True
    }
class LeTan(NhanVien):
    lichHenDaLap = relationship('LichHen',
                                foreign_keys='LichHen.leTan_id',
                                backref='leTan', lazy=True)
    __mapper_args__ = {
        'polymorphic_identity': UserRoleEnum.LETAN
    }

#

class KyThuatVien(NhanVien):
    lichHenDuocGiao = relationship('LichHen',
                                   foreign_keys='LichHen.kyThuatVien_id',
                                   backref='kyThuatVien', lazy=True)

    __mapper_args__ = {
        'polymorphic_identity': UserRoleEnum.KYTHUATVIEN
    }



class ThuNgan(NhanVien):
    __mapper_args__ = {
        'polymorphic_identity': UserRoleEnum.THUNGAN
    }



class QuanLy(NhanVien):
    __mapper_args__ = {
        'polymorphic_identity': UserRoleEnum.QUANLY
    }

class DichVu(BaseModel):

    tenDV = Column(String(100), nullable=False)
    giaDV = Column(DECIMAL(12, 2), nullable=False)
    thoiLuongDV = Column(Integer, nullable=False)
    moTa = Column(Text)
    trangThai = Column(Boolean, default=True, nullable=False)
    category_id = Column(Integer, ForeignKey(Category.id), nullable=False)
    chiTietLichHen = relationship('ChiTietLichHen',
                                  backref='dichVu', lazy=True)
    def __str__(self):
        return self.tenDV


class LichHen(BaseModel):
    ngayTao = Column(DateTime, default=datetime.now, nullable=False)
    thoiGianBatDau = Column(DateTime, nullable=False)
    thoiGianKetThuc = Column(DateTime, nullable=False)
    trangThai = Column(Enum(TrangThaiLichHen),default=TrangThaiLichHen.CHO_XAC_NHAN,nullable=False)
    hinhThucDat = Column(Enum(HinhThucDat), nullable=False)
    khachHang_id = Column(Integer, ForeignKey(KhachHang.id), nullable=False)
    leTan_id = Column(Integer, ForeignKey(NhanVien.id))
    kyThuatVien_id = Column(Integer, ForeignKey(NhanVien.id))
    chiTietLichHen = relationship('ChiTietLichHen',backref='lichHen', lazy=True)



class ChiTietLichHen(BaseModel):
    thoiLuong = Column(Integer, nullable=False)
    donGiaDuKien = Column(DECIMAL(12, 2), nullable=False)
    lichHen_id = Column(Integer, ForeignKey(LichHen.id), nullable=False)
    dichVu_id = Column(Integer, ForeignKey(DichVu.id), nullable=False)



class ThongTinLichHen(BaseModel):
    lichHen_id = Column(Integer, ForeignKey(LichHen.id), unique=True, nullable=False)
    hoTen = Column(String(50), nullable=False)
    soDienThoai = Column(String(15), nullable=False)
    ghiChu = Column(Text)


LichHen.thongTin = relationship(ThongTinLichHen, uselist=False, cascade='all, delete-orphan')


class QuyDinh(BaseModel):
    vat = Column(Integer, default=10, nullable=False)
    gioiHan = Column(Integer, default=5, nullable=False)
    giamToiDa = Column(Integer, default=20, nullable=False)
    choGiam = Column(Boolean, default=True, nullable=False)
    ngayCapNhat = Column(DateTime, default=datetime.now)
    quanLy_id = Column(Integer, ForeignKey(NhanVien.id))


class MaGiamGia(BaseModel):
    ma = Column(String(30), unique=True, nullable=False)
    tyLe = Column(Integer, nullable=False)
    hanDung = Column(Date, nullable=False)
    trangThai = Column(Boolean, default=True)


class TuChoiLich(BaseModel):
    lichHen_id = Column(Integer, ForeignKey(LichHen.id), unique=True, nullable=False)


class PhieuDichVu(BaseModel):
    lichHen_id = Column(Integer, ForeignKey(LichHen.id), unique=True, nullable=False)
    kyThuatVien_id = Column(Integer, ForeignKey(NhanVien.id), nullable=False)
    ngayLap = Column(DateTime, default=datetime.now)
    phanHoiKH = Column(Text)
    lichHen = relationship(LichHen, backref=db.backref('phieuDichVu', uselist=False))
    chiTiet = relationship('ChiTietPhieuDichVu', backref='phieuDichVu', lazy=True)


class ChiTietPhieuDichVu(BaseModel):
    phieuDichVu_id = Column(Integer, ForeignKey(PhieuDichVu.id), nullable=False)
    chiTietLichHen_id = Column(Integer, ForeignKey(ChiTietLichHen.id), unique=True, nullable=False)
    thoiLuong = Column(Integer, nullable=False)
    giaDV = Column(DECIMAL(12, 2), nullable=False)
    ghiChu = Column(Text)
    chiTietLichHen = relationship(ChiTietLichHen, backref=db.backref('chiTietPhieu', uselist=False))


class HoaDon(BaseModel):
    lichHen_id = Column(Integer, ForeignKey(LichHen.id), unique=True, nullable=False)
    thuNgan_id = Column(Integer, ForeignKey(NhanVien.id), nullable=False)
    ngayLap = Column(DateTime, default=datetime.now, nullable=False)
    trangThai = Column(String(30), default='DA_THANH_TOAN')
    maGiam = Column(String(30))
    tongTienDV = Column(DECIMAL(16, 2), nullable=False)
    tienGiam = Column(DECIMAL(16, 2), nullable=False)
    tienVAT = Column(DECIMAL(16, 2), nullable=False)
    tongTien = Column(DECIMAL(16, 2), nullable=False)
    lichHen = relationship(LichHen, backref='hoaDon')


class ChiTietHoaDon(BaseModel):
    hoaDon_id = Column(Integer, ForeignKey(HoaDon.id), nullable=False)
    chiTietPhieu_id = Column(Integer, ForeignKey(ChiTietPhieuDichVu.id), unique=True, nullable=False)
    tenDV = Column(String(50), nullable=False)
    donGia = Column(DECIMAL(12, 2), nullable=False)
    tyLeGiam = Column(Integer, nullable=False)
    tyLeVAT = Column(Integer, nullable=False)
    tienGiam = Column(DECIMAL(12, 2), nullable=False)
    tienVAT = Column(DECIMAL(12, 2), nullable=False)
    thanhTien = Column(DECIMAL(14, 2), nullable=False)
    hoaDon = relationship(HoaDon, backref='chiTiet')
    chiTietPhieu = relationship(ChiTietPhieuDichVu)


if __name__ == '__main__':
    with app.app_context():
        #db.drop_all()
        db.create_all()




