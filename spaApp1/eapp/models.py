from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, Enum, DateTime, Date, Numeric, Text
from sqlalchemy.orm import relationship
from enum import Enum as RoleEnum
from eapp import db, app
from flask_login import UserMixin
from datetime import datetime, date


class BaseModel(db.Model):
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)


class ChucVu(RoleEnum):
    LE_TAN = 1
    KY_THUAT_VIEN = 2
    THU_NGAN = 3
    QUAN_LY = 4
    QUAN_TRI_VIEN = 5


class TrangThaiLichHen(RoleEnum):
    CHO_XAC_NHAN = 1
    DA_XAC_NHAN = 2
    DANG_THUC_HIEN = 3
    HOAN_THANH = 4
    DA_HUY = 5


class TrangThaiHoaDon(RoleEnum):
    CHUA_THANH_TOAN = 1
    DA_THANH_TOAN = 2


class NguoiDung(BaseModel):
    __tablename__ = 'NguoiDung'


    hoTen = Column(String(100), nullable=False)
    sDT = Column(String(15), nullable=False)
    email = Column(String(100))
    loaiNguoiDung = Column(String(20), nullable=False)

    taiKhoan = relationship('TaiKhoan', backref='nguoiDung', uselist=False, lazy=True )

    __mapper_args__ = {
        'polymorphic_on': loaiNguoiDung,
        'polymorphic_identity': 'NguoiDung'
    }

    def __str__(self):
        return self.hoTen


class TaiKhoan(BaseModel, UserMixin):
    __tablename__ = 'TaiKhoan'

    tenDangNhap = Column(String(50), nullable=False, unique=True)
    matKhauHash = Column(String(255), nullable=False)
    trangThai = Column(Boolean, default=True, nullable=False)
    nguoiDung_id = Column( Integer, ForeignKey(NguoiDung.id), nullable=False, unique=True )

    @property
    def is_active(self):
        return self.trangThai

    def __str__(self):
        return self.tenDangNhap


class KhachHang(NguoiDung):
    __tablename__ = 'KhachHang'

    id = Column( Integer, ForeignKey(NguoiDung.id), primary_key=True )
    maKH = Column(String(20), nullable=False, unique=True)

    lichHens = relationship( 'LichHen', backref='khachHang',lazy=True)

    __mapper_args__ = {
        'polymorphic_identity': 'KhachHang'
    }


class NhanVien(NguoiDung):
    __tablename__ = 'NhanVien'

    maNV = Column(String(20), nullable=False, unique=True)
    ngayVaoLam = Column(Date, default=date.today)
    trangThaiLamViec = Column(Boolean, default=True)
    chucVu = Column(Enum(ChucVu), nullable=False)

    lichHenTiepNhan = relationship('LichHen', foreign_keys='LichHen.leTan_id', backref='leTan', lazy=True )
    lichHenPhanCong = relationship('LichHen', foreign_keys='LichHen.kyThuatVien_id',backref='kyThuatVien',lazy=True )
    hoaDons = relationship('HoaDon',backref='thuNgan',lazy=True)
    quyDinhs = relationship('QuyDinh',backref='quanLy', lazy=True )

    __mapper_args__ = {
        'polymorphic_identity': 'NhanVien'
    }


class DichVu(BaseModel):
    __tablename__ = 'DichVu'

    tenDV = Column(String(100), nullable=False)
    moTa = Column(Text)
    thoiLuong = Column(Integer, nullable=False)
    giaDV = Column(Numeric(15, 2), nullable=False)
    trangThai = Column(Boolean, default=True)

    chiTietLichHens = relationship('ChiTietLichHen', backref='dichVu',lazy=True)

    def __str__(self):
        return self.tenDV


class LichHen(BaseModel):
    __tablename__ = 'LichHen'


    ngayTao = Column(DateTime, default=datetime.now)
    thoiGianBatDau = Column(DateTime, nullable=False)
    trangThai = Column( Enum(TrangThaiLichHen), default=TrangThaiLichHen.CHO_XAC_NHAN,nullable=False)
    khachHang_id = Column( Integer, ForeignKey(KhachHang.id),nullable=False)
    leTan_id = Column( Integer,ForeignKey(NhanVien.id), nullable=True )
    kyThuatVien_id = Column( Integer, ForeignKey(NhanVien.id), nullable=True )

    chiTiets = relationship( 'ChiTietLichHen', backref='lichHen', cascade='all, delete-orphan', lazy=True )
    phieuDichVu = relationship('PhieuDichVu', backref='lichHen', uselist=False, lazy=True)




class ChiTietLichHen(BaseModel):
    __tablename__ = 'ChiTietLichHen'


    thoiLuong = Column(Integer, nullable=False)
    donGiaDuKien = Column(Numeric(15, 2), nullable=False)
    lichHen_id = Column(  Integer,ForeignKey(LichHen.id), nullable=False )
    dichVu_id = Column( Integer,  ForeignKey(DichVu.id),nullable=False)

    chiTietPhieuDichVu = relationship('ChiTietPhieuDichVu', backref='chiTietLichHen',uselist=False, lazy=True)




class PhieuDichVu(BaseModel):
    __tablename__ = 'PhieuDichVu'


    ngayLap = Column(DateTime, default=datetime.now)
    phanHoiKH = Column(Text)
    lichHen_id = Column( Integer, ForeignKey(LichHen.id), nullable=False, unique=True)

    chiTiets = relationship( 'ChiTietPhieuDichVu',backref='phieuDichVu',cascade='all, delete-orphan', lazy=True )
    hoaDon = relationship( 'HoaDon', backref='phieuDichVu',  uselist=False,  lazy=True )




class ChiTietPhieuDichVu(BaseModel):
    __tablename__ = 'ChiTietPhieuDichVu'


    ghiChu = Column(Text)
    phieuDichVu_id = Column( Integer,ForeignKey(PhieuDichVu.id), nullable=False )
    chiTietLichHen_id = Column( Integer,ForeignKey(ChiTietLichHen.id), nullable=False,unique=True )

    chiTietHoaDon = relationship( 'ChiTietHoaDon',backref='chiTietPhieuDichVu', uselist=False, lazy=True )




class HoaDon(BaseModel):
    __tablename__ = 'HoaDon'


    ngayLap = Column(DateTime, default=datetime.now)
    trangThai = Column(Enum(TrangThaiHoaDon),default=TrangThaiHoaDon.CHUA_THANH_TOAN, nullable=False )
    phieuDichVu_id = Column( Integer, ForeignKey(PhieuDichVu.id), nullable=False, unique=True )
    thuNgan_id = Column( Integer, ForeignKey(NhanVien.id), nullable=False )

    chiTiets = relationship( 'ChiTietHoaDon', backref='hoaDon', cascade='all, delete-orphan', lazy=True )




class ChiTietHoaDon(BaseModel):
    __tablename__ = 'ChiTietHoaDon'


    donGia = Column(Numeric(15, 2), nullable=False)
    tyLeGiamGia = Column(  Numeric(5, 2), default=0, nullable=False)
    tyLeVAT = Column( Numeric(5, 2), nullable=False )
    hoaDon_id = Column(Integer, ForeignKey(HoaDon.id), nullable=False )
    chiTietPhieuDichVu_id = Column( Integer, ForeignKey(ChiTietPhieuDichVu.id), nullable=False, unique=True )



class QuyDinh(BaseModel):
    __tablename__ = 'QuyDinh'


    ngayApDung = Column(DateTime, default=datetime.now)
    vatMacDinh = Column( Numeric(5, 2), default=10, nullable=False )
    gioiHanKhachCuaNV = Column( Integer,default=5,  nullable=False)
    tyLeGiamGiaToiDa = Column( Numeric(5, 2),default=20, nullable=False )
    trangThai = Column(Boolean, default=True)
    quanLy_id = Column(  Integer,  ForeignKey(NhanVien.id), nullable=False )



if __name__ == '__main__':
    with app.app_context():
        # db.drop_all()
         db.create_all()

