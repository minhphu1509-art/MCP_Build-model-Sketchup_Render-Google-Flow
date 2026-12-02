# PhuDong AI — SketchUp + Google Flow MCP

**Nhà phát triển:** PhuDong AI · [minhphu1509@gmail.com](mailto:minhphu1509@gmail.com)
**Mã nguồn:** [MCP_Build-model-Sketchup_Render-Google-Flow](https://github.com/minhphu1509-art/MCP_Build-model-Sketchup_Render-Google-Flow)

MCP dành cho quy trình dựng và trình bày kiến trúc: SketchUp cung cấp mô hình/góc nhìn, Google Flow tạo ảnh phối cảnh và tạo video từ ảnh đã render. Máy chủ MCP chạy cục bộ trên Windows theo giao thức `stdio`, có thể được cấu hình trong Codex, Google Antigravity, Claude Code hoặc Cursor.

## Tính năng

- **Kết nối SketchUp Desktop:** server `sketchup` dùng `uvx sketchup-mcp`, kết nối cầu SketchUp cục bộ ở `127.0.0.1:9876` để thao tác mô hình, camera và xuất ảnh.
- **Plugin SketchUp có thể cài riêng:** repo cung cấp gói `dist/PhuDong-SketchUp-MCP-Bridge-1.6.0.rbz`; cài qua Extension Manager trên máy mới, sau đó bật `Extensions/Plugins → MCP Server → Start Server`.
- **Render phối cảnh kiến trúc/nội thất:** `render_arch_perspective` gửi ảnh nguồn, prompt và các ảnh tham chiếu tùy chọn đến Google Flow/Gemini Web; nhận ảnh kết quả về `outputs/`.
- **Giữ đồng bộ nhiều góc:** có thể đưa ảnh render đạt chuẩn làm tham chiếu phong cách, ảnh bối cảnh và ảnh mood ánh sáng cho các góc tiếp theo.
- **Thẩm định ảnh:** `review_arch_render` đối chiếu ảnh render với ảnh gốc và yêu cầu thiết kế, trả kết quả PASS/RETRY.
- **Tạo video bằng Flow:** `generate_arch_video` tạo video kiến trúc từ ảnh đầu, tùy chọn ảnh cuối, prompt chuyển động camera và tải MP4 về `outputs/`.
- **Điều khiển qua MCP:** `check_browser_status`, `list_workspace_files`, `get_studio_dispatch`, `complete_studio_dispatch` hỗ trợ kiểm tra trình duyệt, tìm tệp và điều phối việc từ Control Panel.
- **Arch Studio Control Panel:** giao diện cục bộ tại `http://127.0.0.1:8765` để chọn ảnh nguồn/tham chiếu, tỷ lệ, độ phân giải, bối cảnh, ánh sáng và chuyển động.
- **Bộ quy tắc và skill kiến trúc:** `.agents/rules/` và `.agents/skills/` hướng dẫn agent lập prompt, render nhiều góc, kiểm tra chất lượng và đóng gói kết quả. Mức hỗ trợ skill tùy từng ứng dụng agent.

### Các MCP tool

| Tool | Công dụng |
|---|---|
| `check_browser_status` | Kiểm tra Chrome CDP và các tab Google đang mở |
| `list_workspace_files` | Liệt kê tệp mới nhất trong `inputs/` hoặc `outputs/` |
| `render_arch_perspective` | Tạo ảnh phối cảnh từ ảnh SketchUp và prompt |
| `review_arch_render` | Kiểm tra ảnh kết quả theo ảnh gốc/yêu cầu |
| `generate_arch_video` | Tạo video từ một hoặc hai ảnh trên Google Flow |
| `get_studio_dispatch` | Lấy gói công việc được gửi từ Control Panel |
| `complete_studio_dispatch` | Trả trạng thái và đường dẫn kết quả về Control Panel |

## Luồng làm việc

1. Dựng mô hình và lưu góc camera trong SketchUp.
2. Xuất ảnh nguồn vào `inputs/` (hoặc truyền đường dẫn ảnh sẵn có).
3. Mở Chrome bằng `start_chrome_debug.bat`, đăng nhập tài khoản Google trên Flow.
4. Gọi `render_arch_perspective` với prompt và ảnh tham chiếu cần thiết.
5. Kiểm tra ảnh bằng `review_arch_render`; dùng ảnh đạt làm tham chiếu cho các góc kế tiếp.
6. Gọi `generate_arch_video` với ảnh render làm khung đầu và mô tả chuyển động.
7. Xem ảnh/video hoàn tất trong `outputs/`.

## Yêu cầu

- Windows 10/11 và PowerShell.
- Python 3.10 trở lên; cài đặt Python có tùy chọn **Add python.exe to PATH**.
- Google Chrome và tài khoản đã đăng nhập Google Flow (Gemini Web chỉ cần khi dùng các công cụ Gemini).
- SketchUp Desktop để điều khiển/xuất ảnh trực tiếp. Có thể dùng ảnh nguồn có sẵn mà không cần kết nối SketchUp.
- Cài `uv`/`uvx` để dùng server SketchUp.
- Một trong các MCP host: Codex, Antigravity, Claude Code hoặc Cursor.

> Ứng dụng kết nối Flow thông qua phiên Chrome của người dùng, không cần `GEMINI_API_KEY`. Đây là tự động hóa giao diện web; cần đăng nhập thủ công và giao diện Flow thay đổi có thể ảnh hưởng thao tác.

## Cài đặt

Xem hướng dẫn từng bước cho người mới tại **[docs/CAI_DAT_VI.md](docs/CAI_DAT_VI.md)**. Tài liệu có phần thiết lập cho cả bốn nền tảng và cách kiểm tra kết nối MCP.

Tóm tắt trên Windows:

```powershell
git clone https://github.com/minhphu1509-art/MCP_Build-model-Sketchup_Render-Google-Flow.git
Set-Location .\MCP_Build-model-Sketchup_Render-Google-Flow
```

Sau đó chạy `install.bat`, mở `start_chrome_debug.bat`, đăng nhập Flow và cấu hình hai server `sketchup` + `gemini-arch-studio` trong MCP host bạn chọn. **Không thay toàn bộ tệp cấu hình hiện có**; chỉ thêm các mục MCP này vào cấu hình sẵn có. Hướng dẫn chi tiết và các mẫu cấu hình ở tài liệu cài đặt.

Gói cài plugin SketchUp riêng nằm ở `dist/PhuDong-SketchUp-MCP-Bridge-1.6.0.rbz`. Trên máy mới, trong SketchUp mở **Extension Manager → Install Extension**, chọn file `.rbz`, khởi động lại SketchUp rồi chọn **Extensions/Plugins → MCP Server → Start Server**.

## Thư mục chính

```text
core/                 Kết nối CDP, dịch vụ render/video, xử lý media
scripts/              Script xuất cảnh SketchUp và tiện ích cài đặt
.agents/rules/        Quy tắc workflow cho agent
.agents/skills/       Skill dựng hình, render và kiểm tra kiến trúc
inputs/               Ảnh nguồn (nội dung đầu vào cục bộ không commit)
outputs/              Ảnh render/video tạo ra (không commit)
server.py             Điểm vào MCP `gemini-arch-studio` (stdio)
studio_app.py         Arch Studio Control Panel cục bộ
install.bat           Cài đặt nhanh trên Windows
mcp_config.example.json Mẫu cấu hình host MCP
```

## Tự động commit/push

Có thể cài tác vụ Windows theo tài khoản người dùng để theo dõi thay đổi mã nguồn/tài liệu, đợi 30 giây sau lần sửa cuối, rồi commit và push lên `origin`:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_auto_commit_task.ps1
```

Watcher bỏ qua ảnh/video sinh ra, mô hình SketchUp, môi trường ảo, log và thông tin bí mật. Tác vụ cần Git Credential Manager đã đăng nhập và quyền push hợp lệ. Gỡ tự động hóa bằng:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\uninstall_auto_commit_task.ps1
```
