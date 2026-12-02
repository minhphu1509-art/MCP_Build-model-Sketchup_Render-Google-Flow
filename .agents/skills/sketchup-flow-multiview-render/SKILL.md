---
name: sketchup-flow-multiview-render
description: >-
  Google Flow Technical Operator (Agent 3) executing synchronized single-view and Dual-Reference
  multi-view image/video runs on Google Flow Web (:9222) and Flow Desktop PWA (:9224) via Chrome CDP
  or `su_flow_render_*`. Enforces Image-First gating, explicit Image/Video mode switching, ingredient
  chip verification, full-res `=s2048` download, and handoff to Agent 4 QA. Uses 4-Pillar DNA rules
  from `synchronized-multiview-arch-render`.
---

# Agent 3 — Google Flow Technical Operator

Chuyên trách **vận hành kỹ thuật trực tiếp** trên Google Flow (`flow.google.com` Web `:9222` hoặc Google Flow Desktop PWA `:9224`) theo chiến lược 4 Trụ cột từ `synchronized-multiview-arch-render` và chuyển kết quả cho `archviz-visual-qa-inspector` (Agent 4) kiểm định.

---

## 1. Quy tắc Cứng Vận hành Google Flow (Hard Operational Gates)

1. **Image-First Workflow (Cấm nhảy cóc sang Video):**
   - Luôn render và chốt `QA_PASS` cho toàn bộ ảnh phối cảnh tĩnh trước. Chỉ chạy Video khi người dùng duyệt ảnh tĩnh hoặc gọi rõ Track E.
2. **Auto-Switch Mode (`Image` vs `Video`) trước mọi lượt chạy:**
   - **Render ảnh (`render_arch_perspective`, `sync_multiview`):** Xác nhận bộ chọn chế độ của Google Flow đang ở **`Image`** (`Nano Banana` / `Create Image`), **không** ở `Video / Veo`.
   - **Tạo video (`generate_arch_video`):** Chuyển sang **`Video`** (`Frames to Video / Veo`), và trả về `Image` khi quay lại render ảnh.
3. **Cô lập Cổng & Tự phục hồi Tab:**
   - **Flow Desktop App (`flow_app`):** Kết nối `FLOW_CDP_URL` (`127.0.0.1:9224`, fallback `[::1]:9222`).
   - **Flow Web (`flow`):** Kết nối `CHROME_CDP_URL` (`127.0.0.1:9222`). Nếu tab đang dừng ở `/404`, tự điều hướng lại về `https://flow.google.com`.

---

## 2. Giao thức Tương tác DOM & Gắn Asset Chính xác (Browser CDP Protocol)

Tuân thủ chính xác chuỗi thao tác trong `core/browser_cdp.py` để không bao giờ rò rỉ ảnh cũ giữa các lần render:

1. **Cấu hình Tỷ lệ & Chất lượng:** Mở `button[aria-label="Settings trigger"]` -> chọn đúng tỷ lệ (`16:9`, `4:3`, `3:4`, `9:16`, `1:1`) + chất lượng `High` -> nhấn `Escape`.
2. **Dọn sạch Ingredient Chips cũ:** Xóa toàn bộ chip thumbnail đang bám trong thanh prompt trước khi đính kèm bộ ảnh mới.
3. **Đính kèm Đúng Tệp & Xác nhận Chip Count (CRITICAL):**
   - Bấm `button[aria-label*="Add ingredients" i]` -> nếu tệp chưa có trong `[role='listbox'][aria-label*='Asset' i]`, bấm `.cdk-overlay-container button[aria-label='Upload media']`, nạp tệp qua file chooser, chờ upload xong.
   - Bấm đúng dòng khớp tên tệp (`basename`) trong `.cdk-overlay-container [role='listbox']` để gắn chip vào ô `div.ProseMirror`.
   - **Kiểm tra số chip bắt buộc:** Góc #1 (`Key View`) -> `chips === 1` (`Raw Angle 1`); Góc #2..N (`Dual-Reference`) -> `chips === 2` (`Raw Angle N` trước + `MASTER_HERO_RENDER` sau).
4. **Snapshot & Tải Ảnh Gốc Độ Phân Giải Cao (`=s2048`):**
   - Ưu tiên chọn `.cdk-overlay-container [role='menuitem']:has-text('Upload')` (timeout ngắn 3s) để tránh kẹt backdrop khi upload.
   - Snapshot toàn bộ `<img>` **trước upload, sau upload, và sau khi bấm `Start generation` 6 giây** (loại trừ `blob:`/`data:` và ảnh trong `.cdk-overlay-container` / `[role="listbox"]` / composer) để không tải nhầm ảnh thô vừa gắn trong card prompt mới.
   - Khi ảnh mới hoàn tất (`naturalWidth >= 512`), nâng hậu tố URL `=s512` / `=w512` lên `=s2048` (nếu là Google CDN) và xác nhận tệp lưu về `outputs/` có dung lượng `> 50 KB`.

---

## 3. Chuỗi Thực thi 3 Bước & Bàn giao Agent 4

1. **Step 1 — Key View (`01_key`):** Chạy 1 ảnh gốc + `PROJECT_DNA` -> tải ảnh -> chuyển **Agent 4** chấm Gate 3A -> đạt `VERDICT: PASS` mới khóa làm `MASTER_HERO_RENDER`.
2. **Step 2 — Synchronized Views (`02..N_sync`):** Với từng góc tiếp theo, gửi **tuần tự** (không song song), chờ **30 giây** sau khi mô hình render xong ảnh trước rồi mới gửi ảnh và prompt của góc tiếp theo; gắn Dual-Reference (`Raw Angle N` + `MASTER_HERO_RENDER`) cùng `SITE_CONTEXT_MAP` từ `synchronized-multiview-arch-render` -> tải đủ ảnh. Prompt bắt buộc đặt lệnh khóa góc chụp & hình khối của `Image 1` lên đầu (không sao chép góc chụp của `Image 2`, không tự ý sáng tạo thêm chi tiết kiến trúc/đổi kiểu cửa/đổi hệ mái, chỉ đồng bộ vật liệu & bối cảnh từ `Image 2`). Tuân thủ lộ giới vỉa hè, không tạo bó vỉa cắt ngang lòng đường hay đường cụt vô lý; nếu là **công trình 2 mặt tiền**, luôn đặt tại **góc ngã 3 hoặc ngã tư đường giao thông thông suốt**.
3. **Step 3 — Handoff to QA & Packaging:** Gửi toàn bộ đường dẫn `outputs/` sang **Agent 4** (`archviz-visual-qa-inspector`); sau khi 100% `PASS`, chuyển **Agent 8** (`archviz-delivery-packager`) hoàn tất hồ sơ bàn giao.

---

## Learned Rules (Auto-Evolved)
- Snapshot ảnh trước upload, sau upload và sau bấm Start generation 6 giây; loại bỏ toàn bộ nét dựng hình SketchUp và thay bằng vật liệu PBR chân thực.
- Sau khi chọn asset trong [role=listbox] của Google Flow, bắt buộc chờ Uploading ẩn và bấm nút Add to prompt để xác nhận gắn chip ảnh vào thanh prompt.
- Trên flow.google.com phải lấy new_srcs[0] (đầu lưới newest-first) thay vì new_srcs[-1].
- Khi gắn Dual-Reference (2 ảnh) trên Google Flow, bắt buộc tải và gắn tuần tự từng tệp một (1 file/lần) thay vì gọi set_files nhiều tệp cùng lúc.
- Nếu Dual-Reference trên Google Flow bị hút về góc máy Master Hero, chuyển sang render góc đó bằng 1 ảnh gốc kèm PROJECT_DNA + SITE_CONTEXT_MAP trích xuất từ Master Hero để khóa 100% góc máy 3D và đồng bộ vật liệu/bối cảnh.
- **Kiểm chứng bắt buộc & Xóa ngay ảnh lỗi (`Verify–Delete–Rerender Gate`):** Ngay sau khi render xong từng phối cảnh, BẮT BUỘC mở kiểm chứng bằng `read_file` đối chiếu 1:1 với 3D gốc; phối cảnh nào không chính xác (sai hình khối, sai ron chỉ, bịa cửa/tủ, lệch bố cục) phải **XÓA NGAY file ảnh lỗi khỏi `outputs/`** và render lại bằng Targeted Patch — tuyệt đối không giữ lại hay đưa ảnh lỗi vào Hồ sơ hoặc Video.
