
function payVnpay(invoiceId) {
    if (!confirm("Bạn có chắc chắn muốn thanh toán hóa đơn này không?")) {
        return;
    }

    fetch(`/tenant/invoices/${invoiceId}/pay`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-Requested-With": "XMLHttpRequest"
        }
    })
    .then(async response => {
        const contentType = response.headers.get("content-type");

        // Kiểm tra server có trả về JSON không
        if (!contentType || !contentType.includes("application/json")) {
            const html = await response.text();

            console.error("Server trả về HTML:", html);
            console.error("HTTP Status:", response.status);

            throw new Error(
                `Server không trả về JSON. HTTP ${response.status}. Kiểm tra đăng nhập, route hoặc lỗi Flask.`
            );
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Không thể tạo giao dịch!");
        }

        return data;
    })
    .then(data => {
        if (data.payUrl) {
            window.location.href = data.payUrl;
        } else {
            alert(data.message || "Không lấy được đường dẫn thanh toán!");
        }
    })
    .catch(error => {
        console.error("Lỗi thanh toán:", error);
        alert(error.message);
    });
}
