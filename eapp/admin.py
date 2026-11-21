from flask_admin import Admin, expose, BaseView
from flask_admin.contrib.sqla import ModelView
from wtforms.fields.numeric import FloatField, IntegerField

from eapp import app, db
from eapp.models import Apartment

# Khởi tạo trang quản trị
admin = Admin(app=app, name="Mini-Apartment Management")

# Quản lý căn hộ

class ApartmentView (ModelView):
        # Các cột hiển thị trong trang quản trị
        column_list = [
            'id',
            'code',
            'floor',
            'area',
            'room_type',
            'rent_price',
            'max_occupants',
            'status',
            'image'
        ]

        # Khai báo các trường hiển thị trong Create và Edit ( bỏ description cho tiện)
        form_columns = [
            'code',
            'floor',
            'area',
            'room_type',
            'rent_price',
            'max_occupants',
            'status',
            'image'
        ]

        # Lọc dữ liệu
        column_filters = ['code','floor','room_type','status','rent_price']
        # Cho phép chỉnh sửa trực tiếp
        column_editable_list = ['status']

        # Cho phép xuất dữ liệu
        can_export = True



        # ghi đè để có thêm giá vào create
        form_overrides = {
            'rent_price': FloatField,
            'area': FloatField,
        }

class StatsView (BaseView):
    @expose('/')
    def index(self):
        return self.render('admin/stats.html')
# Đăng ký Apartment vào Flask Admin
admin.add_view(ApartmentView(Apartment, db.session, name="Quản lý căn hộ"))
admin.add_view(StatsView(name='Thống kê'))