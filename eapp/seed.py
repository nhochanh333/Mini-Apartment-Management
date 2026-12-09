from eapp import app, db
from eapp.models import (
    Manager, Staff, Tenant,
    Apartment, Contract, Invoice, Rule,
    UserRoleEnum, RoomType, ApartmentStatus,
    ContractStatus, PaymentStatus, RuleKey
)
from datetime import date
import hashlib
# Mã hóa mật khẩu giống DAO hiện tại
def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()

from datetime import date

# ==========================================
# 1. DỮ LIỆU MANAGER
# ==========================================

managers = [
    {
        'fullname': 'Nguyễn Văn A',
        'username': 'manager',
        'email': 'manager@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.MANAGER,
        'birthday': date(1990, 5, 15),
        'phone': '0901234567'
    }
]


# ==========================================
# 2. DỮ LIỆU STAFF
# ==========================================

staffs = [
    {
        'fullname': 'Trần Văn B',
        'username': 'staff',
        'email': 'staff@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.STAFF,
        'birthday': date(1995, 8, 20),
        'phone': '0912345678'
    }
]


# ==========================================
# 3. DỮ LIỆU TENANT
# ==========================================


tenants = [
    {
        'fullname': 'Nguyễn Minh Anh',
        'username': 'tenant01',
        'email': 'tenant01@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.TENANT,
        'birthday': date(2000, 3, 12),
        'phone': '0931234567'
    },
    {
        'fullname': 'Trần Quốc Bảo',
        'username': 'tenant02',
        'email': 'tenant02@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.TENANT,
        'birthday': date(1999, 7, 25),
        'phone': '0942345678'
    },
    {
        'fullname': 'Lê Thị Ngọc',
        'username': 'tenant03',
        'email': 'tenant03@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.TENANT,
        'birthday': date(2001, 11, 8),
        'phone': '0953456789'
    },
    {
        'fullname': 'Phạm Hoàng Nam',
        'username': 'tenant04',
        'email': 'tenant04@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.TENANT,
        'birthday': date(1998, 2, 14),
        'phone': '0961234567'
    },
    {
        'fullname': 'Võ Thị Thanh Trúc',
        'username': 'tenant05',
        'email': 'tenant05@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.TENANT,
        'birthday': date(2002, 6, 19),
        'phone': '0972345678'
    },
    {
        'fullname': 'Đặng Minh Khang',
        'username': 'tenant06',
        'email': 'tenant06@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.TENANT,
        'birthday': date(1997, 9, 22),
        'phone': '0983456789'
    },
    {
        'fullname': 'Bùi Ngọc Hà',
        'username': 'tenant07',
        'email': 'tenant07@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.TENANT,
        'birthday': date(2000, 12, 5),
        'phone': '0904567891'
    },
    {
        'fullname': 'Đỗ Thành Đạt',
        'username': 'tenant08',
        'email': 'tenant08@gmail.com',
        'password': hash_password('123456'),
        'user_role': UserRoleEnum.TENANT,
        'birthday': date(1996, 4, 17),
        'phone': '0915678912'
    }
]

# Danh sách căn hộ mẫu
apartments = [
    {
        'code': 'A101',
        'floor': 1,
        'area': 25.0,
        'room_type': RoomType.STUDIO,
        'rent_price': 3000000,
        'max_occupants': 4,
        'status': ApartmentStatus.AVAILABLE,
        'description': 'Căn hộ Studio thiết kế hiện đại, phù hợp cho cá nhân hoặc cặp đôi.',
        'image': 'https://www.thespruce.com/thmb/LptFKOjUKOPTzzMTiVZTEWoiBvY=/1974x1316/filters:no_upscale():max_bytes(150000):strip_icc()/Boutique-hotel-Room-Studio-Apartment-Ideas-587c08153df78c17b6ab82ca.jpg'
    },
    {
        'code': 'A102',
        'floor': 1,
        'area': 40.0,
        'room_type': RoomType.ONE_BEDROOM,
        'rent_price': 4500000,
        'max_occupants': 4,
        'status': ApartmentStatus.AVAILABLE,
        'description': 'Căn hộ một phòng ngủ, không gian sinh hoạt rộng rãi và thoáng mát.',
        'image': 'https://ppmapartments.com/wp-content/uploads/2021/03/1-3.jpg'
    },
    {
        'code': 'A103',
        'floor': 1,
        'area': 45.0,
        'room_type': RoomType.ONE_BEDROOM,
        'rent_price': 5000000,
        'max_occupants': 4,
        'status': ApartmentStatus.RENTED,
        'description': 'Căn hộ một phòng ngủ với thiết kế tiện nghi.',
        'image': 'https://i1.wp.com/i.insider.com/6336f39a6427060019eed5d2?strip=all'
    },
    {
        'code': 'A201',
        'floor': 2,
        'area': 30.0,
        'room_type': RoomType.STUDIO,
        'rent_price': 3500000,
        'max_occupants': 4,
        'status': ApartmentStatus.AVAILABLE,
        'description': 'Căn hộ Studio có cửa sổ lớn, đón ánh sáng tự nhiên.',
        'image': 'https://www.decorilla.com/online-decorating/wp-content/uploads/2021/04/cozy-basement-studio-apartment-decor.jpeg'
    },
    {
        'code': 'A202',
        'floor': 2,
        'area': 50.0,
        'room_type': RoomType.TWO_BEDROOM,
        'rent_price': 6000000,
        'max_occupants': 4,
        'status': ApartmentStatus.AVAILABLE,
        'description': 'Căn hộ hai phòng ngủ, phù hợp với gia đình nhỏ.',
        'image': 'https://webbox.imgix.net/images/ajjddvrnrxdnrlfd/c9180718-c19c-4b42-b827-811ddb98215a.jpg?auto=format,compress&fit=crop&crop=entropy'
    },
    {
        'code': 'A203',
        'floor': 2,
        'area': 40.0,
        'room_type': RoomType.ONE_BEDROOM,
        'rent_price': 4800000,
        'max_occupants': 4,
        'status': ApartmentStatus.MAINTENANCE,
        'description': 'Căn hộ một phòng ngủ đang trong quá trình bảo trì.',
        'image': 'https://tse4.mm.bing.net/th/id/OIP.kEWfFqa8e8wOt-yJ_gG45AHaE8?r=0&pid=Api&h=220&P=0'
    },
    {
        'code': 'A301',
        'floor': 3,
        'area': 35.0,
        'room_type': RoomType.STUDIO,
        'rent_price': 3800000,
        'max_occupants': 4,
        'status': ApartmentStatus.AVAILABLE,
        'description': 'Căn hộ Studio ở tầng cao, không gian yên tĩnh.',
        'image': 'https://tse3.mm.bing.net/th/id/OIP.tMRg68xdStOY1Le60XCdUwHaE8?r=0&pid=Api&h=220&P=0'
    },
    {
        'code': 'A302',
        'floor': 3,
        'area': 55.0,
        'room_type': RoomType.TWO_BEDROOM,
        'rent_price': 6500000,
        'max_occupants': 4,
        'status': ApartmentStatus.AVAILABLE,
        'description': 'Căn hộ hai phòng ngủ với diện tích rộng và bố trí hợp lý.',
        'image': 'https://wilmasb.com/wp-content/uploads/2022/09/2-bedroom-apartment.jpg'
    },
    {
        'code': 'A401',
        'floor': 4,
        'area': 65.0,
        'room_type': RoomType.DUPLEX,
        'rent_price': 8500000,
        'max_occupants': 4,
        'status': ApartmentStatus.AVAILABLE,
        'description': 'Căn hộ Duplex thiết kế hai tầng, không gian sống hiện đại.',
        'image': 'https://tse2.mm.bing.net/th/id/OIP.4Pv_6hHivjdJXCrliqv8qAHaFY?r=0&pid=Api&h=220&P=0'
    },
    {
        'code': 'A402',
        'floor': 4,
        'area': 90.0,
        'room_type': RoomType.PENTHOUSE,
        'rent_price': 12000000,
        'max_occupants': 4,
        'status': ApartmentStatus.LOOKING_FOR_ROOMMATE,
        'description': 'Căn hộ Penthouse rộng rãi, phù hợp với nhóm người thuê chung.',
        'image': 'https://tse2.mm.bing.net/th/id/OIP.sTWcXYCxl4HUu7y9PhvQ3AHaEJ?r=0&pid=Api&h=220&P=0'
    }
]



# ==========================================
# 5. DỮ LIỆU CONTRACT
# ==========================================

contracts = [
    # Hợp đồng cũ - giữ nguyên
    {
        'apartment_code': 'A103',
        'tenant_username': 'tenant01',
        'start_date': date(2026, 1, 1),
        'rental_period': 12,
        'end_date': date(2026, 12, 31),
        'deposit': 5000000,
        'member_count': 1,
        'status': ContractStatus.ACTIVE
    },
    {
        'apartment_code': 'A202',
        'tenant_username': 'tenant02',
        'start_date': date(2026, 6, 1),
        'rental_period': 12,
        'end_date': date(2027, 5, 31),
        'deposit': 6000000,
        'member_count': 2,
        'status': ContractStatus.ACTIVE
    },

    # Hợp đồng mới
    {
        'apartment_code': 'A101',
        'tenant_username': 'tenant03',
        'start_date': date(2026, 2, 1),
        'rental_period': 12,
        'end_date': date(2027, 1, 31),
        'deposit': 4500000,
        'member_count': 1,
        'status': ContractStatus.ACTIVE
    },
    {
        'apartment_code': 'A102',
        'tenant_username': 'tenant04',
        'start_date': date(2026, 3, 1),
        'rental_period': 12,
        'end_date': date(2027, 2, 28),
        'deposit': 5000000,
        'member_count': 2,
        'status': ContractStatus.ACTIVE
    },
    {
        'apartment_code': 'A301',
        'tenant_username': 'tenant05',
        'start_date': date(2026, 4, 1),
        'rental_period': 12,
        'end_date': date(2027, 3, 31),
        'deposit': 5000000,
        'member_count': 1,
        'status': ContractStatus.ACTIVE
    },
    {
        'apartment_code': 'A201',
        'tenant_username': 'tenant06',
        'start_date': date(2026, 5, 1),
        'rental_period': 12,
        'end_date': date(2027, 4, 30),
        'deposit': 6000000,
        'member_count': 2,
        'status': ContractStatus.ACTIVE
    },
    {
        'apartment_code': 'A302',
        'tenant_username': 'tenant07',
        'start_date': date(2026, 7, 1),
        'rental_period': 12,
        'end_date': date(2027, 6, 30),
        'deposit': 5500000,
        'member_count': 1,
        'status': ContractStatus.ACTIVE
    },
    {
        'apartment_code': 'A401',
        'tenant_username': 'tenant08',
        'start_date': date(2026, 8, 1),
        'rental_period': 12,
        'end_date': date(2027, 7, 31),
        'deposit': 6000000,
        'member_count': 2,
        'status': ContractStatus.ACTIVE
    }
]

# ==========================================
# 6. DỮ LIỆU INVOICE
# ==========================================

invoices = [
    # Hóa đơn cũ - giữ nguyên
    {
        'contract_order': 1,
        'month': date(2026, 10, 1),
        'electric_usage': 120,
        'water_usage': 8,
        'status': PaymentStatus.UNPAID
    },
    {
        'contract_order': 1,
        'month': date(2026, 11, 1),
        'electric_usage': 135,
        'water_usage': 9,
        'status': PaymentStatus.UNPAID
    },
    {
        'contract_order': 2,
        'month': date(2026, 11, 1),
        'electric_usage': 180,
        'water_usage': 12,
        'status': PaymentStatus.UNPAID
    },

    # Hóa đơn mới
    {
        'contract_order': 3,
        'month': date(2026, 10, 1),
        'electric_usage': 110,
        'water_usage': 7,
        'status': PaymentStatus.UNPAID
    },
    {
        'contract_order': 4,
        'month': date(2026, 11, 1),
        'electric_usage': 150,
        'water_usage': 10,
        'status': PaymentStatus.UNPAID
    },
    {
        'contract_order': 5,
        'month': date(2026, 11, 1),
        'electric_usage': 125,
        'water_usage': 8,
        'status': PaymentStatus.UNPAID
    },
    {
        'contract_order': 6,
        'month': date(2026, 10, 1),
        'electric_usage': 170,
        'water_usage': 11,
        'status': PaymentStatus.UNPAID
    },
    {
        'contract_order': 7,
        'month': date(2026, 11, 1),
        'electric_usage': 140,
        'water_usage': 9,
        'status': PaymentStatus.UNPAID
    },
    {
        'contract_order': 8,
        'month': date(2026, 11, 1),
        'electric_usage': 190,
        'water_usage': 13,
        'status': PaymentStatus.UNPAID
    }
]




# ==========================================
# 7. DỮ LIỆU RULE
# ==========================================

rules = [
    {
        'key': RuleKey.MAX_PER_ROOM,
        'value': '4',
        'name_display': 'Số người tối đa mỗi căn hộ',
        'description': 'Số lượng người thuê tối đa trong một căn hộ.'
    },
    {
        'key': RuleKey.PRICE_ELECTRIC,
        'value': '3500',
        'name_display': 'Giá điện',
        'description': 'Đơn giá điện tính theo kWh.'
    },
    {
        'key': RuleKey.PRICE_WATER,
        'value': '15000',
        'name_display': 'Giá nước',
        'description': 'Đơn giá nước tính theo m3.'
    },
    {
        'key': RuleKey.PRICE_SERVICE,
        'value': '200000',
        'name_display': 'Phí dịch vụ',
        'description': 'Phí dịch vụ hàng tháng.'
    },
    {
        'key': RuleKey.DEPOSIT_MONTHS,
        'value': '1',
        'name_display': 'Số tháng tiền cọc',
        'description': 'Số tháng tiền thuê dùng để tính tiền cọc.'
    }
]


# ==========================================
# CHẠY SEED
# ==========================================

if __name__ == '__main__':
    with app.app_context():

        db.create_all()

        # ==========================================
        # 1. TẠO MANAGER
        # ==========================================
        for m in managers:
            db.session.add(Manager(**m))

        # ==========================================
        # 2. TẠO STAFF
        # ==========================================
        for s in staffs:
            db.session.add(Staff(**s))

        # ==========================================
        # 3. TẠO TENANT
        # ==========================================
        for t in tenants:
            db.session.add(Tenant(**t))

        # ==========================================
        # 4. TẠO APARTMENT
        # ==========================================
        for p in apartments:
            db.session.add(Apartment(**p))

        # Lưu các bảng cha trước
        db.session.flush()

        # ==========================================
        # 5. TẠO RULE
        # ==========================================
        for r in rules:
            db.session.add(Rule(**r))

        db.session.flush()

        # ==========================================
        # 6. TẠO CONTRACT
        # ==========================================

        contract_map = {}

        for index, c in enumerate(contracts, start=1):

            apartment = Apartment.query.filter_by(
                code=c['apartment_code']
            ).first()

            tenant = Tenant.query.filter_by(
                username=c['tenant_username']
            ).first()

            if not apartment:
                raise Exception(
                    f"Không tìm thấy căn hộ {c['apartment_code']}"
                )

            if not tenant:
                raise Exception(
                    f"Không tìm thấy người thuê {c['tenant_username']}"
                )

            contract = Contract(
                apartment=apartment,
                tenant=tenant,
                start_date=c['start_date'],
                rental_period=c['rental_period'],
                end_date=c['end_date'],
                deposit=c['deposit'],
                rent_price=apartment.rent_price,
                member_count=c['member_count'],
                status=c['status']
            )

            db.session.add(contract)

            contract_map[index] = contract

        # Lưu hợp đồng để SQLAlchemy cấp ID
        db.session.flush()

        # ==========================================
        # 7. TẠO INVOICE
        # ==========================================

        # Lấy đơn giá từ Rule
        electric_price = int(
            Rule.query.filter_by(
                key=RuleKey.PRICE_ELECTRIC
            ).first().value
        )

        water_price = int(
            Rule.query.filter_by(
                key=RuleKey.PRICE_WATER
            ).first().value
        )

        service_price = int(
            Rule.query.filter_by(
                key=RuleKey.PRICE_SERVICE
            ).first().value
        )

        for i in invoices:

            contract = contract_map.get(i['contract_order'])

            if not contract:
                raise Exception(
                    f"Không tìm thấy hợp đồng thứ {i['contract_order']}"
                )

            electric_usage = i['electric_usage']
            water_usage = i['water_usage']

            rent_fee = contract.rent_price
            electric_fee = electric_usage * electric_price
            water_fee = water_usage * water_price
            service_fee = service_price

            total_amount = (
                rent_fee
                + electric_fee
                + water_fee
                + service_fee
            )

            invoice = Invoice(
                contract=contract,
                month=i['month'],
                rent_fee=rent_fee,
                electric_usage=electric_usage,
                water_usage=water_usage,
                electric_fee=electric_fee,
                water_fee=water_fee,
                service_fee=service_fee,
                total_amount=total_amount,
                status=i['status']
            )

            db.session.add(invoice)

        # ==========================================
        # 8. COMMIT
        # ==========================================

        db.session.commit()

        print("Đã thêm dữ liệu mẫu thành công!")
        print("Số Manager:", len(managers))
        print("Số Staff:", len(staffs))
        print("Số Tenant:", len(tenants))
        print("Số Apartment:", len(apartments))
        print("Số Contract:", len(contracts))
        print("Số Invoice:", len(invoices))