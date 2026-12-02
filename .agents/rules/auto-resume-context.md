# Quy tắc Tự động Khôi phục Ngữ cảnh (Zero-Reanalysis Auto-Resume)

Áp dụng bắt buộc mỗi khi bắt đầu phiên làm việc mới hoặc nhận thông báo `[AUTO-RESUME 5H]` từ bộ lập lịch định kỳ:

1. **Đọc `workflow.md` đầu tiên:** Đọc `workflow.md` ở thư mục gốc workspace hiện tại. Nếu workspace có `HANDOFF.md`, dùng nó làm ghi chú trạng thái bổ sung; không tham chiếu đường dẫn cố định sang dự án khác.
2. **Không quét lại toàn bộ mã nguồn:** Tuyệt đối **không** liệt kê toàn bộ cây thư mục hay đọc lại toàn bộ `core/`, `studio_ui/`, `.agents/skills/` khi không cần thiết. Chỉ mở đúng tệp liên quan trực tiếp đến tác vụ đang thực hiện.
3. **Thực thi theo hàng đợi & kiểm thử nhanh:**
   - Kiểm tra nhanh sức khỏe server tại `http://127.0.0.1:8765/api/status` nếu cần thao tác runtime.
   - Nếu có hàng đợi trong `HANDOFF.md`, chọn tác vụ `[ ]` ưu tiên cao nhất và chỉ chạy kiểm thử khi tác vụ yêu cầu kiểm chứng.
4. **Cập nhật `HANDOFF.md` nếu workspace có tệp này:**
   - Đánh dấu `[x]` cho tác vụ đã hoàn tất & kiểm thử đạt.
   - Cập nhật lại dòng `Updated:` và ghi ngắn gọn kết quả kiểm thử / bước tiếp theo để chu kỳ 5 giờ kế tiếp tiếp nối tức thì.
5. **An toàn dữ liệu:** Không xóa ảnh/video trong `outputs/`, `sessions/`, `.gitkeep`, `PhuDongMCPRender.exe`; không tự vượt màn hình đăng nhập hoặc CAPTCHA.
