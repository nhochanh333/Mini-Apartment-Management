# khởi tạo Flask và cấu hình kết nối MySQL tại đây.
import os
from datetime import timedelta

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import cloudinary

# khởi tạo flask
app = Flask(__name__)

# Secret key dùng cho session và flash message
app.config['SECRET_KEY'] = 'adsfdakiss!@'

app.config['SQLALCHEMY_DATABASE_URI'] = ("mysql+pymysql://root:root@localhost/miniapartmentdb?charset=utf8mb4")
# theo dõi thay đổi để cảnh báo không cần thiết
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = True
app.config['PAGE_SIZE'] = 4


# Ba thông tin này dùng để kết nối ứng dụng Flask với tài khoản Cloudinary.
cloudinary.config(
    cloud_name='ahuofdfhqokekouio',
    api_key='fahbshuddhodd',
    api_secret='fahbshukfuka1dIDHUIDHUD'
)


app.config['VNPAY_TMN_CODE'] = '53U1BXI1'
app.config['VNPAY_HASH_SECRET'] = 'CRRHCHTJDEXWOQYNTTRPOHIZGCIDYSVA'



# Khởi tạo SQLAlchemy
db = SQLAlchemy(app=app)

login = LoginManager(app=app)