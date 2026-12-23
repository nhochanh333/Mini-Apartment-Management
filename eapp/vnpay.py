
import hashlib
import hmac
import time
import urllib.parse

from flask import request
from eapp import app


VNPAY_TMN_CODE = app.config.get("VNPAY_TMN_CODE")
VNPAY_HASH_SECRET = app.config.get("VNPAY_HASH_SECRET")

# Khi chạy ngrok, thay localhost bằng domain ngrok của bạn.
VNPAY_RETURN_URL = "http://localhost:5000/tenant/vnpay_return"

VNPAY_PAYMENT_URL = "https://sandbox.vnpaytest.vn/paymentv2/vpcpay.html"

def get_client_ip():
    return request.headers.get(
        "X-Forwarded-For", request.remote_addr
    ).split(",")[0].strip()


# Tạo chuỗi dữ liệu dùng để ký
def get_hash_data(params):
    sorted_params = sorted(params.items())

    return "&".join(
        f"{urllib.parse.quote_plus(str(key))}="
        f"{urllib.parse.quote_plus(str(value))}"
        for key, value in sorted_params
        if value is not None and str(value) != ""
    )
# Tạo chữ ký HMAC SHA512
def create_secure_hash(params):
    hash_data = get_hash_data(params)

    return hmac.new(
        VNPAY_HASH_SECRET.encode("utf-8"),
        hash_data.encode("utf-8"),
        hashlib.sha512
    ).hexdigest()


# Tạo URL thanh toán
def build_vnpay_url(amount, txn_ref, order_info="Thanh toan hoa don"):

    if not VNPAY_TMN_CODE or not VNPAY_HASH_SECRET:
        raise ValueError("Chưa cấu hình VNPAY_TMN_CODE hoặc VNPAY_HASH_SECRET")

    # VNPay yêu cầu số tiền nhân 100
    vnpay_amount = int(round(float(amount) * 100))

    params = {
        "vnp_Version": "2.1.0",
        "vnp_Command": "pay",
        "vnp_TmnCode": VNPAY_TMN_CODE,
        "vnp_Amount": vnpay_amount,
        "vnp_CurrCode": "VND",
        "vnp_TxnRef": txn_ref,
        "vnp_OrderInfo": order_info,
        "vnp_OrderType": "other",
        "vnp_Locale": "vn",
        "vnp_ReturnUrl": VNPAY_RETURN_URL,
        "vnp_IpAddr": get_client_ip(),
        "vnp_CreateDate": time.strftime("%Y%m%d%H%M%S")
    }

    # Bước 1: Tạo chữ ký từ dữ liệu chưa URL-encode
    secure_hash = create_secure_hash(params)
    # Bước 2: URL-encode các tham số để tạo query string
    query_string = urllib.parse.urlencode(
        sorted(params.items())
    )

    return (
        VNPAY_PAYMENT_URL
        + "?"
        + query_string
        + "&vnp_SecureHash="
        + secure_hash
    )


# Kiểm tra chữ ký VNPay trả về
def verify_vnpay_signature(params):
    params = params.copy()

    secure_hash = params.pop("vnp_SecureHash", None)
    params.pop("vnp_SecureHashType", None)

    if not secure_hash or not VNPAY_HASH_SECRET:
        return False

    check_hash = create_secure_hash(params)

    return hmac.compare_digest(
        check_hash.lower(),
        secure_hash.lower()
    )