# Architect Design & Construction Reference Data (Dữ liệu Nguyên lý Kiến trúc & Cấu tạo)

> Reference data for `sketchup-expert-3d-modeling`. Enforce during Phase 1 (Spatial Program), Phase 3 (Detail Articulation), and Phase 5 (QA Audit).

## 1. Functional & Circulation Clearances (Nguyên lý Thiết kế & Giao thông)
- **Door Swing & Threshold Clearance**: Every door (`cửa đi`) MUST open onto a **flat, walkable floor/terrace slab** (`≥ 1.00 m` clear landing depth, `≥ door_width + 0.10 m` unobstructed width). NEVER place a sloped canopy, planter, column, stair riser, or railing intersecting a door leaf or threshold.
- **Headroom (`Thông thủy chiều cao`)**: Walkable paths, stairs, under-canopy entries, and carports MUST maintain `≥ 2.20 m` clear headroom (carport/gate `≥ 2.50 – 2.70 m`).
- **Safety Separation (`Lan can & Phân khu an toàn`)**: Any walkable terrace/balcony bordering a drop (`> 0.60 m`) or a **non-walkable skylight/glass canopy** MUST have a continuous railing (`H = 1.05 – 1.10 m`, bar gap `≤ 0.11 m`) or parapet curb separating the walkable deck from the glass void.
- **Window Sill & Lintel Logic**: Standard room window sill `0.85 – 1.00 m`; floor-to-ceiling sliding doors sit directly on finished floor (`+0.02 m` track threshold); transom/clerestory bands sit cleanly above door lintel (`2.20 – 2.60 m`) and below ceiling/beam soffit.

## 2. Construction & Tectonic Principles (Nguyên lý Cấu tạo Kiến trúc)
- **Structural Continuity & Load Path**: Every beam, pergola rail, canopy rafter, and handrail MUST terminate on a grounded post, column, or structural wall — **ZERO floating ends**. Cantilevered awnings/canopies (`ô văng`) without tie-rods stay within `0.80 – 1.50 m` projection and anchor directly into floor beams/slabs.
- **Slab–Glazing Separation**: NEVER run a continuous window/glass sheet through a floor slab, balcony slab, or spandrel beam. Split glazing strictly **below** the slab soffit and **above** the finished floor level (with a solid spandrel/curb at the slab zone).
- **Rainwater & Drainage Logic (`Thoát nước mái & ô văng`)**:
  - Sloped canopies (`mái kính`, `mái đón`) MUST slope **away from the building facade** (`5° – 15°`) toward a front gutter or drip edge — never trapping water against a wall/window.
  - Sloped roofs MUST use a mathematically planar surface (`z = a + b*x + c*y`) to prevent warped quads, recessed `0.30 – 0.50 m` behind parapet walls with proper flashing.
- **Flush Wall Boundaries (No Interpenetration)**: Canopies, rafters, slabs, and glazing frames MUST terminate flush against the **inner face** of flanking walls (`wall_inner_x`), never poking through or overlapping exterior wall skins.

## 3. Seamless Exterior Massing & Clean Topology (Khối 3D Sạch)
- **Monolithic Outer Shell**: Build continuous exterior walls (side walls, front portal, rear wall) as unified single-piece extrusions with openings punched cleanly. Tuck interior floor slabs **inside** the exterior wall thickness (`+wall_t` inset) so slab edges do not slice horizontal double-seams across exterior side walls.
- **Coplanar Cleanup**: Erase internal partition faces between merged coplanar walls and run a coplanar-edge cleanup pass (`2 parallel faces, same material`) so the 3D massing has zero stray seam lines.

## 4. Vietnamese Townhouse Typology Data (Dữ liệu Nhà phố 4m–6m)
| Parameter | Typical Standard (Meters) |
| :--- | :--- |
| Frontage width (`mặt tiền`) | `4.0 – 6.0 m` (common: `5.0 m`) |
| Front setback / courtyard (`sân trước`) | `2.5 – 3.5 m` (carport / motorbike zone + front gate portal) |
| Rear setback / skylight void (`sân sau / giếng trời`) | `1.0 – 2.0 m` (ventilation & natural light) |
| Ground floor height (`tầng 1`) | `3.4 – 3.9 m` (gate opening `H = 2.55 – 2.75 m`) |
| Upper floor heights (`tầng 2–3`) | `3.2 – 3.4 m` floor-to-floor |
| Rooftop stairwell (`tum thang`) | Height `2.4 – 2.8 m`, recessed from front facade |
| Exterior plaster / architectural concrete | Sunlit shadow setup: `Latitude 10°–21° N`, `TZOffset +7.0`, sun angled on front-3/4 facade |
