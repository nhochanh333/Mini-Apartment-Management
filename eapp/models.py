from datetime import datetime

from sqlalchemy.orm import relationship

from eapp import db, app
from sqlalchemy import Enum, Column, Integer, ForeignKey, Date, Float, DateTime, BigInteger, String, Text
from enum import Enum as RoleEnum
from flask_login import UserMixin

class BaseModel(db.Model):
    __abstract__ = True
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

class UserRoleEnum(RoleEnum):
    MANAGER = 1
    STAFF = 2
    TENANT = 3


class RoomType(RoleEnum):
    STUDIO = "STUDIO"
    ONE_BEDROOM = "ONE_BEDROOM"
    TWO_BEDROOM = "TWO_BEDROOM"
    DUPLEX = "DUPLEX"
    PENTHOUSE = "PENTHOUSE"


class ApartmentStatus(RoleEnum):
    AVAILABLE = "AVAILABLE"
    RENTED = "RENTED"
    MAINTENANCE = "MAINTENANCE"
    LOOKING_FOR_ROOMMATE = "LOOKING_FOR_ROOMMATE"

class ContractStatus(RoleEnum):
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"

class PaymentStatus(RoleEnum):
    PAID = "PAID"
    UNPAID = "UNPAID"
    PARTIALLY_PAID = "PARTIALLY_PAID"



class RuleKey(RoleEnum):
    MAX_PER_ROOM = "MAX_PER_ROOM"
    PRICE_ELECTRIC = "PRICE_ELECTRIC"
    PRICE_WATER = "PRICE_WATER"
    PRICE_SERVICE = "PRICE_SERVICE"
    DEPOSIT_MONTHS = "DEPOSIT_MONTHS"


class User(BaseModel,UserMixin):
    __abstract__ = True

    # Tên bảng trong MySQL
    # __tablename__ = 'users'
    # tạo lớp trường tượng ko tạo đối tuong table

    fullname = db.Column(db.String(100), nullable=False)
    # Tên đăng nhập, không được trùng
    username = db.Column(db.String(100), nullable=False, unique=True)
    birthday = Column(Date, nullable=True)
    phone = Column(String(20), nullable=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    # Mật khẩu đã hash
    password = db.Column(db.String(255), nullable=False)
    # Vai trò: MANAGER, STAFF, TENANT
    user_role= Column(Enum(UserRoleEnum), default=UserRoleEnum.TENANT)
    avatar = db.Column(db.String(100), default='https://haycafe.vn/wp-content/uploads/2022/02/avatar-gau.jpg')

# ghi đè sẽ hiện thị full name thay vì đối tượng mặc định
    def __str__(self):
        return self.fullname

    # Manager ID 1 → MANAGER:1
    # Staff ID 1 → STAFF:1
    def get_id(self):
        return f"{self.user_role.name}:{self.id}"


class Manager(User):
    __tablename__ = 'manager'

    user_role = Column(
        Enum(UserRoleEnum),
        default=UserRoleEnum.MANAGER,
        nullable=False
    )
    def __str__(self):
        return self.fullname

class Staff(User):
    __tablename__ = 'staff'

    user_role = Column(
        Enum(UserRoleEnum),
        default=UserRoleEnum.STAFF,
        nullable=False
    )
    def __str__(self):
        return self.fullname

class Tenant(User):
    __tablename__ = 'tenant'

    user_role = Column(
        Enum(UserRoleEnum),
        default=UserRoleEnum.TENANT,
        nullable=False
    )

    def __str__(self):
        return self.fullname

class Apartment(BaseModel):
    # Tên bảng trong MySQL
    __tablename__ = 'apartments'
    # Mã căn hộ, không được trùng
    code = Column(String(20), nullable=False, unique=True)
    floor = Column(Integer, nullable=False)
    area = Column(Float, nullable=False)
    room_type = Column(Enum(RoomType), nullable=False)
    rent_price = Column(BigInteger, nullable=False)
    # Số người tối đa được phép thuê
    max_occupants = Column(Integer, nullable=False, default=4)
    status = Column(Enum(ApartmentStatus),nullable=False,default=ApartmentStatus.AVAILABLE)
    # Mô tả căn hộ
    description = Column(Text, nullable=True)
    image =Column(String(255), nullable=True)
    created_at = Column(DateTime,server_default=db.func.current_timestamp())

    def __str__(self):
        return f"{self.code} - {self.room_type.name}"

class Contract(BaseModel):
    __tablename__ = 'contracts'
    # Khóa ngoại liên kết căn hộ
    apartment_id = Column(Integer,ForeignKey('apartments.id'),nullable=False)
    # Khóa ngoại liên kết người thuê
    tenant_id = Column(Integer,ForeignKey('tenant.id'),nullable=False
    )
    # Ngày bắt đầu hợp đồng
    start_date = Column(Date, nullable=False)

    # Thời hạn thuê (tháng)
    rental_period = Column(Integer, nullable=False)
    # Ngày kết thúc hợp đồng
    end_date = db.Column(db.Date, nullable=False)
    # Tiền đặt cọc
    deposit = Column(Float, nullable=False)
    # Giá thuê tại thời điểm ký hợp đồng
    rent_price = Column(Float, nullable=False)
    # Số người ở trong căn hộ theo hợp đồng
    member_count = Column(Integer, default=1, nullable=False)
    # Trạng thái hợp đồng
    status = Column( Enum(ContractStatus),default=ContractStatus.ACTIVE,nullable=False)
# cho phép truy cập thông tin căn hộ qua đối hơp đồng
    apartment = relationship("Apartment", backref="contracts", lazy=True)
    tenant = relationship("Tenant", backref="contracts", lazy=True)

    def __str__(self):
        return f"HĐ #{self.id}: {self.tenant.fullname} - {self.apartment.code}"




class Invoice(BaseModel):
    __tablename__ = 'invoices'

    contract_id = Column(
        Integer,
        ForeignKey('contracts.id'),
        nullable=False
    )

    # Tháng lập hóa đơn, ví dụ: 12/2026
    month = Column(Date, nullable=False)
    # Các khoản tiền
    rent_fee = Column(Float, nullable=False, default=0)
    electric_usage = Column(Float, nullable=False, default=0)
    water_usage = Column(Float, nullable=False, default=0)

    electric_fee = Column(Float, nullable=False, default=0)
    water_fee = Column(Float, nullable=False, default=0)
    service_fee = Column(Float, nullable=False, default=0)

    # Tổng tiền hóa đơn
    total_amount = Column(Float, nullable=False, default=0)

    # Ngày tạo và hạn thanh toán
    created_at = Column(DateTime, default=datetime.now)
    due_date = Column(Date, nullable=True)

    status = Column(
        Enum(PaymentStatus),
        default=PaymentStatus.UNPAID,
        nullable=False
    )

    contract = relationship(
        "Contract",
        backref="invoices",
        lazy=True
    )

    def __str__(self):
        return f" Hợp đồng: {self.contract_id} - hóa đơn của tháng : {self.month}"


class Payment(BaseModel):
    __tablename__ = 'payments'
    # Hóa đơn được thanh toán
    invoice_id = Column( Integer, ForeignKey('invoices.id'),  nullable=False)
    # Số tiền thanh toán
    amount = Column(Float, nullable=False)
    # Phương thức thanh toán mặc định
    method = Column(String(30),nullable=False, default="BANK_TRANSFER")
    # Thời gian thanh toán
    paid_at = Column(DateTime, default=datetime.now)
    txn_ref=Column(String(150))
    vnp_transaction_no = Column(String(150))
    # Ghi chú
    note = Column(Text, nullable=True)

    invoice = relationship("Invoice", backref="payments", lazy=True)

    def __str__(self):
        return f"Payment #{self.id} - {self.amount}"


class VnpayTransaction(BaseModel):
    __tablename__ = 'vnpay_transactions'

    invoice_id = Column(Integer, ForeignKey('invoices.id'), nullable=False)
    txn_ref = Column(String(150), unique=True, nullable=False)
    amount = Column(BigInteger, nullable=False)
    transaction_no = Column(String(150), nullable=True)
    status = Column(String(20), default="PENDING", nullable=False)
    created_at = Column(DateTime, default=datetime.now)

    invoice = relationship(
        "Invoice",
        backref="vnpay_transactions",
        lazy=True
    )




class Rule(BaseModel):
    __tablename__ = 'rules'
    # Tên quy định
    key = Column(Enum(RuleKey),unique=True, nullable=False)
    # Giá trị của quy định
    value = db.Column(db.String(50),nullable=False)
    # Tên hiển thị trên giao diện
    name_display = db.Column(db.String(100))
    # Mô tả quy định
    description = db.Column(db.Text)
    # Thời gian cập nhật gần nhất
    last_updated = Column(DateTime, default=datetime.now)


    def __str__(self):
        return f"{self.name_display}: {self.value}"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # # băm mk:
        # import hashlib
        #
        # u=Manager(fullname='admin', username='admin', email="nhochanh333@gmail.com",
        #        password=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()), user_role=UserRoleEnum.MANAGER)
        # db.session.add(u)
        # db.session.commit()

# db.create_all(): Tạo các bảng tương ứng với những Model đã khai báo nếu bảng chưa tồntại.
