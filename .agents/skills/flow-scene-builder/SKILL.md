---
name: flow-scene-builder
description: >-
  Assemble, sequence, extend, edit, and export multi-shot videos inside Google Flow's
  Scenes view and Clip/Scene Editor (/project/<id>/edit/<clipId>) via Antigravity's
  built-in browser. Use when the user wants to combine generated Flow clips into a
  scene timeline, extend a shot, extract a frame with Save frame, run in-place video
  edits, or download 1080p/4K upscaled outputs directly from Google Flow Web.
  Triggers on: 'flow scene', 'dựng scene trên flow', 'extend clip flow', 'save frame flow',
  'sửa video trên flow', 'ghép clip trên google flow', 'tải 4k upscaled flow'.
---

# Flow Scene Builder (Scenes & Timeline Editor trên Google Flow)

Điều khiển giao diện **`Scenes`** và **Clip/Scene Editor** (`/project/<projectId>/edit/<clipId>`) của Google Flow (`https://flow.google.com`) thông qua `browser` subagent tích hợp của Antigravity để nối chuỗi các shot đã render, kéo dài clip (`Extend`), trích xuất khung hình (`Save frame`), chỉnh sửa trực tiếp trên video và xuất phim hoàn chỉnh.

> **Ranh giới không xung đột với PhuDong MCP:**
> - Với luồng render ảnh kiến trúc, đồng bộ đa góc và tạo shot video đơn từ SketchUp, tiếp tục dùng MCP `gemini-arch-studio` / `sketchup-flow-render` qua Chrome CDP (`:9222`) / Flow Desktop (`:9224`) theo `.agents/rules/sketchup-to-video.md`.
> - Chỉ dùng skill này (`browser` subagent) cho các tính năng hậu kỳ nâng cao ngay trên Google Flow Web mà MCP CDP chưa hỗ trợ (`Scenes` timeline, `Extend`, `Save frame`, inline video edit, menu Download 4 cấp).
> - **Hiệu chuẩn UI Flow:** Google Flow hiện không dùng tab tên `"Scene Builder"` — tính năng này nằm tại sidebar trái **`Scenes`**, nút `+` góc phải ➔ **`New scene`**, menu `More options` trên thẻ clip ➔ **`Add to scene`**, và trình dựng `/project/<projectId>/edit/<clipId>`.

## Nguyên tắc Vận hành Browser Subagent (Tích hợp an toàn)

- **Ủy quyền & giữ phiên:** Gọi `invoke_subagent` (`TypeName: "browser"`, `Model: "flash"`), mở thẳng **`https://flow.google.com/`** (không đi qua redirect cũ `labs.google/fx/tools/flow`). Trong cùng phiên làm việc, tái sử dụng subagent qua `send_message` để giữ tab đăng nhập.
- **Kiểm tra đăng nhập nhanh (Fast-Path Auth):** Xác nhận đã đăng nhập khi thấy nút `Account details`, `+ New project`, thẻ `/project/<id>` hoặc RPC `batchexecute` trả `200` (không đọc `document.cookie`/`localStorage`). Chỉ dừng báo `LOGIN_REQUIRED` khi bị chuyển sang `accounts.google.com` hoặc hiện nút `Sign in`.
- **Chế độ tự chủ & An toàn Credits:**
  - Các thao tác **0 credits** (tạo scene, `Add to scene`, `Add clip`, `Save frame`, `Download media` mức `720p`/`1080p Upscaled`) được phép chạy trực tiếp.
  - Các thao tác **tốn credits** (`Extend`, chỉnh sửa video tại chỗ `"Describe how to edit this video..."`, tải `4K Upscaled · 50 credits`):
    - **`checkpoint` (mặc định):** Đọc số credits thực tế trên UI và hỏi người dùng xác nhận trước khi bấm `Start generation` hoặc `4K Upscaled`.
    - **`auto` (full-auto):** Tự động thực thi khi người dùng yêu cầu rõ (vd: `"auto mode"`, `"chạy tự động"`, `"không cần hỏi"`).
  - Luôn dừng bàn giao người dùng nếu gặp Google Sign-In, CAPTCHA hoặc `PAYMENT_REQUIRED`.
- **Staging tệp cục bộ:** Nếu cần tải ảnh/clip lên trong bước inline edit, copy tệp vào `<Artifact Directory Path>/browser_sandbox/uploads/<filename>` và truyền tên tệp đơn `<filename>` cho `browser` subagent.

## Quy trình 5 Bước

### Bước 1: Xác nhận Thứ tự Timeline & Tác vụ Dựng
Xác định từ `storyboard.md` hoặc yêu cầu người dùng:
- Thứ tự các shot (`S01` → `S02` → ...) cần đưa vào Scene.
- Các clip cần AI **`Extend`** trên timeline kèm prompt tiếp nối (tuân thủ nguyên tắc cứng khối kiến trúc *Zero Architectural Morphing* của `archviz-cinema-video-director`).
- Các clip cần chỉnh sửa tại chỗ (`"Describe how to edit this video..."` với `Omni 1.2 Flash` và `+` Ingredients).
- Các mốc cần trích khung hình liên kết (**`Save frame`** trong thanh phát).
- Đường dẫn lưu video đầu ra trong workspace (mặc định `./outputs/`).

### Bước 2: Gom Clip vào Scene
Hướng dẫn `browser` subagent:
1. Mở đúng project Google Flow đang chứa các clip kiến trúc.
2. Di chuột vào từng thẻ clip theo đúng thứ tự kịch bản → `More options` → **`Add to scene`**, HOẶC tạo scene mới qua `+` (`Add media menu`) → **`New scene`** (hoặc mở scene có sẵn tại tab **`Scenes`** bên trái) rồi thêm clip qua menu **`Add clip`**.
3. Nhấn vào scene/clip để mở **Clip/Scene Editor** (`/project/<projectId>/edit/<clipId>`).
4. Kiểm tra đủ các clip đúng thứ tự trên timeline (dùng `Zoom out` / `Zoom in` nếu cần).

### Bước 3: Extend, Chỉnh sửa tại chỗ hoặc Trích Khung hình (`Save frame`)
- **`Save frame` (0 credits):** Kéo tới đúng giây cần lấy khung hình chuyển tiếp rồi bấm **`Save frame`** để lưu thành ảnh tài sản dùng cho `Video` → `Frames` (`Start` slot).
- **`Extend` (tốn credits):**
  - Ở `checkpoint` mode: Xác nhận prompt tiếp nối & model trước khi chạy.
  - Ở `auto` mode: Mở menu **`Add clip`** trên timeline → chọn **`Extend`**, nhập prompt tiếp nối mượt mà, chạy và xác minh đoạn nối ghép liền mạch.
- **Chỉnh sửa video tại chỗ (tốn credits):**
  - Tại ô nhập dưới trình dựng (`"Describe how to edit this video..."`), gắn thêm Ingredients qua `+` nếu cần, chọn `Select model family` (`Omni 1.2 Flash`), xác nhận (`checkpoint`) hoặc bấm **`Start generation`** (`auto`).

### Bước 4: Xem trước & Tải Video Thành phẩm
Hướng dẫn `browser` subagent:
1. Dùng nút phát (`Play`, `Skip to previous clip`, `Skip to next clip`) kiểm tra điểm cắt chuyển cảnh và đảm bảo không có cảnh báo lỗi.
2. Bấm **`Download media`** trên thanh trên cùng trình dựng, hoặc bấm **`Done editing scene`** → `More options` → **`Download`** để chọn 1 trong 4 cấp chất lượng:
   - `270p Animated GIF` (0 credits)
   - `720p Original size` (0 credits)
   - `1080p Upscaled` (0 credits — **khuyên dùng mặc định**)
   - `4K Upscaled · 50 credits` (tốn 50 credits — bắt buộc hỏi xác nhận ở `checkpoint` mode)
   - *(Xuất toàn bộ dự án: `More options` góc trên phải → **`Download project`**).*
3. Chờ tải xong và trả về đường dẫn tệp đã tải.

### Bước 5: Lưu về Workspace & Báo cáo
- Copy tệp `.mp4` từ thư mục download của browser về `outputs/` (ví dụ `outputs/<ten_du_an>_scene_final.mp4`).
- Báo cáo link `file:///` bấm được, danh sách shot đã ghép, các thao tác `Extend`/`Edit` đã thực hiện và URL Scene trên Flow.
