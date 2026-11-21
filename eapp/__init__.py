# khởi tạo Flask và cấu hình kết nối MySQL tại đây.
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# khởi tạo flask
app = Flask(__name__)

# Secret key dùng cho session và flash message
app.config['SECRET_KEY'] = 'adsfdakiss!@'

app.config['SQLALCHEMY_DATABASE_URI'] = ("mysql+pymysql://root:root@localhost/miniapartmentdb?charset=utf8mb4")
# theo dõi thay đổi để cảnh báo không cần thiết
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = True
app.config['PAGE_SIZE'] = 5
# Khởi tạo SQLAlchemy
db = SQLAlchemy(app)