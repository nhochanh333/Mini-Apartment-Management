from math import floor

from eapp import app, db
from eapp.models import Apartment


# Danh sách căn hộ mẫu
apartments= [
    {
        'code': 'A101',
        'floor': 1,
        'area': 25.0,
        'room_type': 'STUDIO',
        'rent_price': 3000000,
        'max_occupants': 4,
        'status': 'AVAILABLE',
        'description': 'Căn hộ Studio thiết kế hiện đại, phù hợp cho cá nhân hoặc cặp đôi.',
        "image" : "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea"

},
    {
        'code': 'A102',
        'floor': 1,
        'area': 40.0,
        'room_type': '1_BEDROOM',
        'rent_price': 4500000,
        'max_occupants': 4,
        'status': 'AVAILABLE',
        'description': 'Căn hộ một phòng ngủ, không gian sinh hoạt rộng rãi và thoáng mát.',
        "image" : "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea"

    },
    {
        'code': 'A103',
        'floor': 1,
        'area': 45.0,
        'room_type': '1_BEDROOM',
        'rent_price': 5000000,
        'max_occupants': 4,
        'status': 'RENTED',
        'description': 'Căn hộ một phòng ngủ với thiết kế tiện nghi.',
        "image" : "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea"
},
    {
        'code': 'A201',
        'floor': 2,
        'area': 30.0,
        'room_type': 'STUDIO',
        'rent_price': 3500000,
        'max_occupants': 4,
        'status': 'AVAILABLE',
        'description': 'Căn hộ Studio có cửa sổ lớn, đón ánh sáng tự nhiên.',
        "image" : "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea"
},
    {
        'code': 'A202',
        'floor': 2,
        'area': 50.0,
        'room_type': '2_BEDROOM',
        'rent_price': 6000000,
        'max_occupants': 4,
        'status': 'AVAILABLE',
        'description': 'Căn hộ hai phòng ngủ, phù hợp với gia đình nhỏ.',
        "image" : "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea"

},
    {
        'code': 'A203',
        'floor': 2,
        'area': 40.0,
        'room_type': '1_BEDROOM',
        'rent_price': 4800000,
        'max_occupants': 4,
        'status': 'MAINTENANCE',
        'description': 'Căn hộ một phòng ngủ đang trong quá trình bảo trì.',
        "image" : "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea"

},
    {
        'code': 'A301',
        'floor': 3,
        'area': 35.0,
        'room_type': 'STUDIO',
        'rent_price': 3800000,
        'max_occupants': 4,
        'status': 'AVAILABLE',
        'description': 'Căn hộ Studio ở tầng cao, không gian yên tĩnh.',
        "image" : "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea"

},
    {
        'code': 'A302',
        'floor': 3,
        'area': 55.0,
        'room_type': '2_BEDROOM',
        'rent_price': 6500000,
        'max_occupants': 4,
        'status': 'AVAILABLE',
        'description': 'Căn hộ hai phòng ngủ với diện tích rộng và bố trí hợp lý.',
        "image" : "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea"

}

]

if __name__ == '__main__':
    with app.app_context():

        # Tạo bảng nếu chưa tồn tại
        db.create_all()

        # Duyệt danh sách căn hộ
        for p in apartments:
            p1 = Apartment(code=p['code'],
                floor=p['floor'],
                area=p['area'],
                room_type=p['room_type'],
                rent_price=p['rent_price'],
                max_occupants=p['max_occupants'],
                status=p['status'],
                description=p['description'],
                image=p['image']
            )
            db.session.add(p1)

        # Lưu tất cả dữ liệu vào database
        db.session.commit()
