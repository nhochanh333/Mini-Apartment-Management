import math

from flask import Flask, request
from flask import render_template
from eapp import dao, app


# db và các Model của bạn đang được khởi tạo thông qua eapp. Vì vậy, nếu eapp/__init__.py
# đã tạo app rồi thì không được tạo thêm app ở đây.
# app = Flask(__name__)

# URL trang chủ
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/apartments')
def apartments():
    # nếu kw = kw thì lấy apartments đó , kothì sẽ lấy tất cả
    # Lấy dữ liệu từ URL
    kw = request.args.get('kw')
    room_type = request.args.get('room_type')
    status = request.args.get('status')

    #lấy count của apartments
    count = dao.count_apartment()
    page_size = app.config['PAGE_SIZE']

    page = int(request.args.get('page', 1))

    # Gọi DAO để tìm kiếm và lọc căn hộ
    apartments = dao.load_apartments(kw=kw,
                                     room_type=room_type,
                                     status=status,
                                     page=page )
    # Lấy danh sách loại phòng và trạng thái
    room_types = dao.load_room_types()
    statuses = dao.load_statuses()

    return render_template('apartments.html',apartments=apartments,
                           room_types=room_types,statuses=statuses,
                           page = math.ceil(count/page_size))
# count =8 ,page_size=5 => page=8/5 =1,.. ->2
@app.route('/register')
def register_view():
    return render_template('register.html')
@app.route('/login')
def login_view():
    return render_template('login.html')


if __name__ == '__main__':
    with app.app_context():
        from eapp import admin
    app.run(debug=True)
