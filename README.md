# MCP SketchUp + Gemini Web & Google Flow (`gemini-arch-studio`)

**Developer:** PhuDong AI · [phudongai@gmail.com](mailto:phudongai@gmail.com)

**Repository:** [MCP_Build-model-Sketchup_Render-Google-Flow](https://github.com/minhphu1509-art/MCP_Build-model-Sketchup_Render-Google-Flow)

This repository can automatically commit and push source changes after a 30-second quiet period. Install the per-user Windows task with:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_auto_commit_task.ps1
```

The watcher only stages source and documentation files. It skips generated media, SketchUp models, virtual environments, local credentials, and logs. Commits are pushed to the configured `origin` remote using the current Git credential manager session. To remove the scheduled automation, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\uninstall_auto_commit_task.ps1
```

---

Hệ thống **MCP Server** kết nối **SketchUp Desktop** với **Gemini Web (`gemini.google.com`)** và **Google Flow (`flow.google.com`)** trực tiếp qua trình duyệt **Google Chrome đã đăng nhập của bạn** (Chrome DevTools Protocol — **KHÔNG cần `GEMINI_API_KEY`**):

- **`sketchup`** (`uvx sketchup-mcp`): Kết nối SketchUp qua cổng cục bộ `127.0.0.1:9876` để đọc mô hình, chỉnh camera và xuất ảnh thô 2D sạch.
- **`gemini-arch-studio`** (Local Python MCP Server qua `stdio` + Playwright CDP):
  - `check_browser_status`: Kiểm tra trạng thái kết nối Chrome CDP (`127.0.0.1:9222`) và các tab đang mở.
  - `list_workspace_files`: Liệt kê ảnh/video mới nhất trong `inputs/` và `outputs/`.
  - `render_arch_perspective`: Tải ảnh thô SketchUp (+ ảnh tham chiếu vật liệu tùy chọn) lên `gemini.google.com` hoặc `flow.google.com`, gửi prompt render phối cảnh và tự tải ảnh kết quả về `outputs/`.
  - `review_arch_render`: Tự thẩm định ảnh render đối chiếu ảnh thô gốc trên Gemini Web (chấm điểm 4 tiêu chí, trả về `VERDICT: PASS` hoặc `VERDICT: RETRY`).
  - `generate_arch_video`: Tạo video chuyển động camera kiến trúc từ 1 ảnh hoặc nội suy giữa 2 ảnh đầu–cuối trên Google Flow Web/Desktop và tải `.mp4` về `outputs/`. Video chỉ chạy qua Flow.

---

## Yêu cầu hệ thống
- **Windows 10 / 11** (PowerShell)
- **Google Chrome** (tài khoản Google đã đăng nhập `gemini.google.com` và/hoặc `flow.google.com`)
- **Python 3.10 trở lên** (khi cài đặt nhớ tích chọn **Add python.exe to PATH**)
- **Google Antigravity**
- **SketchUp Desktop** (nếu dùng luồng xuất ảnh trực tiếp từ SketchUp)

---

## Cài đặt nhanh trong 3 bước (Cho người dùng mới)

### Bước 1: Tải dự án & chạy trình cài đặt 1-click
```powershell
Set-Location "E:\@CODEX\MCP_Sketchup to Muse Video"
```
Nháy đúp chuột vào **`install.bat`** (hoặc chạy `powershell -ExecutionPolicy Bypass -File .\install.ps1`).

Trình cài đặt sẽ tự động:
1. Kiểm tra Python và cài `uv`/`uvx` nếu chưa có.
2. Tạo môi trường ảo `.venv` và cài `fastmcp`, `playwright`, `pillow` (không cần tải Chromium).
3. Sao lưu `%USERPROFILE%\.gemini\config\mcp_config.json` sang `.bak` và gộp 2 server `sketchup` + `gemini-arch-studio` (giữ nguyên các MCP Server khác).
4. Chạy kiểm thử tự động xác nhận giao thức MCP `stdio` hoạt động chuẩn.

### Bước 2: Mở Chrome chế độ kết nối (CDP) & đăng nhập 1 lần
Nháy đúp chuột vào **`start_chrome_debug.bat`**.
- Cửa sổ Chrome với profile riêng (`%LOCALAPPDATA%\ArchStudioChromeProfile`) sẽ tự mở 2 tab:
  - `https://gemini.google.com/app`
  - `https://flow.google.com`
- Đăng nhập tài khoản Google của bạn (chỉ cần đăng nhập lần đầu, các lần sau profile sẽ tự nhớ).

### Bước 3: Mở phần mềm điều phối (Studio Control Panel) hoặc dùng trong Antigravity
- **Mở phần mềm máy tính (1-click):** Nháy đúp chuột vào **`start_studio.bat`** để mở cửa sổ **Arch Studio Control Panel** (`http://127.0.0.1:8765`):
  - Kéo-thả ảnh nguồn vào `inputs/`, chọn ảnh **Gốc (Geometry)**, **Mẫu vật liệu (Style Ref)**, **Khung hình đầu/cuối Video**.
  - Chọn nhanh tỷ lệ khung hình, độ phân giải, phong cách, bối cảnh, ánh sáng, vật liệu và chuyển động camera.
  - Bấm **Chạy trực tiếp trên Chrome** hoặc **Copy lệnh chuẩn cho Antigravity**.
- **Dùng trong Google Antigravity:** Khởi động lại Google Antigravity (hoặc chọn **Reload MCP Servers**). Workspace đã tích hợp sẵn bộ quy tắc `.agents/rules/sketchup-to-video.md` và 11 skill chuyên môn trong `.agents/skills/`:
  - `arch-render-prompt-pro`
  - `archviz-channel-router`
  - `archviz-cinema-video-director`
  - `archviz-delivery-packager`
  - `archviz-interior-staging-expert`
  - `archviz-visual-qa-inspector`
  - `sketchup-expert-3d-modeling`
  - `sketchup-flow-multiview-render`
  - `sketchup-flow-urban-site-composite`
  - `sketchup-flow-workflow`
  - `synchronized-multiview-arch-render`

---

## Cấu trúc thư mục
```text
MCP_Sketchup to Muse Video/
├── core/
│   ├── config.py              # Cấu hình CDP URL, thư mục inputs/outputs, log stderr
│   ├── media.py               # Quản lý file & kiểm tra ảnh bằng Pillow
│   ├── browser_cdp.py         # Kết nối Chrome CDP, upload ảnh, điền prompt, tải ảnh/video
│   ├── gemini_service.py      # Render phối cảnh & thẩm định ảnh trên Gemini Web / Flow
│   └── veo_service.py         # Tạo video kiến trúc trên Google Flow Web/Desktop
├── scripts/
│   └── capture_scenes.rb      # Script Ruby xuất ảnh 1920x1080 sạch không dính trục
├── .agents/rules/
│   └── sketchup-to-video.md   # Quy tắc vận hành tự chủ cho Antigravity Agent
├── tests/
│   └── test_mcp_smoke.py      # Kiểm thử tự động giao thức MCP stdio
├── inputs/                    # Ảnh thô xuất từ SketchUp
├── outputs/                   # Ảnh phối cảnh render & video .mp4
├── server.py                  # Điểm vào MCP Server (FastMCP stdio)
├── start_chrome_debug.bat     # Mở nhanh Chrome cổng 9222 với profile riêng
├── install.ps1 / install.bat  # Bộ cài đặt tự động 1-click cho Windows
├── requirements.txt           # fastmcp, playwright, pillow
└── mcp_config.example.json    # Mẫu cấu hình tham khảo
```

---

## Kiểm thử thủ công sau khi cài đặt
```powershell
.\.venv\Scripts\python.exe tests\test_mcp_smoke.py
```
Kết quả đạt chuẩn khi in ra `[ALL TESTS PASSED]`.

## Xử lý sự cố thường gặp
- **Báo lỗi chưa kết nối được Chrome CDP (`127.0.0.1:9222`):** Hãy mở Chrome bằng **`start_chrome_debug.bat`** trước khi chạy lệnh render/video.
- **Trình duyệt yêu cầu đăng nhập hoặc xác minh:** Đăng nhập/xác minh trực tiếp trên cửa sổ Chrome đó rồi gọi lại lệnh.
- **Trùng cổng `9876` SketchUp:** Nếu máy bạn có thêm MCP SketchUp khác dùng cổng `9876` (như `sketchup-flow-render`), không gọi lệnh SketchUp đồng thời từ 2 server cùng lúc.
