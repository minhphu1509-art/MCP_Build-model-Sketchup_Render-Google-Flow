---
name: flow-sync
description: >-
  Manual maintenance skill: audit the live Google Flow web app (https://flow.google.com)
  via Antigravity's built-in browser (strictly read-only, 0 credits) to detect new features,
  updated UI labels/selectors, model launches (Nano Banana, Omni, Veo), credit changes, and
  deprecated capabilities, then sync PhuDong MCP's Flow skills (.agents/skills/flow-*) and
  report selector drift for core/browser_cdp.py. Invoke ONLY when explicitly triggered by
  the user (e.g., /flow-sync or 'kiểm tra cập nhật giao diện google flow'); never auto-invoke.
disable-model-invocation: true
---

# Flow Sync (Kiểm toán UI Live Google Flow & Phát hiện Trôi Selector)

Giữ cho các skill Google Flow trong `.agents/skills/` và bộ selector tự động trong `core/browser_cdp.py` của **PhuDong MCP Render** luôn đồng bộ với giao diện trực tiếp tại `https://flow.google.com` thông qua vòng kiểm toán **chỉ đọc (read-only) — 0 credits**.

## Nguyên tắc Cốt lõi

1. **0 Credits & Không Thay đổi Dữ liệu:** Tuyệt đối không bấm `Start generation`, `Delete`, `Move to trash` hay tải `4K Upscaled · 50 credits` trong quá trình kiểm toán.
2. **Quan sát Trực tiếp Trước khi Sửa:** Mọi cập nhật tên nút, model mới hoặc model ngừng hỗ trợ phải căn cứ vào ảnh chụp/DOM thực tế từ `https://flow.google.com`.
3. **Thêm mới — Chỉnh trôi — Dọn mục cũ:**
   - **Added:** Model, chế độ, công cụ hoặc nút điều khiển mới ra mắt.
   - **Changed:** Đổi tên nút/aria-label, đổi đường dẫn, đổi bảng giá credits (đặc biệt cảnh báo nếu ảnh hưởng tới `core/browser_cdp.py`).
   - **Deprecated / Removed:** Đánh dấu các model có nhãn `Leaving <Date>` và loại bỏ các tính năng đã bị xóa khỏi UI.
4. **Hỗ trợ song ngữ Việt/Anh:** Giữ nguyên ngôn ngữ và cấu trúc sẵn có của hệ thống PhuDong MCP (không xóa nội dung tiếng Việt).

## Quy trình 5 Bước

### Bước 1: Đọc Mốc Kiểm toán Hiện tại
1. Đọc [Audit Checklist](./references/audit-checklist.md) để lấy ngày hiệu chuẩn gần nhất (`Last Calibrated`) và 7 bề mặt cần rà soát.
2. Xác định các tệp mục tiêu trong dự án:
   - `.agents/skills/flow-scene-builder/SKILL.md`
   - `.agents/skills/flow-tools/SKILL.md` & `references/tools-catalog.md`
   - `.agents/skills/flow-sync/references/audit-checklist.md`
   - `.agents/skills/archviz-cinema-video-director/SKILL.md` & `.agents/skills/archviz-channel-router/SKILL.md`
   - Tham chiếu đối chiếu selector (chỉ báo cáo đề xuất sửa, không tự ý sửa code Python nếu người dùng chưa yêu cầu): `core/browser_cdp.py`.

### Bước 2: Chạy Kiểm toán Read-Only bằng `browser` Subagent
Gọi `invoke_subagent` (`TypeName: "browser"`, `Model: "flash"`, hoặc `send_message` nếu đã có tab Flow mở) truy cập thẳng `https://flow.google.com/` (Fast-Path Auth Check — chỉ dừng nếu gặp `LOGIN_REQUIRED` / CAPTCHA) và rà soát đủ 7 bề mặt trong [Audit Checklist](./references/audit-checklist.md):
1. **Dashboard (`https://flow.google.com/`)**: Trạng thái URL, tín hiệu đăng nhập, link điều hướng.
2. **Changelogs (`https://flow.google.com/changelogs`)**: Các cập nhật mới hơn mốc `Last Calibrated`.
3. **Project Workspace (`/project/<id>`)**: Thanh công cụ trên, sidebar trái, nút `Flow Agent` vs Manual Mode.
4. **Generation Settings (`Settings trigger` ở Manual Mode)**:
   - Chế độ `Image`: tỷ lệ khung hình, danh sách model (`Nano Banana ...`), `Thinking level`, số lượng xuất, mức credits.
   - Chế độ `Video`: `Video type` (`Frames`, `Ingredients`...), tỷ lệ, danh sách model (`Omni ...`, `Veo ...`, nhãn `Leaving <Date>`), độ phân giải, thời lượng, mức credits.
   - Kiểm tra xem Flow có bổ sung menu Camera Control hay Audio riêng không.
5. **Characters & Ingredients (`/project/<id>/character`, nút `+` / `@`)**: Các tab lọc và nút `Upload media` / `Add to prompt`.
6. **Scenes, Clip Editor (`/project/<id>/edit/<clipId>`) & Menu Download**: Các mục `More options`, 4 cấp `Download`, nút `Save frame` / `Extend` / sửa video tại chỗ.
7. **Tools (`/project/<id>/tools`) & Create tool (`/project/<id>/create-tool`)**: Danh sách tab, tool mới/bị xóa, thông báo phí tạo tool.

### Bước 3: Lập Bảng Chênh lệch (Drift Diff)
Phân loại rõ 4 nhóm: **Added**, **Changed**, **Deprecated**, **Removed**, kèm mục riêng **"Cảnh báo ảnh hưởng tới `core/browser_cdp.py`"** nếu các nút quan trọng (`Start generation`, `Upload media`, `Add to prompt`, `div.ProseMirror`, `img` grid) có thay đổi `aria-label` hoặc cấu trúc DOM.

### Bước 4: Cập nhật Tài liệu Skill & Checklist
- Cập nhật các tệp skill và `references/` tương ứng (`flow-scene-builder`, `flow-tools`, `flow-sync/references/audit-checklist.md`, và bảng model trong `archviz-cinema-video-director` / `archviz-channel-router`).
- Cập nhật ngày `Last Calibrated` mới nhất trong `audit-checklist.md`.

### Bước 5: Báo cáo Changelog
Trình bày báo cáo ngắn gọn theo 4 nhóm (**Added / Changed / Deprecated / Removed**), kèm link `file:///` tới các file đã cập nhật và khuyến nghị chỉnh sửa `core/browser_cdp.py` (nếu có trôi selector).
