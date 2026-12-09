import hashlib
import math
from datetime import datetime
from urllib.parse import urlencode

import flask_login
from flask import Flask, request, redirect, abort, flash
from flask import render_template
from eapp import dao, app, login

from flask_login import login_user, logout_user, login_required, current_user

from eapp.models import UserRoleEnum, RoomType, ApartmentStatus, ContractStatus, PaymentStatus, Contract


# URL trang chủ

@app.route('/')
def index():
    featured_apartments = dao.load_featured_apartments()

    return render_template(
        'index.html',
        featured_apartments=featured_apartments
    )

@app.route('/apartments')
def apartments():
    # nếu kw = kw thì lấy apartments đó , kothì sẽ lấy tất cả

    # Lấy dữ liệu từ URL
    kw = request.args.get('kw')
    room_type = request.args.get('room_type')
    status = request.args.get('status')

    # Lấy số trang từ URL
    page = request.args.get('page', 1, type=int)

    # Không cho phép page nhỏ hơn 1
    if page < 1:
        page = 1

    # Lấy count của apartments theo điều kiện tìm kiếm và lọc
    count = dao.count_apartment(kw=kw,
                                room_type=room_type,
                                status=status)

    page_size = app.config['PAGE_SIZE']

    # Tính tổng số trang
    total_pages = math.ceil(count / page_size)

    # Gọi DAO để tìm kiếm và lọc căn hộ
    apartments = dao.load_apartments(kw=kw,
                                     room_type=room_type,
                                     status=status,
                                     page=page)

    # Lấy danh sách loại phòng và trạng thái
    room_types = dao.load_room_types()
    statuses = dao.load_statuses()

    return render_template('apartments.html',
                           apartments=apartments,
                           room_types=room_types,
                           statuses=statuses,
                           page=page,
                           total_pages=total_pages,
                           kw=kw,
                           selected_room_type=room_type,
                           selected_status=status)


# count =8 ,page_size=5 => page=8/5 =1,.. ->2


@app.route('/login')
def login_view():
    return render_template('login.html')



@app.route('/login', methods=['POST'])
# xử lý login bỏ trong index ở admin
def login_process():
    username = request.form.get('username')
    password = request.form.get('password')
    u = dao.authenticate(username, password)
    if u:
        login_user(user=u)

        next = request.args.get('next')
        if next:
            return redirect(next)
        else:
            return redirect('/admin')
    err_msg = 'Sai tên đăng nhập hoặc mật khẩu!'
    return render_template('login.html', err_msg=err_msg)
    # - redirect('/admin/'): Chuyển đến trang quản trị.


@app.route('/logout')
def logout_process():
    logout_user()
    return redirect('/')


@login.user_loader
def get_user(user_id):
    return dao.get_user_by_id(user_id)


@app.route('/register')
def register_view():
    return render_template('register.html')


# B1: Nhận dữ liệu từ form
# hàm này đảm nhận việc nhận dữ liệu người dùng gửi lên,
# kiểm tra mật khẩu, lấy ảnh đại diện và gọi DAO để lưu tài khoản vào database.
# post :chỉ cho phép gửi dữ liệu bằng phương thức HTTP POST , trình duyệt post lên server( db)
@app.route('/register', methods=['POST'])
def register_process():
    password = request.form.get('password')
    confirm = request.form.get('confirm_password')
    username = request.form.get('username')
    email = request.form.get('email')

    # request.from lấy dữ liệu từ input của name trong html gán cho biến

    err_msg = ' '
    # biến chứa lỗi, inital = rỗng , then gán sau
    if not password or not confirm or password != confirm:
        err_msg = 'Mật khẩu không đúng'
    else:
        data = request.form.copy()
        # .copy : tạo 1 bản sao để chỉnh sửa
        # vì cẩn loại bỏ trường confirm trước khi cho vào dao
        del data['confirm_password']
        avatar = request.files.get('avatar')

        # Phần kết nối giữa controller(route) và dao
        try:
            dao.add_user(**data, avatar=avatar)
            return redirect('/login')
        except Exception as ex:
            err_msg = str(ex)

    return render_template('register.html', err_msg=err_msg)


@app.route('/staff')
@login_required
def staff_index():
    # Kiểm tra quyền truy cập
    if current_user.user_role != UserRoleEnum.STAFF:
        abort(403)
    return render_template(
        'staff/index.html', stats=dao.count_apartments_by_status()
    )


@app.route('/staff/apartments', methods=['GET', 'POST'])
@login_required
def staff_apartments():
    if current_user.user_role != UserRoleEnum.STAFF:
        abort(403)

    edit_apartment = None

    # THÊM / SỬA
    if request.method == 'POST':

        id = request.form.get('id')

        data = {
            'code': request.form.get('code').strip(),
            'floor': int(request.form.get('floor')),
            'area': float(request.form.get('area')),
            'room_type': RoomType[request.form.get('room_type')],
            'rent_price': int(request.form.get('rent_price')),
            'max_occupants': int(request.form.get('max_occupants')),
            'status': ApartmentStatus[request.form.get('status')],
            'description': request.form.get('description'),
            'image': request.form.get('image')
        }

        if id:
            dao.update_apartment(int(id), data)
        else:
            dao.add_apartment(data)

        return redirect('/staff/apartments')

    # LẤY CĂN HỘ CẦN SỬA
    edit_id = request.args.get('edit')

    if edit_id:
        edit_apartment = dao.get_apartment_by_id(int(edit_id))

    # XÓA CĂN HỘ
    delete_id = request.args.get('delete')

    if delete_id:
        dao.delete_apartment(int(delete_id))
        return redirect('/staff/apartments')

    # TÌM KIẾM VÀ LỌC
    kw = request.args.get('kw', '').strip()
    room_type = request.args.get('room_type', '')
    status = request.args.get('status', '')

    apartments = dao.load_all_apartments(
        kw=kw or None,
        room_type=room_type or None,
        status=status or None
    )

    return render_template(
        'staff/apartments.html',
        apartments=apartments,
        room_types=dao.load_room_types(),
        statuses=dao.load_statuses(),
        all_room_types=RoomType,
        all_statuses=ApartmentStatus,
        edit_apartment=edit_apartment,
        kw=kw,
        selected_room_type=room_type,
        selected_status=status
    )


# =========================
# QUẢN LÝ HỢP ĐỒNG - STAFF
# =========================

# Hiển thị danh sách và xử lý thêm / sửa hợp đồng
@app.route('/staff/contracts', methods=['GET', 'POST'])
@login_required
def staff_contracts():
    err_msg = request.args.get('err_msg')
    success_msg = request.args.get('success_msg')

    # 1. Kiểm tra quyền Staff
    if current_user.user_role != UserRoleEnum.STAFF:
        abort(403)

    edit_contract = None

    # 2. XỬ LÝ THÊM / SỬA HỢP ĐỒNG
    if request.method == 'POST':
        try:
            contract_id = request.form.get('id')

            # Lấy dữ liệu từ form
            data = {
                'apartment_id': int(request.form.get('apartment_id')),
                'tenant_id': int(request.form.get('tenant_id')),
                'start_date': datetime.strptime(
                    request.form.get('start_date'), '%Y-%m-%d'
                ).date(),
                'rental_period': int(request.form.get('rental_period')),
                'deposit': float(request.form.get('deposit')),
                'member_count': int(request.form.get('member_count'))
            }

            # Nếu có ID thì cập nhật
            if contract_id:
                success, message = dao.update_contract(
                    int(contract_id), data
                )
            # Không có ID thì thêm mới
            else:
                success, message = dao.add_contract(data)

            # Hiện looix
            if not success:
                return redirect('/staff/contracts?' + urlencode({
                    'err_msg': message
                }))

        except (ValueError, TypeError, KeyError):
            return redirect('/staff/contracts?' + urlencode({
                'err_msg': 'Dữ liệu hợp đồng không hợp lệ!'
            }))

        return redirect('/staff/contracts')

    # 3. LẤY HỢP ĐỒNG CẦN SỬA
    edit_id = request.args.get('edit', type=int)

    if edit_id:
        edit_contract = dao.get_contract_by_id(edit_id)

        if not edit_contract:
            abort(404)

    # 4. TÌM KIẾM VÀ LỌC HỢP ĐỒNG
    kw = request.args.get('kw', '').strip()
    status = request.args.get('status', '')

    # Chuyển chuỗi từ URL thành Enum ContractStatus
    selected_status = None

    if status and status in ContractStatus.__members__:
        selected_status = ContractStatus[status]

    contracts = dao.load_contracts(
        kw=kw or None,
        status=selected_status
    )

    # 5. LẤY DỮ LIỆU CHO FORM
    tenants = dao.load_tenants()

    apartments = dao.load_available_apartments(
        exclude_contract_id=edit_contract.id if edit_contract else None
    )

    # 6. HIỂN THỊ GIAO DIỆN
    return render_template(
        'staff/contracts.html',
        contracts=contracts,
        tenants=tenants,
        apartments=apartments,
        contract_statuses=ContractStatus,
        edit_contract=edit_contract,
        kw=kw,
        selected_status=status,
        err_msg=err_msg,
        success_msg=success_msg
    )

# cancel hợp đồng
@app.route('/staff/contracts/<int:contract_id>/cancel', methods=['POST'])
@login_required
def staff_cancel_contract(contract_id):

    if current_user.user_role != UserRoleEnum.STAFF:
        abort(403)

    contract = dao.get_contract_by_id(contract_id)

    if not contract:
        abort(404)

    if contract.status != ContractStatus.ACTIVE:
        return redirect('/staff/contracts?' + urlencode({
            'err_msg': 'Chỉ được hủy hợp đồng đang hoạt động!'
        }))

    success, message = dao.cancel_contract(contract_id)

    if not success:
        return redirect('/staff/contracts?' + urlencode({
            'err_msg': message
        }))

    return redirect('/staff/contracts?' + urlencode({
        'success_msg': 'Hủy hợp đồng thành công!'
    }))

# =========================
# QUẢN LÝ HÓA ĐƠN - STAFF
# =========================

# Hiển thị danh sách và xử lý thêm / sửa hóa đơn
@app.route('/staff/invoices', methods=['GET', 'POST'])
@login_required
def staff_invoices():
    err_msg = request.args.get('err_msg')
    success_msg = request.args.get('success_msg')

    # 1. Kiểm tra quyền Staff
    if current_user.user_role != UserRoleEnum.STAFF:
        abort(403)

    edit_invoice = None

    # 2. XỬ LÝ THÊM / SỬA HÓA ĐƠN
    if request.method == 'POST':
        try:
            invoice_id = request.form.get('id')

            data = {
                'contract_id': int(request.form.get('contract_id')),

                'month': datetime.strptime(
                    request.form.get('month'), '%Y-%m'
                ).date(),

                'electric_usage': float(
                    request.form.get('electric_usage')
                ),

                'water_usage': float(
                    request.form.get('water_usage')
                ),

                'due_date': datetime.strptime(
                    request.form.get('due_date'), '%Y-%m-%d'
                ).date() if request.form.get('due_date') else None
            }

            # Nếu có ID thì cập nhật
            if invoice_id:
                success, message = dao.update_invoice(
                    int(invoice_id), data
                )

            # Không có ID thì thêm mới
            else:
                success, message = dao.add_invoice(data)

            # Hiển thị lỗi
            if not success:
                return redirect('/staff/invoices?' + urlencode({
                    'err_msg': message
                }))

        except (ValueError, TypeError, KeyError) as e:
            return redirect('/staff/invoices?' + urlencode({
                'err_msg': 'Dữ liệu hóa đơn không hợp lệ!'
            }))

        return redirect('/staff/invoices?' + urlencode({
            'success_msg': message
        }))

    # 3. LẤY HÓA ĐƠN CẦN SỬA
    edit_id = request.args.get('edit', type=int)

    if edit_id:
        edit_invoice = dao.get_invoice_by_id(edit_id)

        if not edit_invoice:
            abort(404)

        if edit_invoice.status == PaymentStatus.PAID:
            return redirect('/staff/invoices?' + urlencode({
                'err_msg': 'Không thể sửa hóa đơn đã thanh toán!'
            }))

    # 4. TÌM KIẾM VÀ LỌC HÓA ĐƠN
    kw = request.args.get('kw', '').strip()
    status = request.args.get('status', '')

    selected_status = None

    if status and status in PaymentStatus.__members__:
        selected_status = PaymentStatus[status]

    invoices = dao.load_invoices(
        kw=kw or None,
        status=selected_status
    )

    # 5. LẤY DỮ LIỆU CHO FORM
    contracts = Contract.query.filter_by(
        status=ContractStatus.ACTIVE
    ).order_by(Contract.id.desc()).all()

    # 6. HIỂN THỊ GIAO DIỆN
    return render_template(
        'staff/invoices.html',
        invoices=invoices,
        contracts=contracts,
        payment_statuses=PaymentStatus,
        edit_invoice=edit_invoice,
        kw=kw,
        selected_status=status,
        err_msg=err_msg,
        success_msg=success_msg
    )


@app.route('/staff/payments', methods=['GET', 'POST'])
@login_required
def staff_payments():
    if current_user.user_role != UserRoleEnum.STAFF:
        abort(403)

    err_msg = request.args.get('err_msg')
    success_msg = request.args.get('success_msg')

    # Ghi nhận thanh toán
    if request.method == 'POST':
        try:
            data = {
                'invoice_id': int(request.form.get('invoice_id')),
                'amount': float(request.form.get('amount')),
                'method': request.form.get('method'),
                'note': request.form.get('note')
            }

            dao.add_payment(data)

            return redirect(
                '/staff/payments?success_msg=Ghi nhận thanh toán thành công!'
            )

        except ValueError as e:
            return redirect(
                '/staff/payments?err_msg=' + str(e)
            )

        except Exception as e:
            print(e)
            return redirect(
                '/staff/payments?err_msg=Có lỗi khi ghi nhận thanh toán!'
            )

    # Tìm kiếm
    kw = request.args.get('kw', '')
    method = request.args.get('method', '')

    payments = dao.load_payments()

    if kw:
        payments = [
            p for p in payments
            if kw.lower() in p.invoice.contract.tenant.fullname.lower()
            or kw.lower() in p.invoice.contract.apartment.code.lower()
        ]

    if method:
        payments = [
            p for p in payments if p.method == method
        ]

    unpaid_invoices = dao.load_unpaid_invoices()

    return render_template(
        'staff/payments.html',
        payments=payments,
        unpaid_invoices=unpaid_invoices,
        kw=kw,
        selected_method=method,
        err_msg=err_msg,
        success_msg=success_msg,
        dao_remaining=dao.get_remaining_amount

    )

@app.route('/tenant')
@login_required
def tenant_index():
    if current_user.user_role != UserRoleEnum.TENANT:
        abort(403)

    dashboard = dao.get_tenant_dashboard(current_user.id)
    return render_template(
        'tenant/index.html',
        **dashboard)

@app.route('/tenant/contract')
@login_required
def tenant_contract():
    if current_user.user_role != UserRoleEnum.TENANT:
        abort(403)

    # Lấy hợp đồng của người thuê hiện tại
    contracts = dao.get_tenant_contracts(current_user.id)

    return render_template('tenant/contract.html',contracts=contracts)


@app.route('/tenant/invoices')
@login_required
def tenant_invoices():
    if current_user.user_role != UserRoleEnum.TENANT:
        abort(403)
 # Lấy danh sách hóa đơn của Tenant
    data = dao.get_tenant_invoices(current_user.id)

    return render_template(
        'tenant/invoices.html',
        **data
    )


@app.route('/tenant/payments')
@login_required
def tenant_payments():
    if current_user.user_role != UserRoleEnum.TENANT:
        abort(403)
 # Lấy lịch sử thanh toán của Tenant
    data = dao.get_tenant_payment_history(current_user.id)

    return render_template(
        'tenant/payments.html',
        **data
    )



# ==PROFILE===
@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

# ===== PROFILE =====

# Cập nhật thông tin cá nhân
@app.route('/profile/update', methods=['POST'])
@login_required
def update_profile_process():
    try:
        birthday_str = request.form.get('birthday')

        birthday = (
            datetime.strptime(birthday_str, '%Y-%m-%d').date()
            if birthday_str else None
        )

        dao.update_profile(
            user=current_user,
            fullname=request.form.get('fullname', ''),
            email=request.form.get('email', ''),
            phone=request.form.get('phone', ''),
            birthday=birthday
        )

        flash('Cập nhật thông tin thành công!', 'success')

    except ValueError as ex:
        flash(str(ex), 'danger')

    except Exception as ex:
        flash('Không thể cập nhật thông tin: ' + str(ex), 'danger')

    return redirect('/profile')


# Upload ảnh đại diện
@app.route('/profile/avatar', methods=['POST'])
@login_required
def update_avatar_process():
    try:
        avatar = request.files.get('avatar')

        dao.update_avatar(current_user, avatar)

        flash('Cập nhật ảnh đại diện thành công!', 'success')

    except Exception as ex:
        flash('Không thể cập nhật ảnh: ' + str(ex), 'danger')

    return redirect('/profile')


# Đổi mật khẩu
@app.route('/profile/change-password', methods=['POST'])
@login_required
def change_password_process():
    try:
        dao.change_password(
            user=current_user,
            current_password=request.form.get('current_password', ''),
            new_password=request.form.get('new_password', ''),
            confirm_password=request.form.get('confirm_password', '')
        )

        flash('Đổi mật khẩu thành công!', 'success')

    except ValueError as ex:
        flash(str(ex), 'danger')

    except Exception as ex:
        flash('Không thể đổi mật khẩu: ' + str(ex), 'danger')

    return redirect('/profile')


if __name__ == '__main__':
    with app.app_context():
        from eapp import admin
    app.run(debug=True)
