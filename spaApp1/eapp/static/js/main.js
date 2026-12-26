// Khi quay lại bằng nút Back, lấy lại số lịch đang chờ từ máy chủ.
window.addEventListener('pageshow', function (event) {
    if (event.persisted) window.location.reload()
})
