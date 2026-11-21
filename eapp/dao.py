from eapp.models import Apartment
from eapp import app

# # Lấy tất cả căn hộ # Lấy căn hộ theo ID.get(apartment_id
def load_apartments():
    return Apartment.query.order_by('id').all()

# ghi đè Tìm kiếm căn hộ theo mã, loại, trạng thái
def load_apartments(kw=None,room_type=None,status=None,page=1):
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

    # Lấy số lượng căn hộ trên một trang
    page_size = app.config['PAGE_SIZE']
    # Tính vị trí bắt đầu
    start=(page-1)*page_size
    # Lấy căn hộ theo trang
    query=query.slice(start,start +page_size)
# nếu page = 2 , page_size = 5 thì
# start = 1*5=5
# slice = 5,10 => return query.py (5,10)
    return query.all()

# Lấy danh sách loại phòng
def load_room_types():
    apartments = Apartment.query.all()
    room_types = []
    for p in apartments:
        # get loại phòng trong data kiểm tra chưa có trong room_types thì thêm vào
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

#đếm số lượng apaertments để phân page
def count_apartment():
    return Apartment.query.count()
