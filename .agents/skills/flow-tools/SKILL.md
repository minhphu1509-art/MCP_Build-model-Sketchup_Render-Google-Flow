---
name: flow-tools
description: >-
  Discover, launch, and operate Google Flow's built-in Tools (/project/<id>/tools:
  My Tools, Community spotlight creatives, and 34 curated Templates such as Shot Explorer,
  Scene Explorer, 3D Model Visualizer, Scout360, Mask Magic, Transition Machine, Video Resizer)
  and build custom zero-credit mini-apps with Create tool (/project/<id>/create-tool) via
  Antigravity's built-in browser.
  Triggers on: 'flow tools', 'explore tools', 'shot explorer', 'mask magic', 'scout360',
  '3d model visualizer', 'transition machine', 'create tool flow', 'tạo tool trên flow'.
---

# Flow Tools (Hệ sinh thái Explore Tools & Create Custom Tool trên Google Flow)

Khai thác kho **`Explore tools`** (`/project/<projectId>/tools`) và trình tạo công cụ **`Create tool`** (`/project/<projectId>/create-tool`) của Google Flow (`https://flow.google.com`) qua `browser` subagent tích hợp của Antigravity.

> **Ranh giới không xung đột với PhuDong MCP:**
> - Giữ nguyên quy trình MCP CDP (`:9222` / `:9224`) cho render phối cảnh chính, hàng chờ đa góc JSON Prompt và tạo video Veo theo `.agents/rules/sketchup-to-video.md`.
> - Dùng skill này khi muốn khai thác các công cụ chuyên biệt chỉ có trên giao diện **Flow Tools** (ví dụ: **`Shot Explorer`** khám phá góc máy mới, **`3D Model Visualizer`**, **`Scout360`** tạo môi trường 360°, **`Mask Magic`** chỉnh sửa cục bộ theo vùng chọn, **`Transition Machine`** chuyển cảnh mượt giữa 2 clip kiến trúc, **`Video Resizer`** đổi tỷ lệ `16:9` ↔ `9:16`, hoặc tạo mini-app 0 credits bằng **`Create tool`**).

## Nguyên tắc Vận hành Browser Subagent (Tích hợp an toàn)

- Gọi `invoke_subagent` (`TypeName: "browser"`, `Model: "flash"`), truy cập thẳng **`https://flow.google.com/`** và tái sử dụng phiên qua `send_message`.
- Áp dụng **Fast-Path Auth Check** (`Account details`, `+ New project`, `/project/<id>`, `batchexecute` HTTP `200`). Chỉ dừng `LOGIN_REQUIRED` khi bị chặn ở `accounts.google.com` hoặc màn hình `Sign in`.
- **An toàn Credits:**
  - Duyệt kho Tools và **tạo mới công cụ trong `Create tool`** hiện có phí **0 credits** (`"Creating tools does not currently cost credits"`).
  - Các bước sinh ảnh/video bên trong tool có thể tiêu tốn credits — ở chế độ `checkpoint` (mặc định), luôn xác nhận với người dùng trước khi bấm sinh kết quả; ở chế độ `auto`, chạy xuyên suốt.
- **Staging tệp cục bộ:** Trước khi upload ảnh/video vào tool, copy tệp vào `<Artifact Directory Path>/browser_sandbox/uploads/<filename>` và chỉ truyền tên tệp `<filename>` cho `browser` subagent.

## Quy trình A: Chạy Công cụ Có sẵn (`Explore tools`)

### Bước 1: Chọn Đúng Công cụ trong Danh mục
Tra cứu [Flow Tools Catalog](./references/tools-catalog.md) để chọn đúng tab và tên tool:
- **Rất hữu ích cho Kiến trúc & Diễn họa (`Templates`):**
  - **`Shot Explorer`** (`Image`): Thử nghiệm các góc máy mới từ 1 ảnh bối cảnh/công trình.
  - **`Scene Explorer`** (`Image`): Mở rộng và khám phá bối cảnh từ vị trí ban đầu.
  - **`3D Model Visualizer`** (`Experimental`): Dùng mô hình 3D dẫn hướng sinh ảnh.
  - **`Scout360`** (`Experimental`): Tái tạo không gian 360° từ ảnh tĩnh.
  - **`Mask Magic`** (`Image`): Chỉnh sửa chọn lọc từng vùng vật liệu/đối tượng bằng segmentation.
  - **`Transition Machine`** & **`Stringout Creator`** (`Video`): Tạo chuyển cảnh mượt hoặc nối nhanh nhiều clip.
  - **`Video Resizer`** (`Video`): Đổi tỷ lệ khung hình video (ví dụ `16:9` sang `9:16` cho Reels/Shorts).
  - **`Style Writer`** / **`Whisk`**: Rút trích prompt phong cách từ moodboard.
- **`Community`** (`Spotlight creatives`): `Pocket Studio` (tái tạo góc máy thay thế), `Lucid Glass`, `CaptionCast`, `ThumbnailForge`, v.v.
- **`My Tools`**: Các công cụ tự tạo trước đó (`My creations`).

### Bước 2: Chuẩn bị Tệp Tải lên (Nếu cần)
1. Copy ảnh/video nguồn (ví dụ từ `outputs/` hoặc `inputs/`) sang `<Artifact Directory Path>/browser_sandbox/uploads/<filename>`.
2. Truyền đúng tên tệp đơn `<filename>` cho `browser` subagent.

### Bước 3: Mở & Thực thi Tool trên Trình duyệt
Hướng dẫn `browser` subagent:
1. Trong project Flow đang mở, bấm **`Tools`** ở thanh bên trái (`/project/<projectId>/tools`).
2. Chọn tab tương ứng (`My Tools`, `Community`, hoặc `Templates`).
3. Tìm và mở thẻ công cụ đã chọn.
4. Tải tệp đã stage lên (hoặc chọn asset có sẵn trong project) và cấu hình tham số theo mục tiêu.
5. Ở `checkpoint` mode: dừng xác nhận trước khi bấm nút sinh nội dung tốn credit; ở `auto` mode: chạy trọn vẹn.
6. Kiểm tra trực quan kết quả, lưu vào project hoặc tải về `outputs/` trong workspace theo yêu cầu.

## Quy trình B: Tự tạo Công cụ Riêng (`Create tool` — 0 Credits)

Google Flow cho phép tạo mini-app sáng tạo tương tác từ mô tả văn bản với chi phí **0 credits**.

### Bước 1: Chốt Đặc tả Công cụ
Làm rõ 3 thành phần trước khi tạo:
- **Đầu vào (Input / Drop zone):** Nhận ảnh phối cảnh, video, audio voice-over hay văn bản.
- **Điều khiển tương tác:** Thanh trượt, nút preset, chọn phong cách, thanh tham số.
- **Đầu ra & Xuất tệp:** Khung xem trước và nút lưu/tải xuống.

### Bước 2: Sinh Công cụ trên Flow
Hướng dẫn `browser` subagent:
1. Bấm **`Create tool`** ở sidebar trái (hoặc **`Create New`** trong `My Tools`) để mở `/project/<projectId>/create-tool`.
2. Chọn preset khởi đầu (`Voice over`, `Time stretcher`, `Style morph`) hoặc nhập đặc tả công cụ vào ô prompt dưới cùng.
3. Bấm **`Start generation`** (0 credits) và đợi mini-app khởi tạo xong.
4. Kiểm tra giao diện mini-app đã tạo, báo cáo các nút/chức năng và sẵn sàng chạy thử trên dữ liệu dự án.
