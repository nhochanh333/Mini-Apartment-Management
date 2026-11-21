from eapp import db, app


class User(db.Model):
    # Tên bảng trong MySQL
    __tablename__ = 'users'
    # Khóa chính, tự động tăng
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    # Họ và tên
    fullname = db.Column(db.String(100), nullable=False)
    # Tên đăng nhập, không được trùng
    username = db.Column(db.String(100), nullable=False, unique=True)
    # Email, không được trùng
    email = db.Column(db.String(100), nullable=False, unique=True)
    # Mật khẩu đã hash
    password = db.Column(db.String(255), nullable=False)
    # Vai trò: MANAGER, STAFF, TENANT
    role = db.Column(db.String(20), nullable=False, default='TENANT')
    # Thời gian tạo tài khoản
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

# ghi đè sẽ hiện thị full name thay vì đối tượng mặc định
    def __str__(self):
        return self.fullname

class Apartment(db.Model):
    # Tên bảng trong MySQL
    __tablename__ = 'apartments'
    # Khóa chính
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    # Mã căn hộ, không được trùng
    code = db.Column(db.String(20), nullable=False, unique=True)
    # Tầng của căn hộ
    floor = db.Column(db.Integer, nullable=False)
    # Diện tích (m2)
    area = db.Column(db.Float, nullable=False)
    # Loại phòng: STUDIO, 1_BEDROOM, 2_BEDROOM
    room_type = db.Column(db.String(30), nullable=False)
    # Giá thuê theo tháng (VNĐ)
    rent_price = db.Column(db.BigInteger, nullable=False)
    # Số người tối đa được phép thuê
    max_occupants = db.Column(db.Integer, nullable=False, default=4)
    # Trạng thái: AVAILABLE, RENTED, MAINTENANCE
    status = db.Column(
        db.String(20),
        nullable=False,
        default='AVAILABLE'
    )
    # Mô tả căn hộ
    description = db.Column(db.Text, nullable=True)
    # Đường dẫn hình ảnh
    image = db.Column(db.String(255), nullable=True)
    # Thời gian tạo dữ liệu
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
# db.create_all(): Tạo các bảng tương ứng với những Model đã khai báo nếu bảng chưa tồntại.
