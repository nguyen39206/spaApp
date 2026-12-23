from eapp import app, db
from eapp.models import  DichVu
from decimal import Decimal


def seed_data(reset=False):
    with app.app_context():
        if reset:
            db.drop_all()
        db.create_all()

        dv1 = DichVu(
            tenDV='Massage Body',
            giaDV=Decimal('450000.00'),
            thoiLuongDV=60,
            moTa='Massage toàn thân thư giãn bằng tinh dầu thảo mộc.',
            trangThai=True,
        )
        dv2 = DichVu(
            tenDV='Massage mặt',
            giaDV=Decimal('300000.00'),
            thoiLuongDV=45,
            moTa='Chăm sóc da mặt chuyên sâu, cấp ẩm và nâng cơ nhẹ.',
            trangThai=True,
        )
        dv3 = DichVu(
            tenDV='Chăm sóc da chuyên sâu',
            giaDV=Decimal('550000.00'),
            thoiLuongDV=75,
            moTa='Làm sạch sâu, điện di vitamin C phục hồi làn da.',
            trangThai=True,
        )
        dv4 = DichVu(
            tenDV='Tắm trắng thảo dược',
            giaDV=Decimal('750000.00'),
            thoiLuongDV=90,
            moTa='Ủ dưỡng trắng an toàn từ nguyên liệu thiên nhiên.',
            trangThai=True,
        )
        dv5 = DichVu(
            tenDV='Gội đầu dưỡng sinh',
            giaDV=Decimal('200000.00'),
            thoiLuongDV=45,
            moTa='Gội đầu kết hợp bấm huyệt cổ vai gáy giảm căng thẳng.',
            trangThai=True,
        )
        dv6 = DichVu(
            tenDV='Tẩy tế bào chết toàn thân',
            giaDV=Decimal('350000.00'),
            thoiLuongDV=45,
            moTa='Làm sạch lớp da sừng bằng muối khoáng và tinh dầu thiên nhiên.',
            trangThai=True,
        )
        dv7 = DichVu(
            tenDV='Massage chân bấm huyệt',
            giaDV=Decimal('250000.00'),
            thoiLuongDV=45,
            moTa='Ngâm chân thảo dược kết hợp bấm huyệt giúp lưu thông khí huyết.',
            trangThai=True,
        )
        dv8 = DichVu(
            tenDV='Trị liệu cổ vai gáy',
            giaDV=Decimal('380000.00'),
            thoiLuongDV=50,
            moTa='Giảm đau mỏi vùng cổ vai gáy bằng kỹ thuật day ấn chuyên sâu.',
            trangThai=True,
        )
        dv9 = DichVu(
            tenDV='Xông hơi thảo mộc',
            giaDV=Decimal('180000.00'),
            thoiLuongDV=30,
            moTa='Xông hơi giải độc cơ thể bằng sả, gừng và lá thảo dược tươi.',
            trangThai=True,
        )
        dv10 = DichVu(
            tenDV='Cấp ẩm trẻ hóa da mắt',
            giaDV=Decimal('280000.00'),
            thoiLuongDV=35,
            moTa='Đắp mặt nạ collagen và massage nhẹ giảm quầng thâm, bọng mắt.',
            trangThai=True,
        )
        db.session.add_all([dv1, dv2, dv3, dv4, dv5, dv6, dv7, dv8, dv9, dv10])
        db.session.commit()

if __name__ == '__main__':
    seed_data(reset=True)