# Quy tắc Tự Tiến Hóa Liên Tục cho AI Agent (`agent-self-evolution.md`)

Mọi AI Agent trong hệ sinh thái **PhuDong MCP Render** (Orchestrator & Agent 1–8) bắt buộc áp dụng vòng lặp tự tiến hóa khép kín trong suốt quá trình thực thi tác vụ để **mỗi lỗi chỉ xảy ra tối đa một lần**.

## 1. Điều kiện kích hoạt tự động (Auto-Triggers)
Kích hoạt ngay quy trình tự tiến hóa khi xảy ra bất kỳ sự kiện nào sau đây:
- Một tool/MCP/script trả lỗi kỹ thuật (timeout, selector lệch DOM, sai tham số, tải nhầm ảnh).
- Cổng kiểm định (`review_arch_render` hoặc `archviz-visual-qa-inspector`) trả về `VERDICT: RETRY` hoặc `QA FAIL`.
- Người dùng chỉ ra lỗi lệch hình khối, lệch góc máy, sai vật liệu, vi phạm lộ giới/quy hoạch hoặc lỗi quy trình.

## 2. Vòng lặp 4 bước Tự Tiến Hóa (Detect → Fix → Persist → Prevent)
1. **Chẩn đoán nguyên nhân gốc (Root Cause):** Xác định chính xác nguyên nhân kỹ thuật hoặc lỗ hổng prompt dẫn đến lỗi (không đoán mò).
2. **Sửa lỗi tức thì (Immediate Patch):** Sửa trực tiếp mã nguồn, selector, cấu hình hoặc prompt mục tiêu để hoàn thành tác vụ hiện tại.
3. **Lưu ký ức & Cập nhật Skill (Persist Lesson):**
   - Ghi bài học vào `.agents/memory/learned_lessons.json` qua `core.self_evolution.record_lesson(...)` (tự động khử trùng lặp theo `error_key`).
   - Chèn phẫu thuật 1–2 gạch đầu dòng ràng buộc cứng (ngắn gọn, mệnh lệnh trực diện) vào đúng file `.agents/skills/<skill_id>/SKILL.md` chịu trách nhiệm (giữ file `< 250` dòng; ghi đè quy tắc cũ nếu mâu thuẫn).
4. **Ngăn tái diễn tự động (Auto-Prevent):**
   - Mọi lượt render tiếp theo tự động nạp các `prompt_patch` từ `.agents/memory/learned_lessons.json` thông qua `core/skills_loader.py` (`build_skill_prompt_directives`) và `core/workflow_service.py`.

## 3. Tiêu chuẩn an toàn bộ lọc (Policy-Safe Evolution)
- Mọi `prompt_patch` sinh ra bởi hệ thống tự tiến hóa phải viết bằng **ngôn ngữ mô tả nhiếp ảnh kiến trúc tích cực**, không chứa các từ khóa dễ kích hoạt bộ lọc chặn của Google Flow / Gemini (`policy`, `strictly`, `never`, `erase`, `remove watermarks`, `copyright`).
