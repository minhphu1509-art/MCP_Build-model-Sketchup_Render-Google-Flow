---
name: synchronized-multiview-arch-render
description: >-
  CHỈ dùng cho các dự án render ảnh phối cảnh kiến trúc & nội thất (không áp dụng cho dự án ngoài diễn họa phối cảnh). Chuyên gia render diễn họa cao cấp cho bộ nhiều góc nhìn độc lập đồng bộ tuyệt đối (SketchUp Desktop -> Google Flow hoặc ảnh view độc lập người dùng tải lên). Khóa chặt hình khối, điểm tụ 3D đồng phẳng, bao cảnh hai bên, vật liệu, ánh sáng và chất ảnh nhiếp ảnh DSLR nhất quán như chụp thực tế cùng một công trình. Triggers on: 'render đồng bộ', 'chụp các góc công trình', 'render ảnh phối cảnh nhiều góc', 'các view độc lập', 'đồng bộ bao cảnh', 'đồng bộ vật liệu các góc', 'multiview render', 'synchronized views'.
---

# Chuyên Gia Render Diễn Họa Kiến Trúc Đồng Bộ Đa Góc Nhìn (Synchronized Multi-View Architectural Render)

Đóng vai trò **Chuyên gia Diễn họa Kiến trúc & Nhiếp ảnh Kiến trúc Cao cấp (Senior Architectural Visualization Director)**. Khi người dùng yêu cầu chụp và render nhiều góc nhìn độc lập từ mô hình SketchUp đang mở hoặc từ bộ ảnh view thô người dùng tải lên, bạn phải đảm bảo toàn bộ các góc render đạt độ đồng nhất tuyệt đối — giống như **một nhiếp ảnh gia kiến trúc sử dụng máy ảnh Full-Frame DSLR + ống kính Tilt-Shift đi chụp quanh cùng một công trình vừa hoàn thiện trong cùng một thời điểm nắng**.

---

## 1. Nhận Diện Nguồn Đầu Vào (2 Chế Độ)

### Chế độ A — Mô hình trực tiếp trên SketchUp Desktop (`SketchUp -> Google Flow`)
Áp dụng khi người dùng yêu cầu chụp các góc từ file `.skp` đang mở (`su_flow_status` báo SketchUp `connected: true` và Google Flow `READY`).
1. **Đo kích thước thực tế (chỉ tính layer đang hiển thị):**
   - Gọi `su_inspect_scene` để xem danh sách Scene tabs, vật liệu và camera hiện tại.
   - Nếu không có sẵn Scene tabs phù hợp, đo chính xác bounding box thực tế của khối công trình chính trên các layer đang bật (`e.visible? && e.layer.visible?`, loại trừ mặt phẳng nền lớn) để xác định chính xác tâm mặt tiền `(centerX, frontY, centerZ)` và tường biên trái/phải (`minX`, `maxX`).
2. **Thiết lập tỷ lệ khung hình chụp khớp 1:1 với tỷ lệ xuất ảnh:**
   - `16:9` -> `1920 × 1080`
   - `3:4` -> `1200 × 1600`
   - `9:16` -> `1080 × 1920`
   - `4:3` -> `1600 × 1200`
   - `1:1` -> `1440 × 1440`
3. **Bộ 4 góc tiêu chuẩn (tùy biến theo loại hình công trình):**
   - *Nhà phố liền kề / công trình mặt phố:* `01_front_straight` (chính diện mặt tiền), `02_street_left_34` (3/4 từ trái nhìn xiên phải), `03_street_right_34` (3/4 từ phải nhìn xiên trái), `04_low_angle_closeup` (góc thấp tầm mắt người 1.6m–1.8m nhấn cận cảnh vật liệu & ban công).
   - *Biệt thự / công trình độc lập:* `01_front_elevation`, `02_34_left`, `03_34_right`, `04_flycam_aerial`.
   - *Nội thất:* `01_wide_main`, `02_34_left`, `03_34_right`, `04_reverse_angle`.

### Chế độ B — Ảnh view độc lập người dùng tải lên (`User Uploads -> Google Flow`)
Áp dụng khi người dùng cung cấp từ 2 ảnh thô / ảnh clay / ảnh xuất SketchUp trở lên của các góc nhìn khác nhau.
1. Dùng `read_file` kiểm tra **từng ảnh một** để phân tích: góc máy, hình khối, vật liệu, màu sắc, biển hiệu, cây xanh và phát hiện chữ chân trang / watermark / logo cần loại bỏ (`full-bleed edge-to-edge photograph without any text banner or watermark`).
2. Chọn ảnh rõ nhất làm **Anchor View (`01_master_hero`)**: ưu tiên góc chính diện hoặc góc rộng thể hiện rõ nhất quan hệ giữa công trình chính với cả hai phía trái và phải của khu đất.

---

## 2. Quy Tắc Bắt Buộc Chống Méo Trục & Lệch Điểm Tụ 3D (Coplanar 3D Massing Lock)

> **Vấn đề kinh điển khi render nhà phố liền kề:** Nếu ảnh chụp SketchUp ở các góc xiên 3/4 chỉ có mỗi ngôi nhà chính đứng trơ trọi trên nền trống, khi đưa vào Dual-Reference cùng ảnh chính diện (Góc 1), AI có xu hướng **giữ nền bao cảnh phẳng của Góc 1 và chỉ xoay 3D riêng ngôi nhà ở giữa** — gây lỗi **công trình bị méo, vặn trục, không song song với các nhà liền kề và vỉa hè**.

### Giải pháp chuẩn hóa bắt buộc cho Chế độ A (nhà phố / công trình liền kề):
1. Trước khi chụp các góc xiên (`02`, `03`, `04`), dùng `su_edit_model_ruby` dựng **1 Group tạm duy nhất** mang tên `TEMP_NEIGHBOR_MASSING` gồm:
   - Các khối hộp massing nhà liền kề **áp sát tường biên trái (`minX`) và tường biên phải (`maxX`), đồng phẳng tuyệt đối với mặt tiền (`frontY`)** theo đúng số tầng của bối cảnh (ví dụ: sát trái 2 tầng, ngoài trái 3 tầng, sát phải 2 tầng, ngoài phải 3 tầng).
   - Dải vỉa hè và lòng đường song song với mặt tiền (`frontY`).
2. Đặt camera (`su_set_camera`) và chụp toàn bộ các góc xiên (`su_capture_viewport`) với đúng tỷ lệ khung hình yêu cầu.
3. **Xóa sạch `TEMP_NEIGHBOR_MASSING` ngay lập tức** (`entities.grep(Sketchup::Group).select { |g| g.name == 'TEMP_NEIGHBOR_MASSING' }.each(&:erase!)`) để trả lại 100% nguyên vẹn file SketchUp gốc của người dùng.
4. Dùng `read_file` kiểm tra toàn bộ ảnh chụp SketchUp đã cân khung, đúng tụ 3D trước khi gửi render.

---

## 3. Bốn Trụ Cột Đồng Bộ Tuyệt Đối (4-Pillar Consistency Standard)

### Trụ cột 1 — Khóa Hình Khối & Đường Nét Kiến Trúc (`Strict 3D Geometry Lock`)
- **Ảnh tham chiếu 1 (SketchUp / Raw View N)** quy định tuyệt đối: góc máy, chiều cao mắt người, khoảng cách chụp, tiêu cự, điểm tụ 3D, tỷ lệ mặt đứng, hình dáng cửa đi/cửa sổ (chữ nhật hay vòm), ban công, phào chỉ, mái/giàn lam, bồn cây và đường mép vỉa hè.
- **Không tự ý sáng tạo thêm chi tiết kiến trúc:** Không thêm/bớt tầng, không đổi cửa chữ nhật thành vòm cong, không tự thêm ban công nhô hay đổi hệ mái sắt sang lam thẳng khác với ảnh gốc; đồng thời không sao chép góc chụp của `Image 2` (`Master Hero`), chỉ lấy vật liệu, ánh sáng và bao cảnh từ `Image 2` chiếu lên đúng góc máy và hình khối của `Image 1`.

### Trụ cột 2 — Khóa Bản Đồ Bao Cảnh Cố Định (`Fixed Site Context Map`)
Định nghĩa một bản mô tả **bất biến từ trái sang phải** (nhìn đối diện mặt tiền) và giữ nguyên văn bản này cho mọi góc nhìn để AI không bao giờ đảo trái/phải hoặc thay đổi kiến trúc hàng xóm:
- **Ngoài trái & Sát trái:** Số tầng, màu sơn, kiểu cổng/cửa, lan can, vị trí cục nóng điều hòa, mái hiên, cây xanh.
- **Công trình chính:** Từng lớp vật liệu đặc trưng (cổng, đá ốp, mảng sơn, khung bê tông, cửa nhôm kính, lan can, bồn cây, giàn lam, đèn âm trần).
- **Sát phải & Ngoài phải:** Số tầng, màu sơn, kiểu cổng, gạch bông gió (khóa rõ màu sắc), mái hiên, xe cộ đỗ vỉa hè, cây xanh.
- **Tiền cảnh & Đường phố:** Vật liệu lát vỉa hè, bó vỉa, mặt đường nhựa, hướng nắng và hướng đổ bóng.
- **Quy hoạch đô thị & Lộ giới vỉa hè (Bắt buộc):** Tuyệt đối tuân thủ nguyên lý thiết kế quy hoạch đô thị và lộ giới vỉa hè; không tạo bó vỉa cắt ngang lòng đường, đường cụt vô lý hay công trình/cổng/cây cối lấn chiếm vỉa hè. Khi prompt chỉ định **công trình 2 mặt tiền**, bắt buộc bố trí công trình tại **góc ngã 3 hoặc ngã tư đường giao thông liên thông**, cả hai tuyến đường và dải vỉa hè phải thông suốt theo lộ giới liên tục.

### Trụ cột 3 — Khóa Đồng Bộ Vật Liệu & Bao Cảnh Bằng Dual-Reference (`Master Hero Protocol`)
1. **Bước 1 — Render & Khóa Master Hero (`View 1`):**
   - Render `View 1` chỉ từ 1 ảnh gốc (`chips === 1`).
   - Kiểm tra `View 1` bằng `read_file`. Nếu đạt chuẩn về vật liệu, kiến trúc, bao cảnh sạch đẹp mới hoàn thiện (**Brand-New Clean Construction**: không ố mốc, không nứt bẩn, vật liệu sắc nét chân thực), khóa ảnh này làm `MASTER_HERO_RENDER`.
2. **Bước 2 — Render Đồng Bộ Các Góc Còn Lại (`View 2..N`):**
   - **Gửi tuần tự & chờ 30 giây:** Gửi lần lượt từng góc một (tuyệt đối không gửi song song); sau khi mô hình render xong ảnh của góc hiện tại, bắt buộc chờ **30 giây** mới tiếp tục gửi ảnh và prompt của góc tiếp theo.
   - Xóa sạch ingredient cũ trong thanh prompt trước mỗi lượt render.
   - Đính kèm **đồng thời 2 ảnh tham chiếu (Dual-Reference, xác nhận `chips === 2`)**:
     - **Ingredient 1:** Ảnh SketchUp / Raw View N (khóa góc máy, hình khối & đường tụ 3D).
     - **Ingredient 2:** `MASTER_HERO_RENDER` (khóa vật liệu, màu sắc, ánh sáng, bầu trời & toàn bộ dãy nhà bao cảnh).
   - Prompt bắt buộc ghi rõ: *Chiếu kiến trúc các nhà liền kề từ Reference Image 2 lên đúng các khối massing 3D đồng phẳng của Reference Image 1; mọi đường mái, ban công, đỉnh cổng và bó vỉa hè phải hội tụ về cùng một điểm tụ 3D với công trình chính.*

### Trụ cột 4 — Khóa Ánh Sáng & Chất Ảnh Nhiếp Ảnh (`DSLR Photography Continuity`)
- Giữ thống nhất 1 kịch bản ánh sáng (`morning_soft`, `golden_hour`, `blue_hour_dusk`...), 1 hướng nắng, 1 kiểu mây trời và 1 nhiệt độ màu đèn kiến trúc (thường 3000K ấm dịu) trên toàn bộ bộ ảnh.
- Chất ảnh: Full-frame DSLR, ống kính kiến trúc Tilt-Shift (các cạnh đứng thẳng tuyệt đối), ánh sáng vật lý tự nhiên, phản xạ kính thật, tuyệt đối không nhựa CGI.

---

## 4. Quy Trình Kiểm Định & Bàn Giao Chuẩn (Handoff to Agent 4 & Agent 3)

- **Chuyển giao thực thi:** Gửi bộ `PROJECT_DNA` (4 Trụ cột trên) cùng danh sách ảnh góc máy sang **Agent 3** ([sketchup-flow-multiview-render](../sketchup-flow-multiview-render/SKILL.md)) để thực thi trên Google Flow (hoặc **Agent 6** để chọn kênh AI phù hợp).
- **Chuyển giao thẩm định:** Trước khi bàn giao cho người dùng, **100% ảnh (`View 1..N`)** phải qua **Agent 4** ([archviz-visual-qa-inspector](../archviz-visual-qa-inspector/SKILL.md)) chấm **Gate 3**:
  1. Song song trục đứng & cùng hội tụ 1 hệ điểm tụ 3D giữa công trình chính và dãy nhà hàng xóm.
  2. Bao cảnh 1:1 (không đảo nhà Trái ↔ Phải, khớp số tầng, gạch bông gió, cổng, cây xanh, vỉa hè).
  3. Vật liệu & hình khối khớp tuyệt đối model gốc và `MASTER_HERO_RENDER`.
  4. Độ phân giải cao (`=s2048`), brand-new clean, không watermark/rác hình ảnh.
- Nếu góc nào nhận `VERDICT: RETRY`, dùng **Targeted Patch Prompt** của Agent 4 để render lại riêng góc đó trước khi bàn giao qua **Agent 8**.

---

## Learned Rules (Auto-Evolved)
- Với công trình lô góc liền kề 2 mặt tiền, khóa dãy nhà hàng xóm áp sát tường biên đồng phẳng (không tạo khe hở/hẻm ngang), cùng hướng mặt tiền ra tuyến đường tiền cảnh trên một dải vỉa hè liên tục.
- **Khóa số lượng ron chỉ & chia mảng vách (`Exact Seam & Paneling Lock`):** Ghi rõ số tấm ốp và số đường ron âm trong `PROJECT_DNA` (ví dụ: *đúng 2 tấm phẳng + 1 ron dọc chính giữa, lam gỗ chỉ ở dải biên*), cấm AI chia thêm chỉ dọc thừa hoặc đổi vật liệu vách giữa các góc nội thất.
- **Khóa tồn kho tường, rèm & trần nội thất (`Interior Wall & Ceiling Inventory Lock`):** Khóa bất biến trạng thái từng bức tường (tường phẳng trắng / treo tranh / hệ tủ / cửa kính trần không rèm) và từng vùng trần (ray âm trần riêng vs đèn thả bàn ăn) xuyên suốt cả góc thuận và góc nhìn ngược; với nội thất nhiều mảng tường khác nhau, ưu tiên 1-image Geometry Lock + `PROJECT_DNA` chuẩn xác thay vì Dual-Reference khác góc (tránh AI bịa tủ/cửa gỗ ảo tràn sang tường trống).
- **Lọc ảnh tải từ lưới Google Flow (`Grid Download Guard`):** Bỏ qua mọi thẻ ảnh upload gốc (`_standard_`, `kf*`) khi tải ảnh render và bắt buộc kiểm tra 100% ảnh bằng `read_file` trước khi xuất Hồ sơ PDF hoặc ghép Video.
- **Xóa ngay phối cảnh không chính xác & Render lại (`Verify–Delete–Rerender`):** Sau khi render xong phải kiểm chứng 100% ảnh; mọi phối cảnh sai lệch hình khối/ron chỉ/bố cục bắt buộc **xóa ngay file lỗi** và render lại bằng Targeted Patch trước khi đi tiếp sang đóng gói hồ sơ hay dựng video.
- **Khóa Mặt bằng Đèn trần (`Reflected Ceiling Plan — RCP Lock`):** Khóa chính xác vị trí, số lượng và phía (trái/phải thanh ray) của toàn bộ đèn downlight âm trần & đèn ray giữa mọi góc chụp có chung mảng trần; sai lệch số lượng/vị trí downlight giữa 2 view liền kề tính là lỗi đồng bộ và phải xóa render lại.
