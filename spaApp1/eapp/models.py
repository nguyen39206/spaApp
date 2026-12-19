from os import name

from sqlalchemy import  Column, Integer, String, DateTime, ForeignKey, Boolean,Text,Float,DECIMAL
from sqlalchemy.orm import relationship

from eapp import db,app

class DichVu(db.Model):


    maDV = Column(Integer, autoincrement=True, primary_key=True)
    tenDV = Column(String(100), nullable=False)
    giaDV = Column(DECIMAL(12, 2), nullable=False)
    thoiLuongDV = Column(Integer, nullable=False)
    moTa = Column(Text)
    trangThai = Column(Boolean, default=True, nullable=False)





    def __str__(self):
        return self.tenDV


if __name__ == '__main__':
    with app.app_context():
        # db.drop_all()
         db.create_all()

