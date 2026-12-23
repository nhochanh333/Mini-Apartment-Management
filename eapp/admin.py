import hashlib
from datetime import date, datetime

from flask_admin import Admin, expose, BaseView, AdminIndexView
from flask_admin.contrib.sqla import ModelView
from flask_admin.contrib.sqla.filters import FilterLike
from wtforms import PasswordField
from wtforms.fields.numeric import FloatField

from eapp import app, db, dao
from eapp.models import Apartment, UserRoleEnum, Contract, ContractStatus, RuleKey, PaymentStatus, Invoice, Payment, \
    Rule, Manager, Staff, Tenant
from flask_login import logout_user, current_user
from flask import redirect, request, flash


class myAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self):
        return self.render('admin/index.html', stats=dao.count_apartments_by_status())


# //controller


# Khởi tạo trang quản trị
admin = Admin(app=app, name="Mini-Apartment Management", index_view=myAdminIndexView())


class AdminModelView(ModelView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated and current_user.user_role == UserRoleEnum.MANAGER


class AuthenticatedView(BaseView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated


# Quản lý căn hộ
class ApartmentView(AdminModelView):
    # kế thừa cho những view của admin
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
    column_filters = ['code', 'floor', 'room_type', 'status', 'rent_price']
    # Cho phép chỉnh sửa trực tiếp
    column_editable_list = ['status']
    # Cho phép xuất dữ liệu
    can_export = True
    # ghi đè để có thêm giá vào create
    form_overrides = {'rent_price': FloatField, 'area': FloatField, }

    def validate_form(self, form):
        # Bỏ qua kiểm tra dữ liệu khi đây không phải form thêm/sửa
        if not hasattr(form,'max_occupants'):
            return True

        if not super().validate_form(form):
            return False

        try:
            dao.validate_apartment({
                'max_occupants': form.max_occupants.data
            }, request.args.get('id', type=int))
            return True
        except ValueError as e:
            form.max_occupants.errors.append(str(e))
            return False




class ContractView(AdminModelView):
    column_list = [
        'id',
        'apartment',
        'tenant',
        'start_date',
        'end_date',
        'rental_period',
        'rent_price',
        'deposit',
        'member_count',
        'status'
    ]
    # Tên hiển thị
    column_labels = {
        'id': 'Mã hợp đồng',
        'apartment': 'căn hộ',
        'tenant': 'người thuê',
        'start_date': 'Ngày bắt đầu',
        'end_date': 'Ngày kết thúc',
        'rental_period': 'Thời hạn thuê (tháng)',
        'rent_price': 'Giá thuê',
        'deposit': 'Tiền cọc',
        'member_count': 'Số người ở',
        'status': 'Trạng thái'
    }
    # Các trường trong form thêm/sửa
    form_columns = [
        'apartment',
        'tenant',
        'start_date',
        'rental_period',
        'deposit',
        'member_count',
        'status'

    ]
    # Bộ lọc
    column_filters = [
        FilterLike(Contract.apartment.property.mapper.class_.code, 'Code apartment'),
        FilterLike(Contract.tenant.property.mapper.class_.fullname, 'Tên người thuê'),
        'start_date',
        'status'
    ]

    # Cho phép xuất Excel/CSV tùy cấu hình hỗ trợ
    can_export = True
    # ghi đè để có thêm giá vào create
    form_overrides = {'rent_price': FloatField, 'deposit': FloatField}
    column_formatters = {
        'status': lambda view, context, model, name:
        model.status.name if hasattr(model.status, 'name')
        else ContractStatus(model.status).name
    }

# thay auto và thay đổi status
    def on_model_change(self, form, model, is_created):
        # lấy giá thuê từ căn hộ:
        model.rent_price = form.apartment.data.rent_price

        # các xử lý end_date,
        model.end_date = dao.calculate_end_date(
            model.start_date, model.rental_period
        )


        # Lấy trạng thái được chọn từ form :form.status.data

        # Chuyển về ENUM ContractStatus nếu dữ liệu là chuỗi
        # vì ko cùng kiểu dữ liệu : CANCELLED SO VỚI ENUM
        if not isinstance(form.status.data, ContractStatus):
            form.status.data = ContractStatus[
                str(form.status.data).split('.')[-1]
            ]

        print("SELECTED STATUS:", repr(form.status.data))

        # Ưu tiên trạng thái hủy do Manager lựa chọn
        if form.status.data == ContractStatus.CANCELLED:
            model.status = ContractStatus.CANCELLED
        # Các trường hợp còn lại tự động xác định trạng thái
        elif model.end_date < date.today():
            model.status = ContractStatus.EXPIRED

        else:
            model.status = ContractStatus.ACTIVE

    def validate_form(self, form):
        # Bỏ qua kiểm tra dữ liệu khi đây không phải form thêm/sửa
        # giúp ko bug khi xóa vì form xóa ko có member_count
        if not hasattr(form, 'member_count'):
            return True

        if not super().validate_form(form):
            return False
        max_per_room = dao.get_rule_value(RuleKey.MAX_PER_ROOM)
        if max_per_room is None:
            form.member_count.errors.append("Chưa cấu hình MAX_PER_ROOM!")
            return False

        if form.member_count.data <= 0:
            form.member_count.errors.append("Số người ở phải lớn hơn 0!")
            return False

        if form.member_count.data > max_per_room:
            form.member_count.errors.append(
                f"Số người ở tối đa là {max_per_room} người!"
            )
            return False

        return True

# hiện tb ko đc xóa hợp đồng vì involde
    def delete_model(self, model):
        if model.invoices:
            flash("Không thể xóa hợp đồng vì đã có hóa đơn!", "error")
            return False

        return super().delete_model(model)


class InvoiceView(AdminModelView):

    # Các cột hiển thị trong danh sách
    column_list = [
        'id',
        'contract',
        'month',
        'rent_fee',
        'electric_usage',
        'electric_fee',
        'water_usage',
        'water_fee',
        'service_fee',
        'total_amount',
        'due_date',
        'status'
    ]

    # Tên hiển thị
    column_labels = {
        'id': 'Mã hóa đơn',
        'contract': 'Hợp đồng',
        'month': 'Hóa đơn của tháng',
        'rent_fee': 'Tiền thuê',
        'electric_usage': 'Điện tiêu thụ',
        'electric_fee': 'Tiền điện',
        'water_usage': 'Nước tiêu thụ',
        'water_fee': 'Tiền nước',
        'service_fee': 'Phí dịch vụ',
        'total_amount': 'Tổng tiền',
        'due_date': 'Hạn thanh toán',
        'status': 'Trạng thái'
    }

    # Các trường hiển thị trong form thêm/sửa
    form_columns = [
        'contract',
        'month',
        'electric_usage',
        'water_usage',
        'due_date'
    ]

    # Bộ lọc
    column_filters = [
        'month',
        'status',
        'due_date'
    ]

    # Tìm kiếm
    column_searchable_list = ['month']

    # Cho phép xuất dữ liệu
    can_export = True

    form_overrides = {'electric_usage': FloatField,'water_usage': FloatField}
# ĐỊnh dạng lại
    column_formatters = {
        'month': lambda v, c, m, p:
        m.month.strftime('%m/%Y'),

        'status': lambda v, c, m, p:
        m.status.name,

        'rent_fee': lambda v, c, m, p:
        f"{m.rent_fee:,.0f} VNĐ",

        'electric_fee': lambda v, c, m, p:
        f"{m.electric_fee:,.0f} VNĐ",

        'water_fee': lambda v, c, m, p:
        f"{m.water_fee:,.0f} VNĐ",

        'service_fee': lambda v, c, m, p:
        f"{m.service_fee:,.0f} VNĐ",

        'total_amount': lambda v, c, m, p:
        f"{m.total_amount:,.0f} VNĐ"
    }

    # Không cho phép sửa trực tiếp các khoản tiền đã tính
    form_excluded_columns = [
        'rent_fee',
        'electric_fee',
        'water_fee',
        'service_fee',
        'total_amount',
        'created_at',
        'payments'
    ]

    # Kiểm tra dữ liệu trước khi thêm/sửa
    def validate_form(self, form):

        # Bỏ qua nếu không phải form tạo hóa đơn
        if not hasattr(form, 'contract'):
            return True

        if not super().validate_form(form):
            return False

        # Kiểm tra hợp đồng
        contract = form.contract.data

        if contract is None:
            form.contract.errors.append(
                "Vui lòng chọn hợp đồng!"
            )
            return False

        if contract.status != ContractStatus.ACTIVE:
            form.contract.errors.append(
                "Chỉ được tạo hóa đơn cho hợp đồng đang hoạt động!"
            )
            return False

        month = form.month.data

        if not month:
            form.month.errors.append(
                "Vui lòng chọn kỳ hóa đơn!"
            )
            return False

        # Kiểm tra số điện
        if form.electric_usage.data is None or form.electric_usage.data < 0:
            form.electric_usage.errors.append(
                "Số điện tiêu thụ không được âm!"
            )
            return False

        # Kiểm tra số nước
        if form.water_usage.data is None or form.water_usage.data < 0:
            form.water_usage.errors.append(
                "Số nước tiêu thụ không được âm!"
            )
            return False

        # Kiểm tra hóa đơn trùng
        existed = Invoice.query.filter(
            Invoice.contract_id == contract.id,
            db.extract('year', Invoice.month) == month.year,
            db.extract('month', Invoice.month) == month.month
        ).first()

        if existed:
            form.month.errors.append(
                "Hợp đồng này đã có hóa đơn trong kỳ đã chọn!"
            )
            return False

        # Kiểm tra cấu hình Rule
        required_rules = [
            RuleKey.PRICE_ELECTRIC,
            RuleKey.PRICE_WATER,
            RuleKey.PRICE_SERVICE
        ]

        for key in required_rules:
            if dao.get_rule_value(key) is None:
                form.month.errors.append(
                    f"Chưa cấu hình quy tắc {key.name}!"
                )
                return False

        return True

    def on_model_change(self, form, model, is_created):

        if not is_created:
            return

        # Lấy hợp đồng được chọn
        contract = form.contract.data

        # Gán cả relationship và khóa ngoại
        model.contract = contract
        model.contract_id = contract.id

        # Lấy đơn giá từ Rule
        electric_price = dao.get_rule_value(RuleKey.PRICE_ELECTRIC)
        water_price = dao.get_rule_value(RuleKey.PRICE_WATER)
        service_price = dao.get_rule_value(RuleKey.PRICE_SERVICE)

        # Lấy dữ liệu tiêu thụ
        model.electric_usage = form.electric_usage.data
        model.water_usage = form.water_usage.data

        # Lấy giá thuê từ hợp đồng
        model.rent_fee = contract.rent_price
        # Tính tiền điện, nước và dịch vụ
        model.electric_fee = model.electric_usage * electric_price
        model.water_fee = model.water_usage * water_price
        model.service_fee = service_price

        # Tính tổng hóa đơn
        model.total_amount = (
                model.rent_fee
                + model.electric_fee
                + model.water_fee
                + model.service_fee
        )

        # Trạng thái mặc định
        model.status = PaymentStatus.UNPAID


class PaymentView(AdminModelView):

    # Các cột hiển thị trong danh sách thanh toán
    column_list = [
        'id',
        'invoice',
        'amount',
        'method',
        'paid_at',
        'note'
    ]

    # Tên hiển thị
    column_labels = {
        'id': 'Mã thanh toán',
        'invoice': 'Hóa đơn',
        'amount': 'Số tiền thanh toán',
        'method': 'Phương thức thanh toán',
        'paid_at': 'Ngày thanh toán',
        'note': 'Ghi chú'
    }

    # Các trường khi tạo thanh toán
    form_columns = [
        'invoice',
        'amount',
        'method',
        'note'
    ]

    form_choices = {
        'method': [
            ('BANK_TRANSFER', 'Chuyển khoản'),
            ('CASH', 'Tiền mặt')
        ]
    }

    # Bộ lọc
    column_filters = [
        'method',
        'paid_at'
    ]

    # Tìm kiếm
    column_searchable_list = ['note']

    form_overrides = {'amount': FloatField}
    # Định dạng dữ liệu
    column_formatters = {
        'invoice': lambda v, c, m, p:
        f"HD #{m.invoice.id} | "
        f"{m.invoice.contract.tenant.fullname} | "
        f"Căn hộ {m.invoice.contract.apartment.code}",

        'amount': lambda v, c, m, p:
        f"{m.amount:,.0f} VNĐ",

        'method': lambda v, c, m, p:
        'Chuyển khoản'
        if m.method == 'BANK_TRANSFER'
        else 'Tiền mặt'
    }

    # Cho phép xuất dữ liệu
    can_export = True

    # Payment là lịch sử giao dịch
    # Không cho chỉnh sửa hoặc xóa giao dịch đã ghi nhận
    can_edit = False
    can_delete = False

    def validate_form(self, form):

        if not hasattr(form, 'invoice'):
            return True

        if not super().validate_form(form):
            return False

        invoice = form.invoice.data
        amount = form.amount.data

        # Kiểm tra hóa đơn
        if invoice is None:
            form.invoice.errors.append(
                "Vui lòng chọn hóa đơn!"
            )
            return False

        # Kiểm tra số tiền
        if amount is None or amount <= 0:
            form.amount.errors.append(
                "Số tiền thanh toán phải lớn hơn 0!"
            )
            return False

        # Kiểm tra số tiền còn nợ
        remaining = dao.get_remaining_amount(invoice.id)

        if remaining <= 0:
            form.amount.errors.append(
                "Hóa đơn đã được thanh toán đầy đủ!"
            )
            return False

        if amount > remaining:
            form.amount.errors.append(
                f"Số tiền thanh toán không được vượt quá "
                f"{remaining:,.0f} VNĐ!"
            )
            return False

        return True

    # Ghi nhận thanh toán thông qua DAO
    def create_model(self, form):

        try:
            data = {
                'invoice_id': form.invoice.data.id,
                'amount': form.amount.data,
                'method': form.method.data,
                'note': form.note.data
            }

            dao.add_payment(data)

            flash(
                "Ghi nhận thanh toán thành công!",
                "success"
            )

            return True

        except ValueError as e:
            flash(str(e), "error")
            return False

        except Exception as e:
            flash(
                f"Không thể ghi nhận thanh toán: {e}",
                "error"
            )
            return False

class RuleView(AdminModelView):

    # Các cột hiển thị
    column_list = [
        'id',
        'key',
        'name_display',
        'value',
        'description',
        'last_updated'
    ]

    # Tên hiển thị
    column_labels = {
        'id': 'Mã quy định',
        'key': 'Mã cấu hình',
        'name_display': 'Tên quy định',
        'value': 'Giá trị',
        'description': 'Mô tả',
        'last_updated': 'Cập nhật lần cuối'
    }

    # Không cho Manager thay đổi mã cấu hình
    # Chỉ cho phép chỉnh sửa giá trị và thông tin mô tả
    form_columns = [
        'value',
        'name_display',
        'description'
    ]

    # Không cho xóa hoặc tạo quy định tùy ý
    can_create = False
    can_delete = False

    can_export = True

    # Kiểm tra dữ liệu trước khi cập nhật
    def validate_form(self, form):

        if not hasattr(form, 'value'):
            return True

        if not super().validate_form(form):
            return False

        value = form.value.data

        if value is None or str(value).strip() == '':
            form.value.errors.append(
                "Giá trị quy định không được để trống!"
            )
            return False

        try:
            number = int(value)
        except (ValueError, TypeError):
            form.value.errors.append(
                "Giá trị quy định phải là số nguyên!"
            )
            return False

        # Lấy quy định đang được chỉnh sửa
        rule_id = request.args.get('id', type=int)
        rule = Rule.query.get(rule_id) if rule_id else None

        if rule is None:
            return True

        # Kiểm tra giới hạn theo từng loại quy định
        if rule.key == RuleKey.MAX_PER_ROOM and number <= 0:
            form.value.errors.append(
                "Số người tối đa phải lớn hơn 0!"
            )
            return False

        if rule.key == RuleKey.DEPOSIT_MONTHS and number <= 0:
            form.value.errors.append(
                "Số tháng đặt cọc phải lớn hơn 0!"
            )
            return False

        if rule.key in [
            RuleKey.PRICE_ELECTRIC,
            RuleKey.PRICE_WATER,
            RuleKey.PRICE_SERVICE
        ] and number < 0:
            form.value.errors.append(
                "Đơn giá không được nhỏ hơn 0!"
            )
            return False

        return True

    # Cập nhật thời gian chỉnh sửa
    def on_model_change(self, form, model, is_created):
        model.last_updated = datetime.now()

    # Định dạng giá trị
    column_formatters = {
        'value': lambda v, c, m, p:
            f"{int(m.value):,}"
    }

class AccountView(AdminModelView):
    # Các cột hiển thị trong danh sách
    column_list = ['id', 'fullname', 'username', 'email', 'avatar']

    # Không hiển thị mật khẩu đã mã hóa
    column_exclude_list = ['password']

    # Các trường khi thêm hoặc chỉnh sửa
    form_columns = ['fullname', 'username', 'email', 'password', 'avatar']

    # Ô nhập mật khẩu
    form_extra_fields = {
        'password': PasswordField('Mật khẩu')
    }

    column_searchable_list = ['fullname', 'username', 'email']

    can_view_details = True
    can_export = True

    column_labels = {
        'id': 'Mã tài khoản',
        'fullname': 'Họ và tên',
        'username': 'Tên đăng nhập',
        'email': 'Email',
        'avatar': 'Ảnh đại diện'
    }

    def on_model_change(self, form, model, is_created):
        password = form.password.data

        # Chỉ cập nhật mật khẩu khi người dùng nhập mật khẩu mới
        if password:
            model.password = hashlib.md5(
                password.encode('utf-8')
            ).hexdigest()

        # Khi tạo tài khoản mới, bắt buộc phải nhập mật khẩu
        elif is_created:
            raise ValueError('Vui lòng nhập mật khẩu!')

        return super().on_model_change(form, model, is_created)

class ManagerView(AccountView):
    def on_model_delete(self, model):
        # Kiểm tra số lượng Manager hiện tại
        manager_count = Manager.query.count()

        # Không cho phép xóa Manager cuối cùng
        if manager_count <= 1:
            raise ValueError(
                'Không thể xóa Manager cuối cùng của hệ thống!'
            )
    column_default_sort = ('id', True)


class StaffView(AccountView):
    column_default_sort = ('id', True)


class TenantView(AccountView):
    column_default_sort = ('id', True)

class StatsView(AuthenticatedView):
    def is_accessible(self):
        return (current_user.is_authenticated
                and current_user.user_role == UserRoleEnum.MANAGER)

    @expose('/')
    def index(self):
        # Lấy dữ liệu từ form
        kw = request.args.get('kw')
        time = request.args.get('time', 'month')
        year = request.args.get('year', type=int)

        if not year:
            year = datetime.now().year

        if time not in ['month', 'quarter']:
            time = 'month'

        # Thống kê doanh thu theo căn hộ
        revenue_apartments = dao.stats_revenue_by_apartment(
            kw=kw,
            year=year
        )

        # Thống kê doanh thu theo thời gian
        revenue_time = dao.stats_revenue_by_time(
            year=year,
            time=time
        )

        # Thống kê tình trạng căn hộ
        apartment_status = dao.stats_apartment_status()

        # Thống kê tình trạng hóa đơn
        invoice_status = dao.stats_invoice_status()

        # Tổng doanh thu và công nợ
        total_revenue = dao.stats_total_revenue(year)
        total_debt = dao.stats_total_debt()

        # Tạo đủ 12 tháng hoặc 4 quý để biểu đồ không bị thiếu
        if time == 'month':
            labels = list(range(1, 13))
        else:
            labels = list(range(1, 5))

        revenue_dict = {
            int(s[0]): float(s[1] or 0)
            for s in revenue_time
        }

        revenue_chart = [
            (label, revenue_dict.get(label, 0))
            for label in labels
        ]

        return self.render(
            'admin/stats.html',
            kw=kw,
            time=time,
            year=year,
            revenue_apartments=revenue_apartments,
            revenue_time=revenue_chart,
            apartment_status=apartment_status,
            invoice_status=invoice_status,
            total_revenue=total_revenue,
            total_debt=total_debt
        )


class LogoutView(AuthenticatedView):
    @expose('/')
    def index(self):
        logout_user()
        return redirect('/')


# redirect(): Yêu cầu trình duyệt chuyển sang một URL khác.

# Đăng ký Apartment vào Flask Admin
admin.add_view(ApartmentView(Apartment, db.session, name="Quản lý căn hộ"))
admin.add_view(ContractView(Contract, db.session, name='Quản lý hợp đồng'))
admin.add_view(InvoiceView(Invoice, db.session, name='Quản lý hóa đơn'))
admin.add_view(PaymentView(Payment, db.session, name='Quản lý thanh toán'))
admin.add_view(RuleView(Rule, db.session, name='Quản lý quy định'))
admin.add_view(StatsView( name='Thống kê - Báo cáo'))
admin.add_view(ManagerView(Manager, db.session, name='Quản lý Manager'))
admin.add_view(StaffView(Staff, db.session, name='Quản lý Staff'))
admin.add_view(TenantView(Tenant, db.session, name='Quản lý Tenant'))
admin.add_view(LogoutView(name='Đăng xuất'))
