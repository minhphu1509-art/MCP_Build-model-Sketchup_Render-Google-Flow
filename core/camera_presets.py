"""
Chuẩn hóa thông số góc Camera & Bộ biên dịch JSON Prompt cho Render Đa góc Kiến trúc.
Giải quyết triệt để lỗi AI render các góc 3/4 hoặc góc sâu bị trượt về góc chính diện,
đồng thời khóa đồng bộ 100% hình khối, vật liệu, ánh sáng và bối cảnh công trình.
"""

import json
import unicodedata
from typing import Any, Dict, List, Optional


CAMERA_PRESETS: Dict[str, Dict[str, Any]] = {
    "preserve_source": {
        "preset_id": "preserve_source",
        "camera_mode": "PRESERVE_SOURCE_CAMERA",
        "label_vi": "Mặc định theo ảnh gốc",
        "azimuth_angle": "Exact match to source image (0° deviation)",
        "elevation_level": "Exact match to source image eye height",
        "lens_optics": "Match source image focal length and 2-point architectural tilt-shift alignment",
        "camera_position": "Keep the exact camera position, distance, and viewing angle shown in Image 1.",
        "perspective_and_composition": (
            "Paint photorealistic architectural surfaces directly over Image 1's exact silhouette, "
            "framing, vanishing lines, and 3D perspective pixel-for-pixel."
        ),
        "visible_architectural_planes": "Exact same visible facade planes and proportions as Image 1.",
        "strict_camera_constraints": "DO NOT rotate, shift, zoom, or change the camera angle from Image 1.",
    },
    "front_elevation": {
        "preset_id": "front_elevation",
        "camera_mode": "RE_ANGLE_FROM_REFERENCE",
        "label_vi": "Góc chính diện mặt tiền công trình",
        "azimuth_angle": "0° straight-on perpendicular to the primary facade plane",
        "elevation_level": "Human eye level (1.6m - 1.7m above sidewalk)",
        "lens_optics": "24mm full-frame architectural tilt-shift lens, zero barrel distortion, strictly plumb vertical edges",
        "camera_position": (
            "Camera positioned directly across the street on the central axis of the building, "
            "facing straight-on perpendicular (90°) to the main front facade."
        ),
        "perspective_and_composition": (
            "Balanced symmetrical 1-point architectural elevation perspective. Horizontal facade lines "
            "(slabs, parapets, lintels, balconies) remain strictly horizontal and parallel to the frame; "
            "vertical structural lines remain 100% vertical and parallel."
        ),
        "visible_architectural_planes": (
            "Full unobstructed view of the entire main front facade from ground entrance to roofline, "
            "with balanced portions of the left and right neighboring context framing both sides."
        ),
        "strict_camera_constraints": (
            "Camera MUST be centered straight-on in front of the main facade. Do NOT angle diagonally."
        ),
    },
    "three_quarter_left": {
        "preset_id": "three_quarter_left",
        "camera_mode": "RE_ANGLE_FROM_REFERENCE",
        "label_vi": "Góc 3/4 bên trái mặt tiền công trình",
        "azimuth_angle": "-35° to -45° left oblique (camera positioned on the LEFT side looking diagonally RIGHT toward the building)",
        "elevation_level": "Human eye level (1.6m - 1.7m above sidewalk)",
        "lens_optics": "24mm - 28mm full-frame architectural tilt-shift lens, strict 2-point perspective with plumb vertical lines",
        "camera_position": (
            "Physically move the camera along the street/sidewalk to the LEFT of the building, "
            "standing at roughly 35°–45° off the facade normal and aiming diagonally toward the right across the front-left corner."
        ),
        "perspective_and_composition": (
            "Clear, unmistakable 2-point diagonal architectural perspective. The front-left corner of the building "
            "is closest to the camera and appears largest; the main front facade recedes clearly diagonally from the "
            "left foreground toward the right vanishing point. Balcony overhangs, loggia recesses, window reveals, "
            "and left-side depth are clearly visible in 3D relief."
        ),
        "visible_architectural_planes": (
            "Left-front corner in foreground, angled main front facade receding toward the right, "
            "visible 3D depth of left-facing returns/balconies, and natural left-to-right street perspective."
        ),
        "strict_camera_constraints": (
            "STRICTLY FORBIDDEN to render a straight-on frontal elevation or flat parallel facade. "
            "Even if Image 1 or Image 2 is frontal, you MUST physically reposition the camera to a true 35°–45° "
            "LEFT 3/4 oblique perspective where the main facade clearly recedes diagonally from left to right."
        ),
    },
    "three_quarter_right": {
        "preset_id": "three_quarter_right",
        "camera_mode": "RE_ANGLE_FROM_REFERENCE",
        "label_vi": "Góc 3/4 bên phải mặt tiền công trình",
        "azimuth_angle": "+35° to +45° right oblique (camera positioned on the RIGHT side looking diagonally LEFT toward the building)",
        "elevation_level": "Human eye level (1.6m - 1.7m above sidewalk)",
        "lens_optics": "24mm - 28mm full-frame architectural tilt-shift lens, strict 2-point perspective with plumb vertical lines",
        "camera_position": (
            "Physically move the camera along the street/sidewalk to the RIGHT of the building, "
            "standing at roughly 35°–45° off the facade normal and aiming diagonally toward the left across the front-right corner."
        ),
        "perspective_and_composition": (
            "Clear, unmistakable 2-point diagonal architectural perspective. The front-right corner of the building "
            "is closest to the camera and appears largest; the main front facade recedes clearly diagonally from the "
            "right foreground toward the left vanishing point. Balcony overhangs, loggia recesses, window reveals, "
            "and right-side depth are clearly visible in 3D relief."
        ),
        "visible_architectural_planes": (
            "Right-front corner in foreground, angled main front facade receding toward the left, "
            "visible 3D depth of right-facing returns/balconies, and natural right-to-left street perspective."
        ),
        "strict_camera_constraints": (
            "STRICTLY FORBIDDEN to render a straight-on frontal elevation or flat parallel facade. "
            "Even if Image 1 or Image 2 is frontal, you MUST physically reposition the camera to a true 35°–45° "
            "RIGHT 3/4 oblique perspective where the main facade clearly recedes diagonally from right to left."
        ),
    },
    "deep_left": {
        "preset_id": "deep_left",
        "camera_mode": "RE_ANGLE_FROM_REFERENCE",
        "label_vi": "Góc sâu bên trái mặt tiền chính của công trình",
        "azimuth_angle": "-60° to -70° deep oblique raking angle from far LEFT along the street corridor looking sharply RIGHT across the main facade",
        "elevation_level": "Human eye level (1.6m above sidewalk)",
        "lens_optics": "24mm full-frame architectural tilt-shift lens, dramatic 2-point street-corridor perspective with strictly plumb vertical lines",
        "camera_position": (
            "Physically move the camera FAR to the LEFT along the sidewalk/street plane (60°–70° off the facade normal), "
            "looking steeply and deeply down the street corridor across the main front facade toward the right."
        ),
        "perspective_and_composition": (
            "Dramatic steep oblique raking perspective with strong architectural foreshortening along the main facade "
            "receding sharply from the left foreground deep into the right background. Projecting architectural elements "
            "(cantilevered balconies, canopies, louvers, cornices, recessed loggias, fins) exhibit bold 3D depth and "
            "layering. Foreground left sidewalk, street curb, trees, and adjacent facade edge lead the viewer's eye "
            "deeply along the frontage."
        ),
        "visible_architectural_planes": (
            "Steeply foreshortened main front facade sweeping from left-foreground to right-distance, "
            "pronounced 3D side relief of all protruding facade layers, and deep streetscape corridor perspective."
        ),
        "strict_camera_constraints": (
            "STRICTLY FORBIDDEN to render a straight-on frontal view or a mild 30° 3/4 view. "
            "This MUST be a deep, steep 60°–70° oblique raking perspective from the far LEFT side of the main facade "
            "with strong foreshortening and dramatic 3D architectural relief."
        ),
    },
    "deep_right": {
        "preset_id": "deep_right",
        "camera_mode": "RE_ANGLE_FROM_REFERENCE",
        "label_vi": "Góc sâu bên phải mặt tiền chính của công trình",
        "azimuth_angle": "+60° to +70° deep oblique raking angle from far RIGHT along the street corridor looking sharply LEFT across the main facade",
        "elevation_level": "Human eye level (1.6m above sidewalk)",
        "lens_optics": "24mm full-frame architectural tilt-shift lens, dramatic 2-point street-corridor perspective with strictly plumb vertical lines",
        "camera_position": (
            "Physically move the camera FAR to the RIGHT along the sidewalk/street plane (60°–70° off the facade normal), "
            "looking steeply and deeply down the street corridor across the main front facade toward the left."
        ),
        "perspective_and_composition": (
            "Dramatic steep oblique raking perspective with strong architectural foreshortening along the main facade "
            "receding sharply from the right foreground deep into the left background. Projecting architectural elements "
            "(cantilevered balconies, canopies, louvers, cornices, recessed loggias, fins) exhibit bold 3D depth and "
            "layering. Foreground right sidewalk, street curb, trees, and adjacent facade edge lead the viewer's eye "
            "deeply along the frontage."
        ),
        "visible_architectural_planes": (
            "Steeply foreshortened main front facade sweeping from right-foreground to left-distance, "
            "pronounced 3D side relief of all protruding facade layers, and deep streetscape corridor perspective."
        ),
        "strict_camera_constraints": (
            "STRICTLY FORBIDDEN to render a straight-on frontal view or a mild 30° 3/4 view. "
            "This MUST be a deep, steep 60°–70° oblique raking perspective from the far RIGHT side of the main facade "
            "with strong foreshortening and dramatic 3D architectural relief."
        ),
    },
    "aerial_bird_eye": {
        "preset_id": "aerial_bird_eye",
        "camera_mode": "RE_ANGLE_FROM_REFERENCE",
        "label_vi": "Góc chim bay toàn cảnh công trình từ trên cao",
        "azimuth_angle": "35° to 45° oblique aerial azimuth",
        "elevation_level": "Elevated drone/aerial vantage point 20m - 35m above street level, pitched downward -35° to -45°",
        "lens_optics": "24mm - 35mm architectural drone photography lens, crisp deep focus across foreground and urban background",
        "camera_position": (
            "Elevated aerial drone camera high above the street and neighboring rooftops, "
            "looking diagonally downward onto the entire building massing and site."
        ),
        "perspective_and_composition": (
            "High-angle 3/4 bird's-eye architectural overview clearly revealing the rooftop layout, "
            "parapet, terrace/canopy, upper-to-lower facade articulation, street frontage, sidewalk, "
            "and surrounding urban context in true cohesive 3D scale."
        ),
        "visible_architectural_planes": (
            "Roof plane, upper terraces, main facade seen from above, visible side massing, "
            "and cohesive surrounding streetscape and neighboring roofs."
        ),
        "strict_camera_constraints": (
            "STRICTLY FORBIDDEN to render an eye-level street shot. "
            "MUST be an elevated high-angle bird's-eye drone photograph looking down at the building and roof."
        ),
    },
}


def _fold_text(text: str) -> str:
    """Chuẩn hóa chuỗi không dấu chữ thường để nhận diện chính xác tên góc máy tiếng Việt/Anh."""
    raw = (text or "").strip().lower().replace("đ", "d")
    norm = unicodedata.normalize("NFD", raw)
    return "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")


def resolve_camera_angle_spec(
    camera_angle: Optional[str],
    force_preserve_source: bool = False,
) -> Dict[str, Any]:
    """Ánh xạ mô tả góc camera người dùng chọn sang thông số hình học & quang học chuẩn hóa."""
    raw_label = (camera_angle or "").strip()
    if force_preserve_source or not raw_label:
        spec = dict(CAMERA_PRESETS["preserve_source"])
        if raw_label:
            spec["requested_label"] = raw_label
        return spec

    folded = _fold_text(raw_label)

    if any(k in folded for k in ("mac dinh", "anh goc", "preserve exact", "preserve original", "original camera")):
        spec = dict(CAMERA_PRESETS["preserve_source"])
        spec["requested_label"] = raw_label
        return spec

    if ("sau" in folded or "deep" in folded or "oblique" in folded or "raking" in folded) and (
        "trai" in folded or "left" in folded
    ):
        spec = dict(CAMERA_PRESETS["deep_left"])
        spec["requested_label"] = raw_label
        return spec

    if ("sau" in folded or "deep" in folded or "oblique" in folded or "raking" in folded) and (
        "phai" in folded or "right" in folded
    ):
        spec = dict(CAMERA_PRESETS["deep_right"])
        spec["requested_label"] = raw_label
        return spec

    if ("3/4" in folded or "ba phan tu" in folded) and ("trai" in folded or "left" in folded):
        spec = dict(CAMERA_PRESETS["three_quarter_left"])
        spec["requested_label"] = raw_label
        return spec

    if ("3/4" in folded or "ba phan tu" in folded) and ("phai" in folded or "right" in folded):
        spec = dict(CAMERA_PRESETS["three_quarter_right"])
        spec["requested_label"] = raw_label
        return spec

    if any(k in folded for k in ("chim bay", "tu tren cao", "aerial", "bird-eye", "bird eye", "drone", "toan canh tren cao")):
        spec = dict(CAMERA_PRESETS["aerial_bird_eye"])
        spec["requested_label"] = raw_label
        return spec

    if any(k in folded for k in ("chinh dien", "front elevation", "straight-on", "straight on")):
        spec = dict(CAMERA_PRESETS["front_elevation"])
        spec["requested_label"] = raw_label
        return spec

    # Góc tùy chỉnh do người dùng nhập tự do
    return {
        "preset_id": "custom_angle",
        "camera_mode": "RE_ANGLE_FROM_REFERENCE",
        "requested_label": raw_label,
        "azimuth_angle": f"Positioned specifically to satisfy: {raw_label}",
        "elevation_level": "Appropriate architectural camera height for the requested viewpoint",
        "lens_optics": "Full-frame architectural tilt-shift lens with plumb vertical lines (2-point perspective)",
        "camera_position": (
            f"Physically reposition and rotate the virtual camera to achieve the exact requested viewpoint: '{raw_label}'."
        ),
        "perspective_and_composition": (
            f"Compose the architectural photograph strictly from the requested camera perspective ('{raw_label}') "
            "with realistic 3D spatial foreshortening and depth."
        ),
        "visible_architectural_planes": (
            "Show the exact architectural facades, details, and spatial depth that become visible from this specific camera position."
        ),
        "strict_camera_constraints": (
            f"DO NOT remain locked to the reference image's original camera angle if it differs from '{raw_label}'. "
            "You MUST physically move the camera to match the requested viewpoint while preserving 100% of the building's design."
        ),
    }


def _extract_arch_config_dict(arch_config: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Chuẩn hóa arch_config thành dictionary sạch để nhúng trực tiếp vào JSON prompt."""
    if not arch_config or not isinstance(arch_config, dict):
        return {}
    out: Dict[str, Any] = {}
    mapping = {
        "building_type": "building_typology",
        "render_medium": "presentation_medium",
        "focal_length": "lens_focal_length",
        "eye_level": "camera_eye_level",
        "weather": "sky_and_weather",
        "entourage": "greenery_and_entourage",
        "geometry_fidelity": "geometry_fidelity",
    }
    for src_key, dst_key in mapping.items():
        val = str(arch_config.get(src_key) or "").strip()
        if val:
            out[dst_key] = val
    if arch_config.get("tilt_shift", True):
        out["vertical_correction"] = "Strict 2-point architectural tilt-shift (all vertical edges strictly parallel and plumb)"
    return out


def build_architectural_json_prompt(
    prompt: str,
    camera_angle: Optional[str] = None,
    has_input_image: bool = False,
    has_style_reference: bool = False,
    has_site_context: bool = False,
    has_lighting_mood: bool = False,
    aspect_ratio: str = "16:9",
    image_size: str = "2K",
    arch_config: Optional[Dict[str, Any]] = None,
    sync_prompt_config: Optional[Dict[str, Any]] = None,
    is_key_view: bool = True,
    force_preserve_source_camera: bool = False,
    skill_directives: str = "",
) -> str:
    """
    Biên dịch JSON Prompt chuẩn hóa gửi sang các mô hình AI Render (Gemini / Google Flow / ChatGPT).
    Tách bạch rõ 2 chế độ camera:
    - RE_ANGLE_FROM_REFERENCE: Di chuyển/xoay camera ảo sang đúng góc yêu cầu (chính diện, 3/4 trái/phải, sâu trái/phải, chim bay...)
      nhưng khóa tuyệt đối 100% hình khối, đường nét, vật liệu, ánh sáng & bối cảnh công trình.
    - PRESERVE_SOURCE_CAMERA: Khóa nguyên góc máy của Ảnh 1 (dùng cho chế độ 'Mặc định theo ảnh gốc' hoặc Sync Multiview nhiều ảnh SketchUp).
    """
    cam_spec = resolve_camera_angle_spec(
        camera_angle=camera_angle,
        force_preserve_source=force_preserve_source_camera,
    )
    re_angle_mode = cam_spec.get("camera_mode") == "RE_ANGLE_FROM_REFERENCE"

    # Ánh xạ vai trò chính xác cho từng ảnh đính kèm theo đúng thứ tự upload
    ref_roles: Dict[str, Any] = {}
    img_idx = 0

    if has_input_image:
        img_idx += 1
        if re_angle_mode:
            ref_roles[f"image_{img_idx}"] = {
                "role": "ARCHITECTURAL_DESIGN_AND_GEOMETRY_MASTER",
                "instruction": (
                    f"Image {img_idx} defines the EXACT 3D building design to render. "
                    "Preserve 100% of its architectural identity: exact floor count, massing, structural grid, "
                    "facade lines, window/door shapes and rhythm, balcony depth, railings, moldings, canopies, and roofline. "
                    "HOWEVER, DO NOT copy Image 1's camera angle pixel-for-pixel — you MUST physically reposition and rotate "
                    "the virtual camera to the NEW viewpoint defined in `camera_specification`."
                ),
            }
        else:
            ref_roles[f"image_{img_idx}"] = {
                "role": "PRIMARY_CANVAS_AND_CAMERA_BLUEPRINT",
                "instruction": (
                    f"Image {img_idx} is the 3D SketchUp/source blueprint. Paint photorealistic architectural surfaces "
                    f"directly over Image {img_idx}'s exact camera viewpoint, building rotation, visible facade sides, "
                    "silhouette, floor count, window/door openings, and 3D vanishing lines pixel-for-pixel."
                ),
            }

    if has_style_reference:
        img_idx += 1
        if re_angle_mode:
            ref_roles[f"image_{img_idx}"] = {
                "role": "MULTIVIEW_CONSISTENCY_AND_MATERIAL_SYNC_MASTER",
                "instruction": (
                    f"Image {img_idx} is the ALREADY-RENDERED Key View of THIS EXACT SAME BUILDING from another angle. "
                    "Synchronize 100% of the exterior materials, plaster/stone/wood/metal colors, glass reflections, "
                    "sunlight direction, sky mood, street paving, trees, and left/right neighboring buildings from "
                    f"Image {img_idx} so both images unmistakably belong to the same photoshoot of one building. "
                    f"CRITICAL: DO NOT copy Image {img_idx}'s camera angle — strictly render from `camera_specification`."
                ),
            }
        else:
            ref_roles[f"image_{img_idx}"] = {
                "role": "MATERIAL_LIGHTING_AND_CONTEXT_SWATCH_ONLY",
                "instruction": (
                    f"Image {img_idx} is the Key View reference for material, lighting, and context synchronization ONLY. "
                    f"Sample the exact facade materials, colors, railing finish, sunlight direction, sky palette, and "
                    f"matching urban neighborhood style from Image {img_idx}, and project them freshly onto the exact "
                    "3D geometry and camera perspective of Image 1."
                ),
            }

    if has_site_context:
        img_idx += 1
        ref_roles[f"image_{img_idx}"] = {
            "role": "REAL_SITE_AND_URBAN_CONTEXT_REFERENCE",
            "instruction": (
                f"Image {img_idx} is the REAL SITE & URBAN CONTEXT REFERENCE. Composite the building naturally into "
                "this exact street and neighborhood context. Strictly respect road boundary and setback regulations "
                "(lộ giới), do NOT encroach onto the public sidewalk (không lấn chiếm vỉa hè), and harmonize scale "
                "and floor heights with neighboring buildings."
            ),
        }

    if has_lighting_mood:
        img_idx += 1
        ref_roles[f"image_{img_idx}"] = {
            "role": "LIGHTING_AND_ATMOSPHERE_MOOD_REFERENCE",
            "instruction": (
                f"Image {img_idx} is the LIGHTING & ATMOSPHERE MOOD REFERENCE. Replicate its sun angle, shadow softness, "
                "color temperature, sky gradient, and photographic exposure mood consistently."
            ),
        }

    # Khóa đồng bộ 4 trụ cột kiến trúc
    sync_cfg = sync_prompt_config or {}
    consistency_lock: Dict[str, Any] = {
        "building_geometry_and_massing": (
            (sync_cfg.get("geometry_lock") or "").strip()
            or "Strict 100% architectural geometry lock: identical floor count, facade grid, proportions, "
               "window/door shapes, balconies, cornices, canopies, and roofline across every camera angle."
        ),
        "materials_and_color_palette": (
            (sync_cfg.get("material_lock") or "").strip()
            or "100% identical exterior materials, plaster/stone/concrete/wood/metal finishes, railing tones, "
               "and glass reflections across all views of this building."
        ),
        "environment_and_site_context": (
            (sync_cfg.get("context_map") or "").strip()
            or "100% synchronized urban/site context: identical left and right neighboring buildings "
               "(maintaining true 3D left-right spatial continuity as the camera orbits), identical street, "
               "sidewalk paving, trees, and background skyline."
        ),
        "lighting_and_sky_atmosphere": (
            (sync_cfg.get("lighting_lock") or "").strip()
            or "100% consistent time of day, sunlight direction, shadow orientation, color temperature, "
               "and sky/cloud atmosphere across every angle."
        ),
    }

    arch_block = _extract_arch_config_dict(arch_config)
    if sync_cfg.get("building_type"):
        arch_block.setdefault("building_typology", str(sync_cfg["building_type"]).strip())
    if sync_cfg.get("camera_style"):
        arch_block["photography_style"] = str(sync_cfg["camera_style"]).strip()
    if sync_cfg.get("brand_new_clean", True):
        arch_block.setdefault(
            "surface_condition",
            "Brand-new freshly completed construction, crisp clean edges, authentic PBR micro-textures, zero CGI plastic look",
        )

    negative_constraints: List[str] = [
        "No watermarks, no text, no logos, no borders, no split-screen collages",
        "No CGI plastic look, no distorted or converging vertical architectural edges",
        "Do NOT alter the building's floor count, facade geometry, window/door layout, or architectural style",
        "Do NOT change materials, colors, lighting mood, or surrounding neighborhood context between angles",
    ]
    if re_angle_mode and cam_spec.get("preset_id") not in {"front_elevation", "preserve_source"}:
        negative_constraints.insert(
            0,
            "CRITICAL: Do NOT output a flat straight-on frontal elevation; strictly obey the angled perspective in camera_specification",
        )
    if arch_config and str(arch_config.get("negative_prompt") or "").strip():
        negative_constraints.append(str(arch_config["negative_prompt"]).strip())

    execution_priority = (
        [
            "1. CAMERA ANGLE FIRST: Strictly obey `camera_specification` — physically move/rotate the camera to the exact requested angle and perspective.",
            "2. ARCHITECTURAL IDENTITY LOCK: Preserve 100% of the building's exact massing, structural lines, proportions, openings, balconies, roofline, and materials.",
            "3. FULL SCENE SYNCHRONIZATION: Maintain 100% consistent neighboring buildings (true 3D left-right placement), streetscape, trees, lighting direction, and sky mood across all views.",
        ]
        if re_angle_mode
        else [
            "1. PIXEL-ACCURATE GEOMETRY & CAMERA LOCK: Render directly over Image 1's exact 3D SketchUp geometry, silhouette, and camera perspective.",
            "2. MATERIAL & LIGHTING SYNCHRONIZATION: Match 100% of materials, colors, lighting direction, and urban context across all views.",
            "3. PHOTOREALISTIC ARCHITECTURAL FINISH: Authentic PBR materials, natural global illumination, full-bleed edge-to-edge photography.",
        ]
    )

    payload: Dict[str, Any] = {
        "task": "ARCHITECTURAL_MULTIVIEW_PHOTOREALISTIC_RENDER",
        "view_role": "KEY_VIEW" if is_key_view else "SYNCHRONIZED_ANGLE_VIEW",
        "execution_priority": execution_priority,
        "output_format": {
            "aspect_ratio": aspect_ratio,
            "quality": image_size,
            "style": "Photorealistic DSLR architectural photography, physically accurate PBR materials, natural global illumination",
            "framing": "Full-bleed edge-to-edge unobstructed architectural photograph",
        },
        "camera_specification": cam_spec,
        "reference_images_roles": ref_roles,
        "architectural_consistency_lock": consistency_lock,
    }

    if arch_block:
        payload["architectural_config"] = arch_block

    clean_user_prompt = (prompt or "").strip()
    if clean_user_prompt:
        payload["design_specification"] = clean_user_prompt

    if skill_directives and skill_directives.strip():
        payload["skill_directives"] = skill_directives.strip()

    payload["negative_constraints"] = negative_constraints

    # Xuất JSON gọn 1 dòng (không chứa ký tự xuống dòng \n) để dán an toàn vào ProseMirror (Google Flow)
    # cũng như Gemini Web/Desktop và ChatGPT mà không bị tách dòng hay vượt giới hạn ký tự.
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
