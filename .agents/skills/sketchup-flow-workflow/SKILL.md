---
name: sketchup-flow-workflow
description: >-
  Master AI workflow orchestrator coordinating end-to-end architectural and interior
  projects from SketchUp 3D modeling (`sketchup-expert-3d-modeling`), synchronized
  multi-view prompt engineering (`arch-render-prompt-pro`, `synchronized-multiview-arch-render`,
  `sketchup-flow-urban-site-composite`), Google Flow still rendering (`sketchup-flow-multiview-render`),
  to luxury architectural/interior/real-estate cinema video production (`archviz-cinema-video-director`),
  with live execution monitoring and mandatory 4-Gate visual QA inspection.
  Triggers on: 'điều phối workflow', 'chạy quy trình tổng', 'dựng hình và render',
  'quy trình sketchup google flow', 'workflow.md', 'kiểm tra và render trọn gói',
  'dựng hình render và làm video', 'orchestrate sketchup flow', 'full archviz pipeline',
  'end-to-end sketchup render'.
---

# SketchUp × Google Flow — Master AI Workflow Orchestrator

Kích hoạt skill này khi người dùng muốn **điều phối trọn gói hoặc giám sát chất lượng toàn trình** dự án kiến trúc/nội thất xuyên suốt các khâu: **Dựng hình 3D SketchUp → Viết Prompt Render Đồng bộ → Render trên Google Flow → Kiểm định tiến độ & Hình ảnh đầu ra**.

> **Tài liệu điều phối gốc (Source of Truth):** Luôn đọc và thực thi đúng theo [workflow.md](../../../workflow.md) tại thư mục gốc dự án.

---

## 1. Quy tắc Kích hoạt & Phân công AI Chuyên trách

Đóng vai **AI Điều phối trưởng (Orchestrator)**. Khi nhận yêu cầu:
1. Đọc [workflow.md](../../../workflow.md) để nắm đầy đủ Routing Matrix, `PROJECT_STATE`, giao thức Recovery và bộ 4 Quality Gates.
2. Phân loại dự án vào đúng Track (**Track A**: Full từ 0, **Track B**: `.skp` có sẵn, **Track C**: Ảnh thô đa góc, **Track D**: Ghép hiện trạng chuẩn quy hoạch, **Track E**: Video diễn họa).
3. Điều phối tuần tự (hoặc tách subagent bằng `invoke_subagent` khi tác vụ lớn) đội ngũ AI chuyên trách theo đúng các skill trong `.agents/skills/`:
   - **Agent 1 (3D Modeler):** đọc `.agents/skills/sketchup-expert-3d-modeling/SKILL.md`
   - **Agent 2 (Prompt & Context Architect):** đọc `.agents/skills/arch-render-prompt-pro/SKILL.md` + `.agents/skills/synchronized-multiview-arch-render/SKILL.md` (+ `.agents/skills/sketchup-flow-urban-site-composite/SKILL.md` nếu Track D, hoặc `.agents/skills/archviz-interior-staging-expert/SKILL.md` nếu nội thất)
   - **Agent 6 (Channel Router):** đọc `.agents/skills/archviz-channel-router/SKILL.md` để chọn đúng kênh trong 6 kênh (`gemini`, `gemini_app`, `flow`, `flow_app`, `chatgpt`, `chatgpt_app`)
   - **Agent 3 (Flow Operator):** đọc `.agents/skills/sketchup-flow-multiview-render/SKILL.md`
   - **Agent 4 (Visual QA Inspector):** đọc `.agents/skills/archviz-visual-qa-inspector/SKILL.md` kiểm định độc lập 100% ảnh viewport, ảnh render và khung hình video theo 4 Quality Gates.
   - **Agent 5 (ArchViz & Real Estate Video Director):** đọc `.agents/skills/archviz-cinema-video-director/SKILL.md` để sản xuất phim/video kiến trúc, nội thất, bất động sản từ bộ ảnh render đã `QA_PASS`.
   - **Agent 8 (Delivery Packager):** đọc `.agents/skills/archviz-delivery-packager/SKILL.md` để đóng gói, kiểm sạch watermark, xuất bảng so sánh Trước/Sau và bàn giao hồ sơ.

---

## 2. Quy trình Tóm tắt & 4 Cổng Chặn Bắt buộc (Hard Gates)

1. **Stage 0 — Pre-Flight**: Gọi `su_flow_status` xác minh SketchUp (`connected: true`) và Google Flow (`READY`). Khởi tạo `PROJECT_STATE` và checklist bằng `update_steps`.
2. **Stage 1 — 3D & Capture** → 🛑 **GATE 1 (Visual QA Viewport)**:
   - Dựng/sửa model chuẩn mét, 100% Group/Component, vật liệu semantic.
   - Với nhà phố liền kề: tạo `TEMP_NEIGHBOR_MASSING` khi chụp góc xiên 3/4, chụp xong **xóa sạch ngay lập tức**.
   - `read_file` kiểm tra mọi ảnh chụp trước khi sang Stage 2.
3. **Stage 2 — Prompt & DNA Lock** → 🛑 **GATE 2 (Prompt Audit)**:
   - Khóa bất biến `SITE_CONTEXT_MAP` (Trái/Phải cố định), `BRAND_NEW_CLEAN_MATERIALS`, `LIGHTING_ATMOSPHERE`, `DSLR_CAMERA_CONTINUITY`.
   - Viết prompt tiếng Anh 6 lớp + Geometry Lock + Negative Prompt cho từng góc.
4. **Stage 3 — Google Flow Render (BẮT BUỘC IMAGE-FIRST & AUTO-SWITCH MODE)** → 🛑 **GATE 3 (Visual QA Render)**:
   - **Quy tắc cứng**: Luôn kiểm tra & tự động chuyển đổi popup cài đặt Google Flow sang tab **`Image`** khi render ảnh phối cảnh (và chỉ chuyển sang tab **`Video`** ở Stage 3.3 sau khi người dùng đã duyệt ảnh phối cảnh). Tuyệt đối không tạo video trong khi tác vụ là render ảnh.
   - Render `View 1` (`chips === 1`, mode `Image`) → `read_file` và trình người dùng duyệt đạt chuẩn mới khóa làm `MASTER_HERO_RENDER` (**Gate 3A**).
   - Render đồng bộ `View 2..N` (`chips === 2`: Raw View N + `MASTER_HERO_RENDER`), tải full-res `=s2048` (`> 50 KB`). **Cấm truyền ảnh render góc khác làm `extra_reference_images` nếu tường tiền cảnh khác bố cục** (tránh AI bịa tủ từ góc này tràn sang tường trống/cửa sổ góc kia); luôn liệt kê tường minh mọi cửa sổ/cửa đi trên tường nền phải giữ thông thoáng.
   - `read_file` soi **100% ảnh render** theo tiêu chí: hình khối/điểm tụ 3D, đồng bộ bao cảnh 1:1 (không đảo trái/phải), đồng bộ vật liệu & ánh sáng, sạch nhiễu/watermark (+ 8 tiêu chí quy hoạch nếu Track D) (**Gate 3B/3C**).
   - Nếu bất kỳ góc nào **FAIL**: chẩn đoán nguyên nhân gốc, **XÓA NGAY file ảnh lỗi khỏi `outputs/`**, sửa camera/model/prompt và render lại tối đa **3 lần/góc** (không chạy mù lặp lại y hệt, không giữ lại ảnh lỗi trong thư mục bàn giao).
5. **Stage 3.3 — Cinema Video Production (Track E hoặc sau Gate 3)** → 🛑 **GATE 4 (Video & Credits QA)**:
   - Giao bộ ảnh `QA_PASS`, `PROJECT_DNA`, tỷ lệ (`16:9`/`9:16`) và hạn mức `max_credits` cho **Agent 5 (`archviz-cinema-video-director`)**.
   - Chuẩn hóa mọi keyframe video sang `.png` sạch đúng tỷ lệ đích (không đặt trong thư mục có dấu chấm `.`) trước khi gọi `su_flow_render_video`.
   - Lập Storyboard 3 hồi, ghép cặp keyframe chống morphing, chạy `su_flow_render_video` (`upscaled`), kiểm tra khung hình đầu–giữa–cuối (tối đa 2 lần retry/shot để tiết kiệm credits).
6. **Stage 4 — Delivery**:
   - Cập nhật `renders/<project>/compare.html`.
   - Bàn giao đầy đủ link `file:///` bấm được cho từng ảnh đạt chuẩn, các clip video `.mp4` (nếu có), `compare.html` và bảng tổng kết QA.
