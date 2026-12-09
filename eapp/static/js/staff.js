
// Xác nhận trước khi xóa căn hộ
function confirmDelete(code) {
    return confirm(
        `Bạn có chắc chắn muốn xóa căn hộ ${code} không?`
    );
}
