"""Quy trình Render Đồng bộ Đa góc Tự chủ (Synchronized Multiview Pipeline)."""

import re
import time
from typing import Any, Callable, Dict, List, Optional

from core.config import log_err
from core.gemini_service import render_arch_perspective, review_arch_render
from core.self_evolution import extract_and_evolve_from_review
from core.skills_loader import build_skill_prompt_directives


def _extract_retry_prompt(review_text: str) -> Optional[str]:
    """Trích xuất đoạn prompt tiếng Anh gợi ý trong phản hồi VERDICT: RETRY nếu có."""
    match = re.search(r'"([^"]{40,})"', review_text)
    if match:
        return match.group(1).strip()
    return None


def build_sync_multiview_prompt(
    user_prompt: str,
    sync_prompt_config: Optional[Dict[str, Any]] = None,
    skill_directives: str = "",
    view_label: Optional[str] = None,
    is_key_view: bool = True,
) -> str:
    """
    Biên dịch prompt chuẩn 4 Trụ cột Đồng bộ (4-Pillar Consistency Standard)
    cho Key View (Góc #1) và các góc đồng bộ Dual-Reference (Góc #2..N).
    """
    cfg = sync_prompt_config or {}
    parts: List[str] = []

    if is_key_view:
        parts.append(
            "MASTER HERO KEY VIEW (Image 1 — SketchUp 3D Model): Paint a photorealistic architectural photograph directly over the exact 3D geometry of Image 1. "
            "Keep 100% of the architectural lines, floor count, wall planes, rectangular or arched window/door shapes, balcony placements, "
            "cornice moldings, and rooftop canopy design from Image 1 without adding or modifying any structural details. "
            "Keep the exact camera angle, eye height, framing, and 3D vanishing points of Image 1."
        )
    else:
        view_note = f" ({view_label.strip()})" if (view_label and view_label.strip()) else ""
        parts.append(
            f"NEW CAMERA VIEWPOINT — PAINT DIRECTLY OVER THE SKETCHUP MODEL IN IMAGE 1{view_note}: "
            "The camera has physically moved to the DIFFERENT angle shown in the raw SketchUp 3D model of Image 1. "
            "Render directly over Image 1's exact building silhouette, facade orientation, corner position, eye height, distance, 3D vanishing lines, "
            "roofline, window/door openings, balcony positions, and architectural proportions pixel-for-pixel. "
            "IMAGE 2 IS A MATERIAL & LIGHTING SWATCH ONLY: Sample only the facade materials, stone/plaster colors, railing finish, sunlight direction, "
            "sky palette, and matching urban neighborhood style from Image 2, and rebuild the surrounding streets, sidewalks, trees, and attached neighbor buildings "
            "freshly aligned to Image 1's exact 3D perspective."
        )

    if is_key_view and view_label and view_label.strip():
        parts.append(f"Camera viewpoint: {view_label.strip()}.")

    building_type = (cfg.get("building_type") or "").strip()
    if building_type:
        parts.append(f"Project typology: {building_type}.")

    geometry_lock = (cfg.get("geometry_lock") or "").strip()
    if geometry_lock:
        parts.append(f"Pillar 1 — Geometry Lock: {geometry_lock}.")

    if cfg.get("tilt_shift", True):
        parts.append(
            "Vertical lines: Full-frame DSLR architectural tilt-shift lens with parallel vertical edges (2-point perspective)."
        )

    material_lock = (cfg.get("material_lock") or "").strip()
    if material_lock:
        parts.append(f"Pillar 2 — Primary Materials: {material_lock}.")

    context_map = (cfg.get("context_map") or "").strip()
    if context_map:
        parts.append(
            f"Pillar 3 — Left-to-Right Site Context Map (consistent left-to-right orientation across all views): {context_map}."
        )

    lighting_lock = (cfg.get("lighting_lock") or "").strip()
    if lighting_lock:
        parts.append(
            f"Pillar 4 — Lighting & Atmosphere (consistent sun angle and sky mood across all views): {lighting_lock}."
        )

    camera_style = (cfg.get("camera_style") or "").strip()
    if camera_style:
        parts.append(f"Photography look: {camera_style}.")

    if cfg.get("brand_new_clean", True):
        parts.append(
            "Surface condition: Brand-new freshly completed construction, crisp clean edges, realistic PBR micro-textures, natural photographic finish."
        )

    if cfg.get("strict_dual_ref_lock", True) and not is_key_view:
        parts.append(
            "Multi-angle continuity: Keep the exact building geometry and camera viewpoint of Image 1 while matching the material palette, time-of-day lighting, and coplanar urban streetscape of Image 2."
        )

    if user_prompt and user_prompt.strip():
        parts.append(f"Project details: {user_prompt.strip()}.")

    if cfg.get("no_watermark", True):
        parts.append(
            "Full-bleed edge-to-edge architectural photograph with clean unobstructed framing."
        )

    if skill_directives and skill_directives.strip():
        parts.append(skill_directives.strip())

    return " ".join(p for p in parts if p).strip()


def run_synchronized_multiview_pipeline(
    image_paths: List[str],
    prompt: str,
    aspect_ratio: str = "16:9",
    image_size: str = "2K",
    target: str = "gemini",
    auto_review: bool = True,
    max_retries: int = 1,
    selected_skills: Optional[List[str]] = None,
    site_context_reference_path: Optional[str] = None,
    lighting_mood_reference_path: Optional[str] = None,
    remove_watermark: bool = True,
    output_prefix: str = "sync_view",
    sync_prompt_config: Optional[Dict[str, Any]] = None,
    view_labels: Optional[List[str]] = None,
    inter_view_delay_seconds: int = 30,
    progress_cb: Optional[Callable[[str], None]] = None,
) -> dict:
    """
    Thực thi quy trình render đồng bộ nhiều góc SketchUp theo bộ Skills & Cấu hình Prompt chuẩn 4 Trụ cột:
    1. Render Góc 1 (Key View).
    2. (Tùy chọn) Tự thẩm định Góc 1 bằng review_arch_render (PASS / RETRY, thử lại tối đa max_retries lần).
    3. Dùng ảnh Góc 1 đạt chuẩn làm style_reference_path để render đồng bộ toàn bộ các góc 2..N.
    """
    if not image_paths:
        raise ValueError("Danh sách ảnh đầu vào trống. Hãy chọn ít nhất 1 ảnh góc.")

    def emit(msg: str) -> None:
        log_err(msg)
        if progress_cb:
            progress_cb(msg)

    skill_directives = build_skill_prompt_directives(selected_skills or [])
    labels = view_labels or []
    use_structured = bool(sync_prompt_config)
    base_prompt = f"{prompt.strip()} {skill_directives}".strip()
    safe_prefix = re.sub(r"[^0-9A-Za-z_\-]", "_", (output_prefix or "sync_view").strip()) or "sync_view"

    total_views = len(image_paths)
    results = []
    review_logs = []

    # BƯỚC 1: RENDER KEY VIEW (GÓC 1)
    key_input = image_paths[0]
    key_label = labels[0] if len(labels) > 0 else None
    compiled_key_prompt = (
        build_sync_multiview_prompt(
            user_prompt=prompt,
            sync_prompt_config=sync_prompt_config,
            skill_directives=skill_directives,
            view_label=key_label,
            is_key_view=True,
        )
        if use_structured
        else base_prompt
    )
    current_prompt = compiled_key_prompt
    key_render_path = None
    verdict_status = "SKIPPED"

    for attempt in range(max(0, int(max_retries)) + 1):
        suffix = "" if attempt == 0 else f"_retry{attempt}"
        emit(f"[Góc 1/{total_views}] Đang render Key View (lượt {attempt + 1})...")
        r1 = render_arch_perspective(
            prompt=current_prompt,
            input_image_path=key_input,
            site_context_reference_path=site_context_reference_path,
            lighting_mood_reference_path=lighting_mood_reference_path,
            output_filename=f"{safe_prefix}_01_key{suffix}.png",
            aspect_ratio=aspect_ratio,
            image_size=image_size,
            target=target,
            remove_watermark=remove_watermark,
        )
        key_render_path = r1["output_path"]

        normalized_target = (target or "gemini").strip().lower()
        if not auto_review or normalized_target != "gemini":
            if auto_review and normalized_target != "gemini":
                emit(
                    f"[Góc 1/{total_views}] Đang chạy trên kênh '{normalized_target}' — không tự mở tab Gemini Web để tránh lệch kênh; khóa trực tiếp Góc 1 làm Style Reference."
                )
                verdict_status = "SKIPPED_CHANNEL_ISOLATION"
            else:
                verdict_status = "SKIPPED"
            break

        emit(f"[Góc 1/{total_views}] Đang thẩm định chất lượng Key View (PASS/RETRY)...")
        verdict_text = review_arch_render(
            rendered_image_path=key_render_path,
            original_image_path=key_input,
        )
        review_logs.append({"attempt": attempt + 1, "text": verdict_text})

        if "VERDICT: PASS" in verdict_text.upper():
            verdict_status = "PASS"
            emit(f"[Góc 1/{total_views}] Key View đạt VERDICT: PASS! Khóa làm Style Reference.")
            break

        verdict_status = "RETRY"
        evolved = extract_and_evolve_from_review(
            verdict_text,
            selected_skills=selected_skills or [],
            sync_to_skill_md=True,
        )
        if evolved:
            skill_directives = build_skill_prompt_directives(selected_skills or [])
            emit(
                f"[Self-Evolution] Đã tự động cập nhật {len(evolved)} bài học chống tái lỗi vào bộ nhớ & SKILL.md."
            )
        if attempt < max_retries:
            suggested = _extract_retry_prompt(verdict_text)
            if suggested:
                current_prompt = (
                    build_sync_multiview_prompt(
                        user_prompt=suggested,
                        sync_prompt_config=sync_prompt_config,
                        skill_directives=skill_directives,
                        view_label=key_label,
                        is_key_view=True,
                    )
                    if use_structured
                    else f"{suggested} {skill_directives}".strip()
                )
            emit(f"[Góc 1/{total_views}] Nhận VERDICT: RETRY — tự động render lại với prompt tinh chỉnh...")
            time.sleep(2)
        else:
            emit(f"[Góc 1/{total_views}] Hết lượt thử lại, tiếp tục dùng ảnh Góc 1 tốt nhất làm Style Reference.")

    results.append(
        {
            "index": 1,
            "role": "key_view",
            "view_label": key_label,
            "input_path": key_input,
            "output_path": key_render_path,
            "verdict": verdict_status,
        }
    )

    # BƯỚC 2: RENDER ĐỒNG BỘ CÁC GÓC CÒN LẠI (2..N) DÙNG KEY VIEW LÀM STYLE REFERENCE
    for idx, view_input in enumerate(image_paths[1:], start=2):
        v_label = labels[idx - 1] if len(labels) >= idx else None
        emit(
            f"[Góc {idx}/{total_views}] Đang render đồng bộ"
            + (f" ({v_label})" if v_label else "")
            + " theo Style Reference từ Góc 1..."
        )
        sync_prompt = (
            build_sync_multiview_prompt(
                user_prompt=prompt,
                sync_prompt_config=sync_prompt_config,
                skill_directives=skill_directives,
                view_label=v_label,
                is_key_view=False,
            )
            if use_structured
            else (
                f"Same architectural building from the exact camera perspective of Image 1. "
                f"Strictly match the exact materials, facade colors, lighting direction, sky mood, "
                f"and landscape atmosphere of Image 2 (Key View style reference). {base_prompt}"
            )
        )
        if inter_view_delay_seconds > 0:
            emit(
                f"[Góc {idx}/{total_views}] Chờ {inter_view_delay_seconds}s để mô hình hoàn tất ảnh trước khi gửi góc tiếp theo..."
            )
            time.sleep(inter_view_delay_seconds)
        rn = render_arch_perspective(
            prompt=sync_prompt,
            input_image_path=view_input,
            style_reference_path=key_render_path,
            site_context_reference_path=site_context_reference_path,
            lighting_mood_reference_path=lighting_mood_reference_path,
            output_filename=f"{safe_prefix}_{idx:02d}_sync.png",
            aspect_ratio=aspect_ratio,
            image_size=image_size,
            target=target,
            remove_watermark=remove_watermark,
        )
        results.append(
            {
                "index": idx,
                "role": "synchronized_view",
                "view_label": v_label,
                "input_path": view_input,
                "style_reference_path": key_render_path,
                "output_path": rn["output_path"],
                "verdict": "SYNCED",
            }
        )

    emit(f"Hoàn tất quy trình Render Đồng bộ ({len(results)}/{total_views} góc)!")
    return {
        "status": "success",
        "total_views": total_views,
        "key_style_reference": key_render_path,
        "selected_skills": selected_skills or [],
        "compiled_key_prompt": compiled_key_prompt,
        "sync_prompt_config": sync_prompt_config,
        "views": results,
        "reviews": review_logs,
    }
