import hashlib

from eapp.models import Apartment, User, RoomType, ApartmentStatus, Manager, Staff, Tenant, Contract, ContractStatus, \
    Rule, RuleKey, Invoice, PaymentStatus, Payment, UserRoleEnum
from eapp import app,db
from sqlalchemy import func
# func : chứa hàm thống kê
from datetime import date, datetime
import calendar


import cloudinary.uploader


# # Lấy tất cả căn hộ # Lấy căn hộ theo ID.get(apartment_id
def load_apartments():
    return Apartment.query.order_by('id').all()

# ghi đè Tìm kiếm căn hộ theo mã, loại, trạng thái
def get_apartment_query(kw=None,room_type=None,status=None,page=1):
    # Lấy tất cả căn hộ
    query = Apartment.query

    if kw:
        query = query.filter(
            Apartment.code.contains(kw)
        )
    if room_type:
        query = query.filter(
            Apartment.room_type == room_type
        )
    if status:
        query = query.filter(
            Apartment.status == status
        )

    return query

# Lấy danh sách loại phòng
def load_room_types():
    apartments = Apartment.query.all()
    room_types = []
    for p in apartments:
        # get loại phòng trong data kiểm tra chưa có trong room_types thì thêm vào data
        if p.room_type not in room_types:
            room_types.append(p.room_type)
    return room_types

# Lấy danh sách trạng thái
def load_statuses():
    apartments = Apartment.query.all()
    statuses = []
    for p in apartments:
        if p.status not in statuses:
            statuses.append(p.status)
    return statuses

# Lấy danh sách căn hộ có phân trang
def load_apartments(kw=None, room_type=None, status=None, page=1):

    # Bước 1: Xây dựng truy vấn theo điều kiện
    query = get_apartment_query(kw, room_type, status)
    # Bước 2: Lấy số lượng căn hộ mỗi trang
    page_size = app.config['PAGE_SIZE']
    # Bước 3: Tính vị trí bắt đầu
    start = (page - 1) * page_size

    # Bước 4: Giới hạn dữ liệu cần lấy
    query = query.order_by(Apartment.id.asc())
    query = query.offset(start).limit(page_size)

    return query.all()

def load_all_apartments(kw=None, room_type=None, status=None):
    query = get_apartment_query(kw, room_type, status)
    return query.order_by(Apartment.id.asc()).all()

# Lấy một căn hộ theo ID
def get_apartment_by_id(apartment_id):
    return db.session.get(Apartment, apartment_id)

# Thêm căn hộ
def add_apartment(data):
    # Kiểm tra mã căn hộ đã tồn tại chưa
    existed = Apartment.query.filter_by(code=data['code']).first()
    if existed:
        raise ValueError('Mã căn hộ đã tồn tại!')

    validate_apartment(data)

    apartment = Apartment(**data)

    db.session.add(apartment)
    db.session.commit()

    return apartment

# Cập nhật căn hộ
def update_apartment(apartment_id, data):
    apartment = get_apartment_by_id(apartment_id)

    # Kiểm tra sức chứa, bao gồm số người đang thuê
    validate_apartment(data, apartment_id)

    if not apartment:
        raise ValueError('Không tìm thấy căn hộ!')

    # Kiểm tra mã căn hộ có bị trùng với căn hộ khác không
    existed = Apartment.query.filter(
        Apartment.code == data['code'],
        Apartment.id != apartment_id
    ).first()

    if existed:
        raise ValueError('Mã căn hộ đã tồn tại!')

    for key, value in data.items():
        setattr(apartment, key, value)

    db.session.commit()

    return apartment

# Xóa căn hộ
def delete_apartment(apartment_id):
    apartment = get_apartment_by_id(apartment_id)

    if not apartment:
        raise ValueError('Không tìm thấy căn hộ!')

    # Không xóa căn hộ nếu đã có hợp đồng liên kết
    if apartment.contracts:
        raise ValueError('Không thể xóa căn hộ đã có hợp đồng!')

    db.session.delete(apartment)
    db.session.commit()

# Đếm số căn hộ sau khi tìm kiếm và lọc
def count_apartment(kw=None, room_type=None, status=None):
    query = get_apartment_query(kw, room_type, status)
    return query.count()

def count_apartments_by_status():
    return (db.session.query(Apartment.status,func.count(Apartment.id).label('count'))
            .group_by(Apartment.status).all())


# add_apartment() và update_apartment() vẫn chưa kiểm tra max_occupants theo Rule.
def validate_apartment(data, apartment_id=None):
    max_per_room = get_rule_value(RuleKey.MAX_PER_ROOM)

    if max_per_room is None:
        raise ValueError("Chưa cấu hình MAX_PER_ROOM!")

    max_occupants = data['max_occupants']

    if max_occupants <= 0:
        raise ValueError("Sức chứa phải lớn hơn 0!")

    if max_occupants > max_per_room:
        raise ValueError(
            f"Sức chứa tối đa chỉ được {max_per_room} người!"
        )

    # Kiểm tra sức chứa khi cập nhật căn hộ
    if apartment_id:
        current_count = count_active_occupants(apartment_id)

        if max_occupants < current_count:
            raise ValueError(
                f"Căn hộ đang có {current_count} người thuê, "
                "không thể giảm sức chứa thấp hơn số người hiện tại!"
            )
# ===HỢP ĐỒNG===
# Lấy danh sách hợp đồng
def load_contracts(kw=None, status=None):
    query = Contract.query.join(Tenant).join(Apartment)

    # Tìm kiếm theo tên người thuê hoặc mã căn hộ
    if kw:
        query = query.filter(
            db.or_(
                Tenant.fullname.contains(kw),
                Apartment.code.contains(kw)
            )
        )

    # Lọc theo trạng thái hợp đồng
    if status:
        query = query.filter(Contract.status == status)

    return query.order_by(Contract.id.desc()).all()


# Lấy danh sách người thuê
def load_tenants():
    return Tenant.query.order_by(Tenant.fullname.asc()).all()


# Lấy danh sách căn hộ có trạng thái phù hợp
# Lấy danh sách căn hộ còn sức chứa
def load_available_apartments(exclude_contract_id=None):
    apartments = Apartment.query.filter(
        Apartment.status.in_([
            ApartmentStatus.AVAILABLE,
            ApartmentStatus.RENTED,
            ApartmentStatus.LOOKING_FOR_ROOMMATE
        ])
    ).order_by(Apartment.code.asc()).all()

    result = []

    for apartment in apartments:
        current_occupants = count_active_occupants(
            apartment.id,
            exclude_contract_id
        )

        if current_occupants < apartment.max_occupants:
            result.append(apartment)

    return result
# Lấy hợp đồng theo ID
def get_contract_by_id(id):
    return Contract.query.get(id)

# Hủy hợp đồng
def cancel_contract(id):
    contract = get_contract_by_id(id)
    try:
        contract.status = ContractStatus.CANCELLED
        db.session.commit()

        return True, "Hủy hợp đồng thành công!"

    except Exception as e:
        db.session.rollback()
        print("Lỗi hủy hợp đồng:", e)

        return False, "Không thể hủy hợp đồng!"

# Đếm tổng số người đang thuê trong một căn hộ
def count_active_occupants(apartment_id, exclude_contract_id=None):
    query = db.session.query(
        func.coalesce(func.sum(Contract.member_count), 0)
    ).filter(
        Contract.apartment_id == apartment_id,
        Contract.status == ContractStatus.ACTIVE
    )
# func.coalesce() : nếu chưa có hợp đồng nào thì =0
    # Khi sửa hợp đồng, không tính chính hợp đồng đang sửa
    if exclude_contract_id:
        query = query.filter(Contract.id != exclude_contract_id)

    return query.scalar()

# Kiểm tra số người còn có thể thuê
def check_apartment_capacity(apartment_id, member_count, exclude_contract_id=None):
    apartment = Apartment.query.get(apartment_id)

    if not apartment:
        return False, "Căn hộ không tồn tại!"

    # Lấy giới hạn người ở từ Rule
    max_per_room = get_rule_value(RuleKey.MAX_PER_ROOM)

    if max_per_room is None:
        return False, "Chưa cấu hình quy định MAX_PER_ROOM!"

    # Kiểm tra giới hạn của căn hộ
    if apartment.max_occupants > max_per_room:
        return False, (
            f"Sức chứa căn hộ không được vượt quá {max_per_room} người!"
        )

    # Kiểm tra số người trong hợp đồng
    if member_count <= 0:
        return False, "Số người ở phải lớn hơn 0!"

    if member_count > apartment.max_occupants:
        return False, (
            f"Căn hộ {apartment.code} chỉ cho phép tối đa "
            f"{apartment.max_occupants} người!"
        )

    # Đếm người đang có hợp đồng ACTIVE
    current_count = count_active_occupants(
        apartment_id,
        exclude_contract_id
    )

    new_total = current_count + member_count

    if new_total > apartment.max_occupants:
        return False, (
            f"Căn hộ {apartment.code} chỉ cho phép tối đa "
            f"{apartment.max_occupants} người. "
            f"Hiện tại có {current_count} người!"
            f"không thể thêm {member_count} người."
        )

    return True, None

# Kiểm tra hợp đồng trùng
def check_duplicate_contract(apartment_id, tenant_id, exclude_contract_id=None):
    query = Contract.query.filter(
        Contract.apartment_id == apartment_id,
        Contract.tenant_id == tenant_id,
        Contract.status == ContractStatus.ACTIVE
    )

    if exclude_contract_id:
        query = query.filter(Contract.id != exclude_contract_id)

    return query.first() is not None

# Tính ngày kết thúc hợp đồng
def calculate_end_date(start_date, rental_period):
    # Tính tổng số tháng
    total_months = start_date.month - 1 + rental_period
    # Xác định năm và tháng kết thúc
    year = start_date.year + total_months // 12
    month = total_months % 12 + 1
    # Lấy số ngày tối đa của tháng kết thúc
    last_day = calendar.monthrange(year, month)[1]

    # Giữ ngày bắt đầu, nhưng không vượt quá ngày cuối tháng
    day = min(start_date.day, last_day)

    return date(year, month, day)
# Kiểm tra dữ liệu trước khi lưu hợp đồng
def validate_contract(data, exclude_contract_id=None):

    apartment = Apartment.query.get(data['apartment_id'])

    if not apartment:
        return False, "Căn hộ không tồn tại!"

    if apartment.status == ApartmentStatus.MAINTENANCE:
        return False, "Căn hộ đang bảo trì!"

    tenant = Tenant.query.get(data['tenant_id'])

    if not tenant:
        return False, "Người thuê không tồn tại!"

    if data['rental_period'] <= 0:
        return False, "Thời hạn thuê phải lớn hơn 0!"

    if data['deposit'] < 0:
        return False, "Tiền cọc không được âm!"

    valid, message = check_apartment_capacity(
        data['apartment_id'],
        data['member_count'],
        exclude_contract_id
    )

    if not valid:
        return False, message

    if check_duplicate_contract(
        data['apartment_id'],
        data['tenant_id'],
        exclude_contract_id
    ):
        return False, "Người thuê đã có hợp đồng đang hoạt động tại căn hộ này!"

    return True, None
# Thêm hợp đồng
def add_contract(data):

    valid, message = validate_contract(data)

    if not valid:
        return False, message

    try:
        # Lấy căn hộ được chọn
        apartment = Apartment.query.get(data['apartment_id'])

        # Tự động lấy giá thuê từ Apartment
        data['rent_price'] = apartment.rent_price

        # Tự động tính ngày kết thúc
        data['end_date'] = calculate_end_date(
            data['start_date'],
            data['rental_period']
        )

        # Tự động cập nhật trạng thái
        if data['end_date'] < date.today():
            data['status'] = ContractStatus.EXPIRED
        else:
            data['status'] = ContractStatus.ACTIVE

        contract = Contract(**data)

        db.session.add(contract)
        db.session.commit()

        return True, "Thêm hợp đồng thành công!"

    except Exception as e:
        db.session.rollback()
        print("Lỗi thêm hợp đồng:", e)

        return False, "Không thể thêm hợp đồng!"
# Cập nhật hợp đồng
def update_contract(id, data):
    contract = get_contract_by_id(id)

    if not contract:
        return False, "Không tìm thấy hợp đồng!"

    if contract.status != ContractStatus.ACTIVE:
        return False, "Chỉ được cập nhật hợp đồng đang hoạt động!"

    valid, message = validate_contract(
        data,
        exclude_contract_id=id
    )

    if not valid:
        return False, message

    # Chỉ lấy giá mới khi thay đổi căn hộ
    if contract.apartment_id != data['apartment_id']:
        apartment = Apartment.query.get(data['apartment_id'])
        data['rent_price'] = apartment.rent_price
    else:
        data['rent_price'] = contract.rent_price

    # Tính lại ngày kết thúc
    data['end_date'] = calculate_end_date(
        data['start_date'],
        data['rental_period']
    )

    # Tự động cập nhật trạng thái
    if data['end_date'] < date.today():
        data['status'] = ContractStatus.EXPIRED
    else:
        data['status'] = ContractStatus.ACTIVE

    try:
        for key, value in data.items():
            setattr(contract, key, value)

        db.session.commit()

        return True, "Cập nhật hợp đồng thành công!"

    except Exception as e:
        db.session.rollback()
        print("Lỗi cập nhật hợp đồng:", e)

        return False, "Không thể cập nhật hợp đồng!"


# ===HỢP ĐỒNG==

# === INVOICE ===
def load_invoices(kw=None, status=None):
    query = Invoice.query.join(Contract).join(Tenant).join(Apartment)

    if kw:
        query = query.filter(
            (Tenant.fullname.contains(kw)) |
            (Apartment.code.contains(kw))
        )

    if status:
        query = query.filter(Invoice.status == status)

    return query.order_by(
        Invoice.id.desc()
    ).all()

# lấy một hóa đơn theo ID.
def get_invoice_by_id(invoice_id):
    return Invoice.query.get(invoice_id)


def add_invoice(data):
    contract = Contract.query.get(data['contract_id'])

    if not contract:
        raise ValueError("Không tìm thấy hợp đồng!")

    if contract.status != ContractStatus.ACTIVE:
        raise ValueError("Chỉ tạo hóa đơn cho hợp đồng đang hoạt động!")

    # Kiểm tra hóa đơn đã tồn tại
    existed = Invoice.query.filter_by(
        contract_id=contract.id,
        month=data['month']
    ).first()

    if existed:
        raise ValueError("Hóa đơn tháng này đã tồn tại!")

    # Lấy đơn giá từ Rule
    electric_price = get_rule_value(RuleKey.PRICE_ELECTRIC)
    water_price = get_rule_value(RuleKey.PRICE_WATER)
    service_price = get_rule_value(RuleKey.PRICE_SERVICE)

    if None in (electric_price, water_price, service_price):
        raise ValueError("Chưa cấu hình đầy đủ giá điện, nước và dịch vụ!")

    # Lấy chỉ số tiêu thụ
    electric_usage = data['electric_usage']
    water_usage = data['water_usage']

    if electric_usage < 0 or water_usage < 0:
        raise ValueError("Chỉ số điện, nước không được âm!")

    # Tính tiền
    rent_fee = contract.rent_price
    electric_fee = electric_usage * electric_price
    water_fee = water_usage * water_price
    service_fee = service_price

    total_amount = (
        rent_fee +
        electric_fee +
        water_fee +
        service_fee
    )

    invoice = Invoice(
        contract_id=contract.id,
        month=data['month'],
        rent_fee=rent_fee,
        electric_usage=electric_usage,
        water_usage=water_usage,
        electric_fee=electric_fee,
        water_fee=water_fee,
        service_fee=service_fee,
        total_amount=total_amount,
        due_date=data.get('due_date'),
        status=PaymentStatus.UNPAID
    )

    db.session.add(invoice)
    db.session.commit()

    return True, "Thêm hóa đơn thành công!"

# Cập nhật hóa đơn
def update_invoice(id, data):
    invoice = get_invoice_by_id(id)

    if not invoice:
        return False, "Không tìm thấy hóa đơn!"

    # Không cho sửa hóa đơn đã thanh toán
    if invoice.status == PaymentStatus.PAID:
        return False, "Không thể cập nhật hóa đơn đã thanh toán!"

    # Kiểm tra hợp đồng
    contract = Contract.query.get(data['contract_id'])

    if not contract:
        return False, "Không tìm thấy hợp đồng!"

    if contract.status != ContractStatus.ACTIVE:
        return False, "Chỉ được cập nhật hóa đơn của hợp đồng đang hoạt động!"

    # Kiểm tra hóa đơn trùng tháng
    existed = Invoice.query.filter(
        Invoice.contract_id == data['contract_id'],
        Invoice.month == data['month'],
        Invoice.id != id
    ).first()

    if existed:
        return False, "Hợp đồng này đã có hóa đơn trong tháng!"

    # Lấy đơn giá từ Rule
    electric_price = get_rule_value(RuleKey.PRICE_ELECTRIC)
    water_price = get_rule_value(RuleKey.PRICE_WATER)
    service_price = get_rule_value(RuleKey.PRICE_SERVICE)

    if None in (electric_price, water_price, service_price):
        return False, "Chưa cấu hình đầy đủ giá điện, nước và dịch vụ!"

    electric_usage = data['electric_usage']
    water_usage = data['water_usage']

    if electric_usage < 0 or water_usage < 0:
        return False, "Chỉ số điện, nước không được âm!"

    # Tính lại tiền hóa đơn
    rent_fee = contract.rent_price
    electric_fee = electric_usage * electric_price
    water_fee = water_usage * water_price
    service_fee = service_price

    total_amount = (
        rent_fee +
        electric_fee +
        water_fee +
        service_fee
    )

    try:
        invoice.contract_id = contract.id
        invoice.month = data['month']
        invoice.rent_fee = rent_fee
        invoice.electric_usage = electric_usage
        invoice.water_usage = water_usage
        invoice.electric_fee = electric_fee
        invoice.water_fee = water_fee
        invoice.service_fee = service_fee
        invoice.total_amount = total_amount
        invoice.due_date = data.get('due_date')

        # Cập nhật lại trạng thái dựa trên số tiền đã thanh toán
        update_invoice_status(invoice)

        db.session.commit()

        return True, "Cập nhật hóa đơn thành công!"

    except Exception as e:
        db.session.rollback()
        print("Lỗi cập nhật hóa đơn:", e)

        return False, "Không thể cập nhật hóa đơn!"


# Hàm tính tổng tiền đã thanh toán
# Hàm tính tổng tiền đã thanh toán
def get_paid_amount(invoice_id):
    return db.session.query(
        func.coalesce(func.sum(Payment.amount), 0)
    ).filter(
        Payment.invoice_id == invoice_id
    ).scalar()
# Hàm tính số tiền còn nợ
def get_remaining_amount(invoice_id):
    invoice = get_invoice_by_id(invoice_id)

    if not invoice:
        raise ValueError("Không tìm thấy hóa đơn!")

    paid_amount = get_paid_amount(invoice_id)

    return invoice.total_amount - paid_amount

# cập nhật trạng thái hóa đơn
def update_invoice_status(invoice):
    paid_amount = get_paid_amount(invoice.id)

    if paid_amount == 0:
        invoice.status = PaymentStatus.UNPAID

    elif paid_amount < invoice.total_amount:
        invoice.status = PaymentStatus.PARTIALLY_PAID

    else:
        invoice.status = PaymentStatus.PAID

# Hàm ghi nhận thanh toán
def add_payment(data):
    invoice = get_invoice_by_id(data['invoice_id'])

    if not invoice:
        raise ValueError("Không tìm thấy hóa đơn!")

    amount = data['amount']

    if amount <= 0:
        raise ValueError("Số tiền thanh toán phải lớn hơn 0!")

    remaining = get_remaining_amount(invoice.id)

    if remaining <= 0:
        raise ValueError("Hóa đơn đã được thanh toán đầy đủ!")

    if amount > remaining:
        raise ValueError(
            f"Số tiền thanh toán vượt quá số tiền còn nợ ({remaining:,.0f} VNĐ)!"
        )

    payment = Payment(
        invoice_id=invoice.id,
        amount=amount,
        method=data['method'],
        txn_ref=data.get('txn_ref'),
        vnp_transaction_no=data.get('vnp_transaction_no'),
        note=data.get('note')
    )

    try:
        db.session.add(payment)

        # Cập nhật trạng thái hóa đơn
        db.session.flush()
        update_invoice_status(invoice)

        db.session.commit()

        return payment

    except Exception:
        db.session.rollback()
        raise

# Hàm lấy danh sách thanh toán
def load_payments(invoice_id=None):
    query = Payment.query.join(Invoice)

    if invoice_id:
        query = query.filter(
            Payment.invoice_id == invoice_id
        )

    return query.order_by(
        Payment.paid_at.desc()
    ).all()

# lấy danh sách hóa đơn còn nợ
def load_unpaid_invoices():
    invoices = Invoice.query.filter(
        Invoice.status.in_([
            PaymentStatus.UNPAID,
            PaymentStatus.PARTIALLY_PAID
        ])
    ).join(Contract).join(Tenant).join(Apartment).all()

    return [
        invoice for invoice in invoices
        if get_remaining_amount(invoice.id) > 0
    ]

def get_payment_by_id(payment_id):
    return Payment.query.get(payment_id)

# === INVOICE ====




# ==RULE====
def get_rule_value(key):
    rule = Rule.query.filter_by(key=key).first()

    if not rule:
        return None

    return int(rule.value)

# ==RULE====



def authenticate(username,password):
    # Mã hóa mật khẩu nhập vào giống cách lưu trong database
    password=str(hashlib.md5(password.encode('utf-8')).hexdigest())
    # Danh sách các model tài khoản
    user_models = [Manager, Staff, Tenant]
    # Tìm tài khoản trong từng bảng
    for m in user_models:
        user = m.query.filter(
            m.username == username.strip(),
            m.password == password
        ).first()
        # lấy tk đầu tiên / có thì login thành công
        if user:
            return user
    return None

def get_user_by_id(user_id):
    try:
# tách role và id get: MANAGER : 1 ->role : MANAGER ,ì: 1
        role, user_id = user_id.split(':')
        user_id = int(user_id)
        user_models = {
            'MANAGER': Manager,
            'STAFF': Staff,
            'TENANT': Tenant
        }
# vì hàm kế thừa laf Manager , Staff , Tenant
        model = user_models.get(role)
        if model:
            return db.session.get(model, user_id)
    except (ValueError, AttributeError):
        return None

    return None

# B2: Xử lý mật khẩu và tạo đối tượng User
def add_user(fullname,username,email, phone, birthday,password,avatar, role=UserRoleEnum.TENANT):
    # Chọn Model theo vai trò
    user_models = {
        UserRoleEnum.MANAGER: Manager,
        UserRoleEnum.STAFF: Staff,
        UserRoleEnum.TENANT: Tenant
    }
    model = user_models.get(role)
    if not model:
        raise ValueError("Vai trò tài khoản không hợp lệ!")

    # Kiểm tra username trong cả ba bảng
    for user_model in [Manager, Staff, Tenant]:
        if user_model.query.filter_by(username=username.strip()).first():
            raise ValueError("Tên đăng nhập đã tồn tại!")

        if user_model.query.filter_by(email=email.strip()).first():
            raise ValueError("Email đã được sử dụng!")





    # Bước 1 : hash mk( mã hóa mk)
    password=str(hashlib.md5(password.encode('utf-8')).hexdigest())
    # B2: khởi tạo đối tg
    u = model(
        fullname=fullname.strip(),
        username=username.strip(),
        email=email.strip(),
        phone=phone.strip(),
        birthday=birthday,
        password=password,
        user_role=role
    )
    # B3: upload ảnh
    if avatar:
        res = cloudinary.uploader.upload(avatar)
        # hàm này res gửi file lên cloud và trả về 1 dictionary chứa inf ảnh
        # sau đó gán vào u.avatar
        u.avatar = res['secure_url']

    # Lưu user vào db
    db.session.add(u)
    db.session.commit()


    # TENANT

# ===== PROFILE =====

# Cập nhật thông tin cá nhân
def update_profile(user, fullname, email, phone, birthday):
    fullname = fullname.strip()
    email = email.strip()

    if not fullname or not email:
        raise ValueError("Họ tên và email không được để trống!")

    # Kiểm tra email có thuộc tài khoản khác không
    user_models = [Manager, Staff, Tenant]

    for model in user_models:
        query = model.query.filter_by(email=email)

        # Nếu đang kiểm tra đúng bảng của tài khoản hiện tại,
        # loại trừ chính tài khoản đó khỏi kết quả
        if model is user.__class__:
            query = query.filter(model.id != user.id)

        if query.first():
            raise ValueError("Email đã được tài khoản khác sử dụng!")

    try:
        user.fullname = fullname
        user.email = email
        user.phone = phone.strip() if phone else None
        user.birthday = birthday

        db.session.commit()
        return True

    except Exception:
        db.session.rollback()
        raise


# Cập nhật ảnh đại diện
def update_avatar(user, avatar):
    if not avatar or not avatar.filename:
        raise ValueError("Vui lòng chọn ảnh đại diện!")

    try:
        # Upload ảnh lên Cloudinary
        res = cloudinary.uploader.upload(avatar)

        # Lưu đường dẫn ảnh vào tài khoản
        user.avatar = res['secure_url']

        db.session.commit()
        return True

    except Exception:
        db.session.rollback()
        raise


# Đổi mật khẩu
def change_password(user, current_password, new_password, confirm_password):

    # Mã hóa mật khẩu hiện tại để đối chiếu database
    current_hashed = hashlib.md5(
        current_password.encode('utf-8')
    ).hexdigest()

    if user.password != current_hashed:
        raise ValueError("Mật khẩu hiện tại không chính xác!")

    if not new_password or len(new_password) < 6:
        raise ValueError("Mật khẩu mới phải có ít nhất 6 ký tự!")

    if new_password != confirm_password:
        raise ValueError("Xác nhận mật khẩu mới không khớp!")

    if current_password == new_password:
        raise ValueError("Mật khẩu mới phải khác mật khẩu hiện tại!")

    try:
        user.password = hashlib.md5(
            new_password.encode('utf-8')
        ).hexdigest()

        db.session.commit()
        return True

    except Exception:
        db.session.rollback()
        raise



def get_staff_dashboard_stats():

    total_apartments = Apartment.query.count()

    available_apartments = Apartment.query.filter_by(
        status=ApartmentStatus.AVAILABLE
    ).count()

    rented_apartments = Apartment.query.filter_by(
        status=ApartmentStatus.RENTED
    ).count()

    maintenance_apartments = Apartment.query.filter_by(
        status=ApartmentStatus.MAINTENANCE
    ).count()

    return {
        'total_apartments': total_apartments,
        'available_apartments': available_apartments,
        'rented_apartments': rented_apartments,
        'maintenance_apartments': maintenance_apartments
    }

# ====TENANT===
def get_tenant_dashboard(tenant_id):

    # 1. Lấy tất cả hợp đồng của Tenant
    contracts = get_tenant_contracts(tenant_id)

    # Nếu Tenant chưa có hợp đồng
    if not contracts:
        return {
            'contracts': [],
            'invoices': [],
            'recent_payments': [],
            'unpaid_count': 0,
            'unpaid_total': 0,
            'invoice_remaining': {}
        }

    # 2. Lấy tất cả hóa đơn thuộc các hợp đồng
    all_invoices = Invoice.query.join(
        Contract
    ).filter(
        Contract.tenant_id == tenant_id
    ).order_by(
        Invoice.month.desc()
    ).all()

    # 3. Tính tổng tiền còn nợ
    unpaid_count = 0
    unpaid_total = 0
    invoice_remaining = {}

    for invoice in all_invoices:
        remaining = get_remaining_amount(invoice.id)

        invoice_remaining[invoice.id] = remaining

        if remaining > 0:
            unpaid_count += 1
            unpaid_total += remaining

    # 4. Lấy 5 hóa đơn gần nhất
    invoices = all_invoices[:5]

    # 5. Lấy 5 giao dịch thanh toán gần nhất
    recent_payments = Payment.query.join(
        Invoice
    ).join(
        Contract
    ).filter(
        Contract.tenant_id == tenant_id
    ).order_by(
        Payment.paid_at.desc()
    ).limit(5).all()

    return {
        'contracts': contracts,
        'invoices': invoices,
        'recent_payments': recent_payments,
        'unpaid_count': unpaid_count,
        'unpaid_total': unpaid_total,
        'invoice_remaining': invoice_remaining
    }

def get_tenant_active_contract(tenant_id):
    # """
    # Lấy hợp đồng đang có hiệu lực của người thuê.
    # """

    contract = Contract.query.filter_by(
        tenant_id=tenant_id,
        status=ContractStatus.ACTIVE
    ).order_by(
        Contract.start_date.desc()
    ).first()

    return contract

# Lấy tất cả hợp đồng của một Tenant
def get_tenant_contracts(tenant_id):
    return Contract.query.filter_by(
        tenant_id=tenant_id
    ).order_by(
        Contract.start_date.desc()
    ).all()

def get_tenant_invoices(tenant_id):
    """
    Lấy tất cả hóa đơn thuộc các hợp đồng của Tenant.
    """

    invoices = Invoice.query.join(
        Contract,
        Invoice.contract_id == Contract.id
    ).filter(
        Contract.tenant_id == tenant_id
    ).order_by(
        Invoice.month.desc()
    ).all()

    # Tính số tiền còn nợ của từng hóa đơn
    invoice_remaining = {}

    for invoice in invoices:
        invoice_remaining[invoice.id] = get_remaining_amount(invoice.id)

    # Tổng số tiền còn nợ
    unpaid_total = sum(invoice_remaining.values())

    # Đếm số hóa đơn còn nợ
    unpaid_count = sum(
        1 for amount in invoice_remaining.values()
        if amount > 0
    )

    return {
        'invoices': invoices,
        'invoice_remaining': invoice_remaining,
        'unpaid_total': unpaid_total,
        'unpaid_count': unpaid_count
    }

def get_tenant_payment_history(tenant_id):
    """
    Lấy lịch sử thanh toán của Tenant.
    Chỉ lấy giao dịch thuộc các hợp đồng của Tenant hiện tại.
    """

    payments = Payment.query.join(
        Invoice,
        Payment.invoice_id == Invoice.id
    ).join(
        Contract,
        Invoice.contract_id == Contract.id
    ).filter(
        Contract.tenant_id == tenant_id
    ).order_by(
        Payment.paid_at.desc()
    ).all()

    # Tổng số tiền đã thanh toán
    total_paid = sum(
        payment.amount for payment in payments
    )

    # Số lượng giao dịch
    payment_count = len(payments)

    return {
        'payments': payments,
        'total_paid': total_paid,
        'payment_count': payment_count
    }

# Thống kê doanh thu theo căn hộ
def stats_revenue_by_apartment(kw=None, year=None):
    query = (db.session.query(
        Apartment.id,
        Apartment.code,
        func.sum(Payment.amount)
    )
    .join(Contract, Contract.apartment_id == Apartment.id)
    .join(Invoice, Invoice.contract_id == Contract.id)
    .join(Payment, Payment.invoice_id == Invoice.id))

    if kw:
        query = query.filter(Apartment.code.contains(kw))

    if year:
        query = query.filter(
            func.extract('year', Payment.paid_at) == year
        )

    return (query.group_by(Apartment.id, Apartment.code)
            .order_by(func.sum(Payment.amount).desc()).all())

# Thống kê doanh thu theo tháng hoặc quý
def stats_revenue_by_time(year=None, time='month'):
    if not year:
        year = datetime.now().year

    if time not in ['month', 'quarter']:
        time = 'month'

    return (db.session.query(
        func.extract(time, Payment.paid_at),
        func.sum(Payment.amount)
    )
    .filter(func.extract('year', Payment.paid_at) == year)
    .group_by(func.extract(time, Payment.paid_at))
    .order_by(func.extract(time, Payment.paid_at))
    .all())

# Thống kê tình trạng căn hộ
def stats_apartment_status():
    return (db.session.query(
        Apartment.status,
        func.count(Apartment.id)
    )
    .group_by(Apartment.status)
    .all())

# 4. Thống kê tình trạng hóa đơn
def stats_invoice_status():
    return (db.session.query(
        Invoice.status,
        func.count(Invoice.id)
    )
    .group_by(Invoice.status)
    .all())
# Tính tổng doanh thu
def stats_total_revenue(year=None):
    query = db.session.query(
        func.coalesce(func.sum(Payment.amount), 0)
    )

    if year:
        query = query.filter(
            func.extract('year', Payment.paid_at) == year
        )

    return query.scalar()

# 6. Tính tổng công nợ
def stats_total_debt():
    paid_query = (db.session.query(
        Payment.invoice_id,
        func.sum(Payment.amount).label('paid_amount')
    )
    .group_by(Payment.invoice_id)
    .subquery())

    return db.session.query(
        func.coalesce(
            func.sum(
                Invoice.total_amount -
                func.coalesce(paid_query.c.paid_amount, 0)
            ), 0
        )
    ).outerjoin(
        paid_query,
        Invoice.id == paid_query.c.invoice_id
    ).scalar()
# ====TENANT===

# //homepage
def load_featured_apartments():
    return Apartment.query.filter(
        Apartment.status.in_([
            ApartmentStatus.AVAILABLE,
            ApartmentStatus.LOOKING_FOR_ROOMMATE
        ])
    ).order_by(
        Apartment.id.desc()
    ).limit(3).all()
