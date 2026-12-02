# Hướng dẫn cài đặt cho người mới (Windows)

> Tài liệu này hướng dẫn cài MCP SketchUp + Google Flow trên Codex, Google Antigravity, Claude Code và Cursor. Bốn ứng dụng dùng các tệp cấu hình khác nhau nhưng đều có thể khởi chạy cùng hai MCP server cục bộ của dự án.

## 1. MCP này làm gì?

Dự án gồm hai MCP server:

- **`sketchup`**: server bên thứ ba `sketchup-mcp`, giao tiếp với SketchUp Desktop qua extension/bridge cục bộ, mặc định ở cổng `9876`.
- **`gemini-arch-studio`**: server Python trong repo, chạy qua `stdio`; kết nối Chrome đang mở bằng CDP ở cổng `9222` để thao tác Gemini/Google Flow. Google Flow được dùng để render ảnh kiến trúc và tạo video từ ảnh.

MCP host là ứng dụng AI gọi các công cụ này. Nó không thay thế SketchUp, Chrome hay tài khoản Google. Một số tính năng cần người dùng đăng nhập Flow trong Chrome trước. Kết nối web này không cần `GEMINI_API_KEY`.

## 2. Chuẩn bị máy tính

Trước khi cài, cần có:

1. **Windows 10/11** và PowerShell.
2. **Git for Windows**, nếu tải repo bằng `git clone`.
3. **Python 3.10 trở lên**. Trong bộ cài Python bật **Add python.exe to PATH**.
4. **Google Chrome** và tài khoản có quyền truy cập Google Flow.
5. **SketchUp Desktop** nếu muốn xuất ảnh/điều khiển mô hình từ SketchUp. Luồng render vẫn có thể nhận ảnh sẵn có.
6. Một MCP host đã cài: Codex, Antigravity, Claude Code hoặc Cursor.

Kiểm tra Python và Git trong PowerShell:

```powershell
python --version
git --version
```

Python phải báo phiên bản từ 3.10 trở lên. Nếu `python` không được nhận diện, cài lại Python và bật thêm vào PATH.

## 3. Tải và cài dự án

Mở PowerShell, chọn thư mục cha nơi muốn lưu repo, sau đó chạy:

```powershell
Set-Location "E:\Projects"
git clone https://github.com/minhphu1509-art/MCP_Build-model-Sketchup_Render-Google-Flow.git
Set-Location ".\MCP_Build-model-Sketchup_Render-Google-Flow"
```

Nếu repo đã được tải về, chỉ cần mở PowerShell tại thư mục gốc có `install.bat`.

Chạy bộ cài đặt:

```powershell
.\install.bat
```

Hoặc chạy trực tiếp PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

Bộ cài sẽ tạo môi trường `.venv`, cài các thư viện Python cần thiết, tìm/cài `uvx`, cập nhật cấu hình Antigravity (trừ khi dùng `-SkipConfigMerge`) và chạy kiểm tra khởi động MCP. Cấu hình Antigravity hiện có được sao lưu thành `.bak` trước khi gộp; các server khác trong tệp được giữ lại.

> Nếu chỉ cài cho Codex, Claude Code hoặc Cursor, bộ cài Antigravity vẫn dùng được để chuẩn bị môi trường Python. Có thể thêm tham số `-SkipConfigMerge` để không sửa cấu hình Antigravity:
>
> ```powershell
> powershell -ExecutionPolicy Bypass -File .\install.ps1 -SkipConfigMerge
> ```

### Mở Chrome và đăng nhập

Chạy từ thư mục repo:

```powershell
.\start_chrome_debug.bat
```

Chrome sẽ mở với profile riêng và cổng CDP `9222`. Đăng nhập Google, mở `https://flow.google.com`, và hoàn thành yêu cầu xác minh tài khoản nếu có. Profile này được lưu riêng tại `%LOCALAPPDATA%\ArchStudioChromeProfile`.

### Cài plugin SketchUp từ gói RBZ

Repo đóng gói sẵn plugin cài được trên máy mới tại:

```text
dist\PhuDong-SketchUp-MCP-Bridge-1.6.0.rbz
```

Trên máy mới, mở SketchUp Desktop rồi làm theo các bước:

1. Mở **Extension Manager** (thường ở **Window → Extension Manager**; một số phiên bản đặt dưới menu **Extensions**).
2. Chọn **Install Extension**, chọn file `.rbz` trong thư mục dự án.
3. Xác nhận cảnh báo extension nếu SketchUp hỏi, sau đó khởi động lại SketchUp.
4. Mở **Extensions/Plugins → MCP Server → Start Server**. Plugin mở cầu TCP chỉ trên `127.0.0.1:9876`.
5. Kiểm tra MCP `sketchup` đã được cấu hình và gọi tool kiểm tra trạng thái.

Nếu cần đóng gói lại từ mã nguồn, chạy:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\package_sketchup_extension.ps1
```

`install.bat` cũng tự tạo lại file `.rbz`. Có thể cài bản plugin này trên từng máy SketchUp; MCP server `uvx sketchup-mcp` vẫn cần được khai báo riêng trong ứng dụng AI. Nếu chỉ render từ ảnh đã có, có thể bỏ qua plugin và server `sketchup`.

> Plugin này là extension third-party dựa trên mã nguồn upstream `mhyrr/sketchup-mcp`; xem ghi chú và license kèm theo trong `sketchup_extension/THIRD_PARTY_NOTICES.md`. Extension cung cấp tool `eval_ruby`, có thể chạy Ruby trong SketchUp; chỉ bật cầu cục bộ và dùng MCP client mà bạn tin cậy.

## 4. Lấy đúng đường dẫn máy của bạn

Các ví dụ bên dưới cần thay `C:/DUONG_DAN/REPO` bằng thư mục repo thật. Đường dẫn mẫu của dự án trong máy nhà phát triển là:

```text
E:/@CODEX/MCP_Sketchup to Muse Video
```

Lệnh lấy đường dẫn Python và `uvx` hiện có:

```powershell
(Resolve-Path .).Path
(Resolve-Path .\.venv\Scripts\python.exe).Path
(Get-Command uvx).Source
```

Giữ nguyên khoảng trắng trong đường dẫn. Trong JSON dùng dấu `/` hoặc escape `\`; trong TOML dùng dấu `/`.

## 5. Cấu hình cho Codex

Codex đọc MCP server từ `~/.codex/config.toml` (cấu hình người dùng) hoặc cấu hình dự án `.codex/config.toml`. Mở tệp cấu hình, giữ nguyên nội dung khác và thêm các mục dưới đây. Thay `C:/DUONG_DAN/REPO` và đường dẫn `uvx.exe`.

```toml
[mcp_servers.sketchup]
command = "C:/Users/TEN_BAN/.local/bin/uvx.exe"
args = ["sketchup-mcp"]

[mcp_servers.gemini-arch-studio]
command = "C:/DUONG_DAN/REPO/.venv/Scripts/python.exe"
args = ["C:/DUONG_DAN/REPO/server.py"]
startup_timeout_sec = 600
tool_timeout_sec = 600

[mcp_servers.gemini-arch-studio.env]
CHROME_CDP_URL = "http://127.0.0.1:9222"
GEMINI_WEB_URL = "https://gemini.google.com/app"
FLOW_WEB_URL = "https://flow.google.com"
ARCH_INPUT_DIR = "C:/DUONG_DAN/REPO/inputs"
ARCH_OUTPUT_DIR = "C:/DUONG_DAN/REPO/outputs"
PYTHONUTF8 = "1"
```

Nếu `uvx` nằm ở vị trí khác, dùng kết quả `(Get-Command uvx).Source`. Lưu cấu hình rồi khởi động lại Codex hoặc tải lại MCP. Trong Codex CLI có thể kiểm tra danh sách bằng:

```powershell
codex mcp list
```

## 6. Cấu hình cho Google Antigravity

Bộ cài `install.ps1` tự thêm hai server vào:

```text
%USERPROFILE%\.gemini\config\mcp_config.json
```

Đường dẫn này áp dụng toàn người dùng. Antigravity cũng hỗ trợ cấu hình riêng theo workspace tại `.agents/mcp_config.json`. Nếu tự sửa tay, chỉ gộp các mục `sketchup` và `gemini-arch-studio` vào đối tượng `mcpServers` hiện có; không xóa các server khác:

```json
{
  "mcpServers": {
    "sketchup": {
      "command": "C:/Users/TEN_BAN/.local/bin/uvx.exe",
      "args": ["sketchup-mcp"]
    },
    "gemini-arch-studio": {
      "command": "C:/DUONG_DAN/REPO/.venv/Scripts/python.exe",
      "args": ["C:/DUONG_DAN/REPO/server.py"],
      "env": {
        "CHROME_CDP_URL": "http://127.0.0.1:9222",
        "GEMINI_WEB_URL": "https://gemini.google.com/app",
        "FLOW_WEB_URL": "https://flow.google.com",
        "ARCH_INPUT_DIR": "C:/DUONG_DAN/REPO/inputs",
        "ARCH_OUTPUT_DIR": "C:/DUONG_DAN/REPO/outputs",
        "PYTHONUTF8": "1"
      },
      "timeoutSeconds": 600
    }
  }
}
```

Lưu JSON UTF-8. Mở Antigravity và dùng **MCP Servers / Manage MCP Servers / Reload** (tên menu có thể khác theo phiên bản). Kiểm tra trạng thái server trong MCP panel.

## 7. Cấu hình cho Claude Code

Claude Code hỗ trợ cấu hình theo dự án bằng `.mcp.json` tại thư mục gốc. Tạo tệp này hoặc thêm mục vào `mcpServers` hiện có, thay đường dẫn như hướng dẫn ở mục 4:

```json
{
  "mcpServers": {
    "sketchup": {
      "command": "C:/Users/TEN_BAN/.local/bin/uvx.exe",
      "args": ["sketchup-mcp"]
    },
    "gemini-arch-studio": {
      "command": "C:/DUONG_DAN/REPO/.venv/Scripts/python.exe",
      "args": ["C:/DUONG_DAN/REPO/server.py"],
      "env": {
        "CHROME_CDP_URL": "http://127.0.0.1:9222",
        "GEMINI_WEB_URL": "https://gemini.google.com/app",
        "FLOW_WEB_URL": "https://flow.google.com",
        "ARCH_INPUT_DIR": "C:/DUONG_DAN/REPO/inputs",
        "ARCH_OUTPUT_DIR": "C:/DUONG_DAN/REPO/outputs",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

Mở terminal tại repo và kiểm tra:

```powershell
claude mcp list
claude
```

Khi Claude Code hỏi có tin cậy/cho phép MCP server trong `.mcp.json` hay không, xem lại lệnh và đường dẫn rồi chấp thuận nếu đúng. Trong phiên Claude Code, dùng `/mcp` để xem trạng thái. Có thể dùng `claude mcp get gemini-arch-studio` để xem cấu hình server cụ thể.

## 8. Cấu hình cho Cursor

Tạo `.cursor\mcp.json` tại thư mục dự án. Nếu tệp đã có, ghép thêm server vào `mcpServers`, không thay cấu hình khác:

```json
{
  "mcpServers": {
    "sketchup": {
      "command": "C:/Users/TEN_BAN/.local/bin/uvx.exe",
      "args": ["sketchup-mcp"]
    },
    "gemini-arch-studio": {
      "command": "C:/DUONG_DAN/REPO/.venv/Scripts/python.exe",
      "args": ["C:/DUONG_DAN/REPO/server.py"],
      "env": {
        "CHROME_CDP_URL": "http://127.0.0.1:9222",
        "GEMINI_WEB_URL": "https://gemini.google.com/app",
        "FLOW_WEB_URL": "https://flow.google.com",
        "ARCH_INPUT_DIR": "C:/DUONG_DAN/REPO/inputs",
        "ARCH_OUTPUT_DIR": "C:/DUONG_DAN/REPO/outputs",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

Trong Cursor, mở **Settings → Cursor Settings → Tools & MCP** (hoặc MCP theo phiên bản), bật/refresh các server rồi xem trạng thái kết nối. Nếu Cursor báo yêu cầu quyền, duyệt server cục bộ sau khi kiểm tra đường dẫn.

## 9. Kiểm tra quy trình đầu-cuối

1. Mở SketchUp và kiểm tra extension bridge đang chạy nếu cần xuất góc nhìn trực tiếp.
2. Chạy `start_chrome_debug.bat`; xác nhận `https://flow.google.com` đã đăng nhập.
3. Mở/reload MCP trong host. Hai server cần thiết là `sketchup` và `gemini-arch-studio`.
4. Gọi `check_browser_status` để xác nhận CDP và tab trình duyệt.
5. Gọi `list_workspace_files` với `folder="inputs"` để xem ảnh nguồn. Có thể chép ảnh vào thư mục `inputs/`.
6. Gọi `render_arch_perspective` với prompt và đường dẫn ảnh. Ảnh kết quả được lưu ở `outputs/`.
7. Gọi `review_arch_render` để nhận PASS/RETRY.
8. Dùng ảnh render đạt chuẩn làm `first_frame_path` cho `generate_arch_video`; tệp video được lưu trong `outputs/`.

Control Panel tùy chọn: chạy `start_studio.bat`, sau đó mở giao diện tại `http://127.0.0.1:8765`.

## 10. Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Không thấy công cụ MCP | Kiểm tra JSON/TOML hợp lệ, đường dẫn tồn tại, rồi reload hoặc khởi động lại MCP host. |
| Python server không khởi động | Chạy `Test-Path .\.venv\Scripts\python.exe`; nếu False, chạy lại `install.bat`. |
| `uvx.exe` không tìm thấy | Chạy `Get-Command uvx`; cập nhật đường dẫn trong cấu hình host. |
| MCP báo không kết nối Chrome | Mở Chrome bằng `start_chrome_debug.bat`; không dùng Chrome profile khác cho phiên CDP này. |
| Flow yêu cầu đăng nhập | Đăng nhập/hoàn thành xác minh trong cửa sổ Chrome của dự án rồi gọi lại tool. |
| SketchUp không phản hồi | Đảm bảo SketchUp Desktop và bridge extension đang mở; kiểm tra cổng `9876` và tránh chạy hai bridge cùng cổng. |
| Ảnh/video không xuất hiện | Kiểm tra quyền ghi vào `outputs/`; dùng `list_workspace_files` với `folder="outputs"`. |
| Claude Code ghi Pending approval | Mở Claude Code tại repo, kiểm tra server trong `/mcp` rồi duyệt nếu cấu hình đúng. |

## 11. Skill và quy tắc agent

Repo chứa workflow và skill trong `.agents/`. MCP tool là phần tích hợp liên nền tảng; còn cơ chế tự nạp skill/rule khác nhau theo từng ứng dụng và phiên bản. Nếu host không tự nạp `.agents/skills/`, hãy thêm thư mục đó vào chỉ dẫn dự án của host hoặc yêu cầu agent mở skill phù hợp trước khi thực hiện workflow. Không phải mọi host đều tự đọc các tệp Antigravity.

Tham khảo tài liệu MCP chính thức của [Codex](https://developers.openai.com/codex/mcp), [Antigravity](https://antigravity.google/docs/cli/mcp/), [Claude Code](https://code.claude.com/docs/en/mcp) và [Cursor](https://cursor.com/guides/coding-agent-mcp). Tên menu có thể thay đổi theo phiên bản ứng dụng.
