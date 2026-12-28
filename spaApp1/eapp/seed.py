from eapp import app, db
from eapp.models import *
from datetime import datetime, timedelta, date
from decimal import Decimal
import hashlib


def hash_password(password):
    return hashlib.md5(password.encode('utf-8')).hexdigest()


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # ==========================================
        # 1. TÀI KHOẢN NGƯỜI DÙNG
        # ==========================================

        password = hash_password('123456')

        admin = AdminUser(
            name='Quản trị viên',
            username='admin',
            password=password,
            soDienThoai='0900000001'
        )

        kh1 = KhachHang(
            name='Nguyễn Thị Ngọc Anh',
            username='khachhang1',
            password=password,
            soDienThoai='0901111111'
        )

        kh2 = KhachHang(
            name='Trần Minh Thư',
            username='khachhang2',
            password=password,
            soDienThoai='0902222222'
        )

        kh3 = KhachHang(
            name='Lê Hoàng Yến',
            username='khachhang3',
            password=password,
            soDienThoai='0903333333'
        )

        lt1 = LeTan(
            name='Phạm Thị Thu Hà',
            username='letan1',
            password=password,
            soDienThoai='0911111111',
            luong=8000000
        )

        lt2 = LeTan(
            name='Nguyễn Thanh Trúc',
            username='letan2',
            password=password,
            soDienThoai='0911111112',
            luong=8500000
        )

        ktv1 = KyThuatVien(
            name='Trần Thị Mai',
            username='ktv1',
            password=password,
            soDienThoai='0922222221',
            luong=12000000
        )

        ktv2 = KyThuatVien(
            name='Lê Ngọc Hân',
            username='ktv2',
            password=password,
            soDienThoai='0922222222',
            luong=11000000
        )

        ktv3 = KyThuatVien(
            name='Phạm Minh Châu',
            username='ktv3',
            password=password,
            soDienThoai='0922222223',
            luong=10000000
        )

        tn1 = ThuNgan(
            name='Võ Thị Mỹ Linh',
            username='thungan1',
            password=password,
            soDienThoai='0933333331',
            luong=9000000
        )

        ql1 = QuanLy(
            name='Nguyễn Hoàng Nam',
            username='quanly1',
            password=password,
            soDienThoai='0944444441',
            luong=18000000
        )

        db.session.add_all([
            admin, kh1, kh2, kh3,
            lt1, lt2,
            ktv1, ktv2, ktv3,
            tn1, ql1
        ])

        db.session.flush()

        # ==========================================
        # 2. DANH MỤC DỊCH VỤ
        # ==========================================

        c1 = Category(name='Chăm sóc da')
        c2 = Category(name='Massage')
        c3 = Category(name='Gội đầu dưỡng sinh')
        c4 = Category(name='Triệt lông')
        c5 = Category(name='Chăm sóc móng')
        c6 = Category(name='Tắm trắng')

        db.session.add_all([c1, c2, c3, c4, c5, c6])
        db.session.flush()

        # ==========================================
        # 3. DỊCH VỤ
        # ==========================================

        dv1 = DichVu(
            tenDV='Chăm sóc da cơ bản',
            giaDV=250000,
            thoiLuongDV=45,
            moTa='Làm sạch và dưỡng ẩm da mặt',
            category_id=c1.id
        )

        dv2 = DichVu(
            tenDV='Chăm sóc da chuyên sâu',
            giaDV=450000,
            thoiLuongDV=90,
            moTa='Chăm sóc da và phục hồi chuyên sâu',
            category_id=c1.id
        )

        dv3 = DichVu(
            tenDV='Massage toàn thân',
            giaDV=350000,
            thoiLuongDV=60,
            moTa='Massage thư giãn toàn thân',
            category_id=c2.id
        )

        dv4 = DichVu(
            tenDV='Massage đá nóng',
            giaDV=500000,
            thoiLuongDV=90,
            moTa='Massage thư giãn bằng đá nóng',
            category_id=c2.id
        )

        dv5 = DichVu(
            tenDV='Massage chân',
            giaDV=200000,
            thoiLuongDV=30,
            moTa='Massage giảm mệt mỏi vùng chân',
            category_id=c2.id
        )

        dv6 = DichVu(
            tenDV='Gội đầu dưỡng sinh cơ bản',
            giaDV=150000,
            thoiLuongDV=45,
            moTa='Gội đầu kết hợp massage thư giãn',
            category_id=c3.id
        )

        dv7 = DichVu(
            tenDV='Gội đầu dưỡng sinh VIP',
            giaDV=300000,
            thoiLuongDV=75,
            moTa='Gội đầu và massage chuyên sâu',
            category_id=c3.id
        )

        dv8 = DichVu(
            tenDV='Triệt lông tay',
            giaDV=400000,
            moTa='Triệt lông tay bằng công nghệ hiện đại',
            thoiLuongDV=45,
            category_id=c4.id
        )

        dv9 = DichVu(
            tenDV='Triệt lông chân',
            giaDV=600000,
            moTa='Triệt lông chân bằng công nghệ hiện đại',
            thoiLuongDV=60,
            category_id=c4.id
        )

        dv10 = DichVu(
            tenDV='Sơn móng gel',
            giaDV=180000,
            moTa='Sơn móng tay bằng gel bền màu',
            thoiLuongDV=45,
            category_id=c5.id
        )

        dv11 = DichVu(
            tenDV='Chăm sóc móng tay',
            giaDV=120000,
            moTa='Cắt, dũa và dưỡng móng tay',
            thoiLuongDV=30,
            category_id=c5.id
        )

        dv12 = DichVu(
            tenDV='Điều trị mụn',
            giaDV=550000,
            moTa='Điều trị mụn và phục hồi da',
            thoiLuongDV=60,
            category_id=c1.id
        )

        dv13 = DichVu(
            tenDV='Massage vai gáy',
            giaDV=220000,
            moTa='Massage giảm đau mỏi vai gáy',
            thoiLuongDV=30,
            category_id=c2.id
        )

        dv14 = DichVu(
            tenDV='Gội đầu thảo dược',
            giaDV=180000,
            moTa='Gội đầu kết hợp thảo dược tự nhiên',
            thoiLuongDV=45,
            category_id=c3.id
        )

        dv15 = DichVu(
            tenDV='Chăm sóc móng VIP',
            giaDV=350000,
            moTa='Chăm sóc móng tay và chân chuyên sâu',
            thoiLuongDV=60,
            trangThai=False,
            category_id=c5.id
        )

        db.session.add_all([
            dv1, dv2, dv3, dv4, dv5,
            dv6, dv7, dv8, dv9, dv10,
            dv11, dv12, dv13, dv14, dv15
        ])

        db.session.flush()

        # ==========================================
        # 4. QUY ĐỊNH
        # ==========================================

        quyDinh = QuyDinh(
            vat=10,
            gioiHan=5,
            giamToiDa=20,
            choGiam=True,
            quanLy_id=ql1.id
        )

        db.session.add(quyDinh)

        # ==========================================
        # 5. MÃ GIẢM GIÁ
        # ==========================================

        mg1 = MaGiamGia(
            ma='SPA10',
            tyLe=10,
            hanDung=date.today() + timedelta(days=30),
            trangThai=True
        )

        mg2 = MaGiamGia(
            ma='VIP20',
            tyLe=20,
            hanDung=date.today() + timedelta(days=60),
            trangThai=True
        )

        mg3 = MaGiamGia(
            ma='NEW5',
            tyLe=5,
            hanDung=date.today() + timedelta(days=15),
            trangThai=True
        )

        mg4 = MaGiamGia(
            ma='EXPIRED10',
            tyLe=10,
            hanDung=date.today() - timedelta(days=1),
            trangThai=True
        )

        mg5 = MaGiamGia(
            ma='STOP15',
            tyLe=15,
            hanDung=date.today() + timedelta(days=30),
            trangThai=False
        )

        db.session.add_all([mg1, mg2, mg3, mg4, mg5])

        # ==========================================
        # 6. LỊCH HẸN
        # ==========================================

        homNay = datetime.now().replace(
            hour=8, minute=0, second=0, microsecond=0
        )

        # Lịch 1: Khách đặt online, chờ xác nhận

        lh1 = LichHen(
            thoiGianBatDau=homNay + timedelta(days=1),
            thoiGianKetThuc=homNay + timedelta(days=1, minutes=45),
            trangThai=TrangThaiLichHen.CHO_XAC_NHAN,
            hinhThucDat=HinhThucDat.TRUC_TUYEN,
            khachHang_id=kh1.id
        )

        # Lịch 2: Lễ tân đã xác nhận

        lh2 = LichHen(
            thoiGianBatDau=homNay + timedelta(days=1, hours=2),
            thoiGianKetThuc=homNay + timedelta(days=1, hours=3),
            trangThai=TrangThaiLichHen.DA_XAC_NHAN,
            hinhThucDat=HinhThucDat.TRUC_TIEP,
            khachHang_id=kh2.id,
            leTan_id=lt1.id,
            kyThuatVien_id=ktv1.id
        )

        # Lịch 3: Đang thực hiện

        lh3 = LichHen(
            thoiGianBatDau=datetime.now() - timedelta(minutes=15),
            thoiGianKetThuc=datetime.now() + timedelta(minutes=30),
            trangThai=TrangThaiLichHen.DANG_THUC_HIEN,
            hinhThucDat=HinhThucDat.TRUC_TIEP,
            khachHang_id=kh3.id,
            leTan_id=lt2.id,
            kyThuatVien_id=ktv2.id
        )

        # Lịch 4: Hoàn thành và đã thanh toán

        lh4 = LichHen(
            ngayTao=homNay - timedelta(days=3),
            thoiGianBatDau=homNay - timedelta(days=2),
            thoiGianKetThuc=homNay - timedelta(days=2) + timedelta(minutes=105),
            trangThai=TrangThaiLichHen.HOAN_THANH,
            hinhThucDat=HinhThucDat.TRUC_TIEP,
            khachHang_id=kh1.id,
            leTan_id=lt1.id,
            kyThuatVien_id=ktv1.id
        )

        # Lịch 5: Đã hủy

        lh5 = LichHen(
            thoiGianBatDau=homNay + timedelta(days=2),
            thoiGianKetThuc=homNay + timedelta(days=2, minutes=90),
            trangThai=TrangThaiLichHen.TU_CHOI,
            hinhThucDat=HinhThucDat.TRUC_TUYEN,
            khachHang_id=kh2.id
        )

        # Lịch 6: Hoàn thành nhưng chưa thanh toán

        lh6 = LichHen(
            ngayTao=homNay - timedelta(days=2),
            thoiGianBatDau=homNay - timedelta(days=1),
            thoiGianKetThuc=homNay - timedelta(days=1) + timedelta(minutes=75),
            trangThai=TrangThaiLichHen.HOAN_THANH,
            hinhThucDat=HinhThucDat.TRUC_TIEP,
            khachHang_id=kh3.id,
            leTan_id=lt2.id,
            kyThuatVien_id=ktv3.id
        )

        db.session.add_all([lh1, lh2, lh3, lh4, lh5, lh6])
        db.session.flush()

        # ==========================================
        # 7. CHI TIẾT LỊCH HẸN
        # ==========================================

        ct1 = ChiTietLichHen(
            lichHen_id=lh1.id,
            dichVu_id=dv1.id,
            thoiLuong=45,
            donGiaDuKien=250000
        )

        ct2 = ChiTietLichHen(
            lichHen_id=lh2.id,
            dichVu_id=dv3.id,
            thoiLuong=60,
            donGiaDuKien=350000
        )

        ct3 = ChiTietLichHen(
            lichHen_id=lh3.id,
            dichVu_id=dv6.id,
            thoiLuong=45,
            donGiaDuKien=150000
        )

        ct4 = ChiTietLichHen(
            lichHen_id=lh4.id,
            dichVu_id=dv3.id,
            thoiLuong=60,
            donGiaDuKien=350000
        )

        ct5 = ChiTietLichHen(
            lichHen_id=lh4.id,
            dichVu_id=dv1.id,
            thoiLuong=45,
            donGiaDuKien=250000
        )

        ct6 = ChiTietLichHen(
            lichHen_id=lh5.id,
            dichVu_id=dv4.id,
            thoiLuong=90,
            donGiaDuKien=500000
        )

        ct7 = ChiTietLichHen(
            lichHen_id=lh6.id,
            dichVu_id=dv7.id,
            thoiLuong=75,
            donGiaDuKien=300000
        )

        db.session.add_all([
            ct1, ct2, ct3, ct4, ct5, ct6, ct7
        ])

        db.session.flush()

        # ==========================================
        # 8. THÔNG TIN LỊCH HẸN
        # ==========================================

        tt1 = ThongTinLichHen(
            lichHen_id=lh1.id,
            hoTen=kh1.name,
            soDienThoai=kh1.soDienThoai,
            ghiChu='Da nhạy cảm'
        )

        tt2 = ThongTinLichHen(
            lichHen_id=lh2.id,
            hoTen=kh2.name,
            soDienThoai=kh2.soDienThoai,
            ghiChu='Ưu tiên kỹ thuật viên nữ'
        )

        tt3 = ThongTinLichHen(
            lichHen_id=lh3.id,
            hoTen=kh3.name,
            soDienThoai=kh3.soDienThoai
        )

        tt4 = ThongTinLichHen(
            lichHen_id=lh4.id,
            hoTen=kh1.name,
            soDienThoai=kh1.soDienThoai
        )

        tt5 = ThongTinLichHen(
            lichHen_id=lh5.id,
            hoTen=kh2.name,
            soDienThoai=kh2.soDienThoai,
            ghiChu='Không thể đến đúng lịch'
        )

        tt6 = ThongTinLichHen(
            lichHen_id=lh6.id,
            hoTen=kh3.name,
            soDienThoai=kh3.soDienThoai
        )

        db.session.add_all([tt1, tt2, tt3, tt4, tt5, tt6])

        # ==========================================
        # 9. PHIẾU DỊCH VỤ
        # ==========================================

        pdv1 = PhieuDichVu(
            lichHen_id=lh4.id,
            kyThuatVien_id=ktv1.id,
            ngayLap=lh4.thoiGianKetThuc,
            phanHoiKH='Khách hàng hài lòng với dịch vụ'
        )

        pdv2 = PhieuDichVu(
            lichHen_id=lh6.id,
            kyThuatVien_id=ktv3.id,
            ngayLap=lh6.thoiGianKetThuc,
            phanHoiKH='Khách cảm thấy thư giãn'
        )

        db.session.add_all([pdv1, pdv2])
        db.session.flush()

        # ==========================================
        # 10. CHI TIẾT PHIẾU DỊCH VỤ
        # ==========================================

        ctp1 = ChiTietPhieuDichVu(
            phieuDichVu_id=pdv1.id,
            chiTietLichHen_id=ct4.id,
            thoiLuong=60,
            giaDV=350000,
            ghiChu='Đã massage toàn thân đúng quy trình'
        )

        ctp2 = ChiTietPhieuDichVu(
            phieuDichVu_id=pdv1.id,
            chiTietLichHen_id=ct5.id,
            thoiLuong=45,
            giaDV=250000,
            ghiChu='Da được làm sạch và dưỡng ẩm'
        )

        ctp3 = ChiTietPhieuDichVu(
            phieuDichVu_id=pdv2.id,
            chiTietLichHen_id=ct7.id,
            thoiLuong=75,
            giaDV=300000,
            ghiChu='Hoàn thành gội đầu dưỡng sinh VIP'
        )

        db.session.add_all([ctp1, ctp2, ctp3])
        db.session.flush()

        # ==========================================
        # 11. HÓA ĐƠN
        # ==========================================

        # Tổng tiền dịch vụ: 600.000
        # Giảm giá 10%:       60.000
        # VAT 10%:            54.000
        # Thanh toán:        594.000

        hd1 = HoaDon(
            lichHen_id=lh4.id,
            thuNgan_id=tn1.id,
            ngayLap=pdv1.ngayLap + timedelta(minutes=5),
            trangThai='DA_THANH_TOAN',
            tongTienDV=600000,
            tienGiam=60000,
            tienVAT=54000,
            tongTien=594000
        )

        db.session.add(hd1)
        db.session.flush()

        # ==========================================
        # 12. CHI TIẾT HÓA ĐƠN
        # ==========================================

        cthd1 = ChiTietHoaDon(
            maGiamGia_id=mg1.id,
            hoaDon_id=hd1.id,
            chiTietPhieu_id=ctp1.id,
            tenDV=dv3.tenDV,
            donGia=350000,
            tyLeGiam=10,
            tyLeVAT=10,
            tienGiam=35000,
            tienVAT=31500,
            thanhTien=346500
        )

        cthd2 = ChiTietHoaDon(
            maGiamGia_id=mg1.id,
            hoaDon_id=hd1.id,
            chiTietPhieu_id=ctp2.id,
            tenDV=dv1.tenDV,
            donGia=250000,
            tyLeGiam=10,
            tyLeVAT=10,
            tienGiam=25000,
            tienVAT=22500,
            thanhTien=247500
        )

        db.session.add_all([cthd1, cthd2])

        # ==========================================
        # LƯU TOÀN BỘ DỮ LIỆU
        # ==========================================

        db.session.commit()

        print('Tạo dữ liệu mẫu thành công!')
