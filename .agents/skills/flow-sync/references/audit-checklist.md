# Google Flow Live UI Audit Checklist (PhuDong MCP)

- **Last Calibrated**: `2026-11-20`
- **Latest Changelog Observed**: `11/19/2026 — Faster Flow Agent and smarter search in your projects` (`https://flow.google.com/changelogs`)
- **Active Deprecations to Watch (Retiring Dec 5, 2026)**:
  - `Omni 1.1 Flash` (`Leaving Dec 5`) — loại bỏ sau 05/12/2026
  - `Veo 3.1 - Fast` (`Leaving Dec 5`) — loại bỏ sau 05/12/2026
  - `Veo 3.1 - Quality` (`Leaving Dec 5`) — loại bỏ sau 05/12/2026

## 7 Bề mặt Kiểm toán Chuẩn (Chỉ đọc — 0 Credits)

1. **Dashboard (`https://flow.google.com/`)**
   - Kiểm tra URL chuẩn (không chuyển hướng thừa qua `accounts.google.com` khi đã đăng nhập).
   - Xác minh tín hiệu đăng nhập: `Account details` (avatar + plan badge), `+ New project`, `Sort projects`, thẻ `/project/<id>`, RPC `batchexecute` HTTP `200`.

2. **Changelogs (`https://flow.google.com/changelogs`)**
   - Ghi nhận toàn bộ mục mới hơn ngày `Last Calibrated`.
   - Đánh dấu model mới, thay đổi giao diện, bảng giá credits và thông báo ngừng hỗ trợ.

3. **Project Workspace (`/project/<id>`)**
   - Thanh trên: `Home`, tiêu đề project, `Search`, `Filtering and sorting options`, `+` (`Add media menu`: `Upload`, `New collection`, `Create character`, `New scene`), `Settings`, `More options` (`Download project`, `View all changelogs`).
   - Sidebar trái: `All media`, `Videos`, `Characters`, `Scenes`, `Library` (`+ Create collection`), `Tools`, `Create tool`, `Trash`.
   - Thanh nhập liệu: nút `Flow Agent` (`aria-pressed`) so với Manual Mode, ô soạn thảo `div.ProseMirror[contenteditable='true']` (đối chiếu với `core/browser_cdp.py`).

4. **Generation Settings (`Settings trigger` ở Manual Mode)**
   - **Chế độ `Image`:** Tỷ lệ (`16:9`, `4:3`, `1:1`, `3:4`, `9:16`), Model (`Nano Banana Pro`, `Nano Banana 2 Lite`, `Nano Banana 2.1`), `Thinking level` (`Low`/`Medium`/`High`), số ảnh (`x1`–`x4`), dòng credits trực tiếp.
   - **Chế độ `Video`:** `Video type` (`Frames`, `Ingredients`), Tỷ lệ (`16:9`, `9:16`), Model (`Omni 1.2 Flash`, `Veo 3.1 - Lite`, `Veo 3.1 - Lite [Lower Priority]`, kiểm tra tình trạng các model `Leaving <Date>`), độ phân giải (`360p`/`720p`), thời lượng (`4s`–`10s`), số clip (`x1`–`x4`), dòng credits trực tiếp.
   - Kiểm tra xem Flow có thêm bảng Camera Control hoặc Audio riêng chưa.

5. **Characters & Ingredients (`/project/<id>/character` & `+` / `@` Picker)**
   - Tab lọc `@`: `All`, `Images`, `Videos`, `Voices`, `Characters`, `Avatars`, `Uploads`, nút `Upload media` và `Add to prompt` (đối chiếu với `_attach_flow_assets_by_name` trong `core/browser_cdp.py`).

6. **Scenes, Clip Editor (`/project/<id>/edit/<clipId>`) & Menu Download**
   - Menu thẻ `More options`: `Favorite`, `Reuse prompt`, `Add to scene`, `Add to prompt`, `Download`, `Copy`, `Rename`, `Share`, `Publish to YouTube`, `Set project cover`, `Flag output`, `Move to trash`.
   - Menu con `Download`: `270p Animated GIF`, `720p Original size`, `1080p Upscaled`, `4K Upscaled · 50 credits`.
   - Công cụ trình dựng: `Save frame`, `Add clip` / `Extend`, ô `"Describe how to edit this video..."`, `Download media`, `Done editing scene`.

7. **Tools (`/project/<id>/tools`) & Create tool (`/project/<id>/create-tool`)**
   - Tab `Explore tools`: `My Tools`, `Community`, `Templates` (`Image`, `Video`, `Prompting`, `Experimental`).
   - Preset khởi đầu `Create tool` (`Voice over`, `Time stretcher`, `Style morph`) và ghi chú phí 0 credits.
