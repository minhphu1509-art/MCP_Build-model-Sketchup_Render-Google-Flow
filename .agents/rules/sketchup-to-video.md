# Quy tắc vận hành tự chủ: SketchUp → 6 Kênh AI (PhuDong MCP Render)

Áp dụng khi người dùng yêu cầu diễn họa kiến trúc/nội thất hoặc tạo video từ mô hình SketchUp / ảnh thô. Google Flow đảm nhiệm cả render ảnh phối cảnh và tạo video; không định tuyến video sang Muse hoặc Gemini. Tài liệu điều phối tổng thể xem tại [workflow.md](../../workflow.md).

## 1. Quy trình chuẩn 6 bước (6 Kênh AI)
1. **Kiểm tra kênh kết nối:**
   - Gọi `check_browser_status()` (kiểm tra Chrome CDP `:9222`) hoặc `GET http://127.0.0.1:8765/api/status` để xem đủ trạng thái 6 kênh:
     - **Web trên Chrome CDP (`:9222`):** `gemini` (Gemini Web), `flow` (Google Flow Web), `chatgpt` (ChatGPT Web).
     - **Ứng dụng Desktop riêng:** `gemini_app` (UIA `Gemini.exe`), `flow_app` (Flow PWA `:9224` / `[::1]:9222`), `chatgpt_app` (CDP native `:9223` `ChatGPT.exe`).
2. **Xuất ảnh thô sạch từ SketchUp:**
   - Dùng MCP `sketchup` (hoặc `scripts/capture_scenes.rb`) để tắt trục tọa độ, chọn góc camera và xuất ảnh 2D sạch (`1920x1080`) vào thư mục `inputs/`.
   - **Lưu ý cổng 9876:** Không gọi đồng thời hai MCP server SketchUp cùng lúc.
3. **Xác nhận ảnh đầu vào & Chọn kênh tối ưu (Agent 6):**
   - Gọi `list_workspace_files(folder="inputs")` để lấy đường dẫn tuyệt đối chính xác của ảnh thô.
   - Chọn kênh phù hợp theo `.agents/skills/archviz-channel-router/SKILL.md`: khóa hình khối nhanh (`gemini` / `gemini_app`), đồng bộ đa góc (`flow_app` / `flow`), nội thất ánh sáng giàu cảm xúc (`chatgpt_app` / `chatgpt`).
4. **Render phối cảnh góc chủ đạo (Key View):**
   - Gọi `render_arch_perspective(target=...)` với `input_image_path`, mô tả rõ vật liệu, bối cảnh, ánh sáng, tỷ lệ khung hình.
5. **Tự thẩm định 4 cổng & Targeted Patch (Agent 4 — Quality Gate):**
   - Áp dụng rubric của `.agents/skills/archviz-visual-qa-inspector/SKILL.md` (gọi `review_arch_render(...)` hoặc đọc ảnh bằng `read_file`).
   - Nếu `VERDICT: RETRY`, áp dụng **Targeted Patch Prompt** sửa đúng lỗi gốc và render lại (tối đa **3 lần/góc**).
   - Khi đạt `VERDICT: PASS`, khóa đường dẫn ảnh này làm `style_reference_path` cho các góc máy tiếp theo.
6. **Tạo video chuyển động camera bằng Google Flow (Agent 5) & Đóng gói (Agent 8):**
   - Chỉ tạo video từ ảnh đã đạt `VERDICT: PASS`.
   - Gọi `generate_arch_video(target="flow_app" | "flow", first_frame_path=..., last_frame_path=...)` theo hướng dẫn của `.agents/skills/archviz-cinema-video-director/SKILL.md`.
   - Không dùng Muse hoặc Gemini làm kênh tạo video trong workflow này.
   - Kiểm tra sạch watermark góc ảnh & bàn giao theo `.agents/skills/archviz-delivery-packager/SKILL.md`.

## 2. Quy trình nhận lệnh trực tiếp từ PhuDong MCP Render Panel
Khi người dùng gửi lệnh thực thi gói `dispatch_id` từ phần mềm máy tính:
1. Gọi `get_studio_dispatch(dispatch_id=...)` để đọc ảnh nguồn, ảnh tham chiếu (`style`, `site`, `mood`), `selected_skills` và kênh `target` (`gemini | gemini_app | flow | flow_app | chatgpt | chatgpt_app`).
2. Áp dụng đúng các Skills trong `selected_skills` và thực thi quy trình tương ứng (`render`, `sync_multiview`, `video`, `review`).
3. Gọi `complete_studio_dispatch(dispatch_id=..., status="completed", output_paths=[...], summary="...")` để đồng bộ kết quả về Studio Panel.

## 3. Ràng buộc chất lượng & an toàn
- Không bao giờ tự vượt qua màn hình đăng nhập Google/OpenAI hoặc CAPTCHA; nếu trình duyệt yêu cầu xác minh, dừng lại để người dùng thao tác trực tiếp.
- Luôn ưu tiên giữ chặt hình khối kiến trúc và góc máy gốc từ SketchUp.
- Bảo toàn tuyệt đối dữ liệu trong `outputs/`, `sessions/`, `.gitkeep`.
