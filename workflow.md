# PhuDong MCP Render — Master AI Workflow Orchestration (`workflow.md`)

Tài liệu điều phối gốc (**Source of Truth**) cho workflow SketchUp. Google Flow đảm nhiệm render ảnh phối cảnh và tạo video. Gemini/ChatGPT chỉ là kênh phụ trợ cho ảnh/QA nếu được chọn; video luôn chạy trên Flow.

---

## 1. Bảng Phân tuyến Quy trình (Track Routing Matrix)

| Track | Đầu vào | Chuỗi Agent thực thi | Quality Gates bắt buộc |
| :--- | :--- | :--- | :--- |
| **Track A** | Ý tưởng / mô tả mới hoàn toàn | Agent 1 → Agent 2A/2B → Agent 6 → Agent 3 → Agent 4 → Agent 8 | Gate 1 → Gate 2 → Gate 3 → *(Gate 4 nếu làm video)* |
| **Track B** | Mô hình `.skp` mở sẵn trên SketchUp | Agent 1 (audit + capture) → Agent 2A/2B → Agent 3 → Agent 4 → Agent 8 | Gate 1 → Gate 2 → Gate 3 |
| **Track C** | Bộ ảnh thô / Clay đa góc người dùng tải lên | Agent 2B → Agent 6 → Agent 3 → Agent 4 → Agent 8 | Gate 2 → Gate 3A (Key View) → Gate 3B (Sync 2..N) |
| **Track D** | Ảnh công trình + Ảnh hiện trạng khu đất | Agent 2C → Agent 6 → Agent 3 → Agent 4 → Agent 8 | Gate 2 → Gate 3 (cộng 4 nguyên tắc quy hoạch QCVN) |
| **Track E** | Bộ ảnh render đã đạt chuẩn `QA_PASS` | Agent 5 (`archviz-cinema-video-director`) → Agent 4 → Agent 8 | Gate 4 (Video & Credits QA) |

**Quy tắc kênh video:** Chỉ tạo video qua Google Flow Web/Desktop. Không định tuyến video sang Gemini hoặc Muse. Nếu Flow chưa sẵn sàng, dừng và báo trạng thái.

---

## 2. Danh bạ AI Agents & Skills Chuyên trách

| Agent | Vai trò | Skill nguồn (`.agents/skills/...`) |
| :--- | :--- | :--- |
| **Orchestrator** | Điều phối trưởng & quản lý `PROJECT_STATE` | [sketchup-flow-workflow](.agents/skills/sketchup-flow-workflow/SKILL.md) |
| **Agent 1** | 3D Modeler & Camera Setup (SketchUp Ruby) | [sketchup-expert-3d-modeling](.agents/skills/sketchup-expert-3d-modeling/SKILL.md) |
| **Agent 2A** | Prompt Architect (DSLR 6 lớp + Vật liệu PBR) | [arch-render-prompt-pro](.agents/skills/arch-render-prompt-pro/SKILL.md) |
| **Agent 2B** | Multiview Consistency Director (4 Trụ cột) | [synchronized-multiview-arch-render](.agents/skills/synchronized-multiview-arch-render/SKILL.md) |
| **Agent 2C** | Urban Site Compositor (Ghép hiện trạng QCVN) | [sketchup-flow-urban-site-composite](.agents/skills/sketchup-flow-urban-site-composite/SKILL.md) |
| **Agent 3** | Google Flow Browser/PWA Operator | [sketchup-flow-multiview-render](.agents/skills/sketchup-flow-multiview-render/SKILL.md) |
| **Agent 4** | Visual QA & Arch Critic (4 Quality Gates) | [archviz-visual-qa-inspector](.agents/skills/archviz-visual-qa-inspector/SKILL.md) |
| **Agent 5** | ArchViz & Real Estate Video Director | [archviz-cinema-video-director](.agents/skills/archviz-cinema-video-director/SKILL.md) |
| **Agent 6** | Multi-Engine Channel Router (6 kênh AI) | [archviz-channel-router](.agents/skills/archviz-channel-router/SKILL.md) |
| **Agent 7** | Interior Lighting & Staging Stylist | [archviz-interior-staging-expert](.agents/skills/archviz-interior-staging-expert/SKILL.md) |
| **Agent 8** | Delivery & Post-Production Packager | [archviz-delivery-packager](.agents/skills/archviz-delivery-packager/SKILL.md) |

---

## 3. Giao thức Dữ liệu Chung (`PROJECT_STATE` & `PROJECT_DNA`)

Mọi Agent khi bàn giao công việc đều truyền qua các trường chuẩn sau:
- **`project_slug`**: Tên ngắn không dấu của dự án (dùng làm tiền tố tệp `outputs/`).
- **`track`**: `A | B | C | D | E`.
- **`target_channel`**: `gemini | gemini_app | flow | flow_app | chatgpt | chatgpt_app`.
- **`PROJECT_DNA`**:
  - `building_type`: Loại hình & phong cách kiến trúc.
  - `material_lock`: Danh sách vật liệu PBR bất biến cho toàn bộ các góc.
  - `SITE_CONTEXT_MAP`: Mô tả cố định Trái → Công trình chính → Phải → Tiền cảnh (không bao giờ đảo bên).
  - `lighting_lock`: Thời điểm nắng, hướng đổ bóng, nhiệt độ màu đèn nội/ngoại thất (`2700K–3000K`).
- **`master_hero_render`**: Đường dẫn ảnh Góc #1 đã đạt `VERDICT: PASS` (khóa làm `style_reference_path` cho các góc 2..N).
- **`qa_history`**: Danh sách kết quả kiểm định theo từng cổng, tối đa **3 lần thử lại/góc ảnh** và **2 lần thử lại/shot video**.

---

## 4. Quy tắc Khởi động & Khôi phục Lỗi (Recovery Protocol)

1. **Pre-Flight Check:**
   - Khi dùng Studio Web/MCP: kiểm tra `/api/status` hoặc `check_browser_status()`.
   - Khi thao tác SketchUp qua `sketchup-flow-render`: gọi `su_flow_status()` trước. Không gọi đồng thời hai MCP server SketchUp trên cổng `9876`.
2. **Xung đột & Treo kênh:**
   - Flow Desktop chạy cổng riêng `:9224` (`resolve_flow_desktop_cdp_url()`); ChatGPT Desktop chạy `:9223`; Chrome Debug chạy `:9222`.
   - Nếu kênh chính lỗi đăng nhập hoặc CAPTCHA: **dừng ngay**, mời người dùng thao tác trực tiếp trên cửa sổ trình duyệt, không tự vượt rào.
3. **Thất bại Quality Gate (`VERDICT: RETRY`):**
   - Bắt buộc qua **Agent 4 (`archviz-visual-qa-inspector`)** sinh *Targeted Patch Prompt* sửa đúng lỗi phát hiện, không chạy lặp mù prompt cũ.

---

## 5. Cơ chế Tự Tiến Hóa Liên Tục (Continuous Self-Evolution Loop)

Mọi Agent vận hành tuân thủ quy tắc tại [agent-self-evolution.md](.agents/rules/agent-self-evolution.md) và động cơ tự tiến hóa [core/self_evolution.py](core/self_evolution.py):
- **Ghi nhận tự động khi gặp lỗi / `VERDICT: RETRY`:** Trích xuất nguyên nhân gốc, lưu quy tắc chống tái lỗi vào `.agents/memory/learned_lessons.json` (khử trùng lặp theo `error_key`) và chèn phẫu thuật vào `SKILL.md` mục tiêu.
- **Tự động phòng ngừa cho các lượt sau:** `core/skills_loader.py` tự động nạp các `prompt_patch` đã tiến hóa (an toàn với bộ lọc Flow/Gemini) vào mọi prompt render tiếp theo.
- **Kiểm tra bộ nhớ tiến hóa:** Truy vấn `GET /api/evolution/lessons` trên PhuDong Studio hoặc đọc trực tiếp `.agents/memory/learned_lessons.json`.
