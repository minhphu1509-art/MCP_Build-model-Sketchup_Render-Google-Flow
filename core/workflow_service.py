"""Quy trình Render Đồng bộ Đa góc Tự chủ (Synchronized Multiview Pipeline)."""

import re
import time
from typing import Any, Callable, Dict, List, Optional

from core.camera_presets import build_architectural_json_prompt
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
    aspect_ratio: str = "16:9",
    image_size: str = "2K",
    has_site_context: bool = False,
    has_lighting_mood: bool = False,
) -> str:
    """
    Biên dịch JSON Prompt chuẩn 4 Trụ cột Đồng bộ (4-Pillar Consistency Standard)
    cho Key View (Góc #1) và các góc đồng bộ Dual-Reference (Góc #2..N).
    Mỗi ảnh SketchUp trong Sync Multiview đã có góc máy riêng nên giữ nguyên góc máy Ảnh 1
    và mô tả rõ vai trò góc camera trong JSON.
    """
    return build_architectural_json_prompt(
        prompt=user_prompt,
        camera_angle=view_label,
        has_input_image=True,
        has_style_reference=not is_key_view,
        has_site_context=has_site_context,
        has_lighting_mood=has_lighting_mood,
        aspect_ratio=aspect_ratio,
        image_size=image_size,
        sync_prompt_config=sync_prompt_config,
        is_key_view=is_key_view,
        force_preserve_source_camera=True,
        skill_directives=skill_directives,
    )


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
    compiled_key_prompt = build_sync_multiview_prompt(
        user_prompt=prompt,
        sync_prompt_config=sync_prompt_config,
        skill_directives=skill_directives,
        view_label=key_label,
        is_key_view=True,
        aspect_ratio=aspect_ratio,
        image_size=image_size,
        has_site_context=bool(site_context_reference_path),
        has_lighting_mood=bool(lighting_mood_reference_path),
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
                current_prompt = build_sync_multiview_prompt(
                    user_prompt=suggested,
                    sync_prompt_config=sync_prompt_config,
                    skill_directives=skill_directives,
                    view_label=key_label,
                    is_key_view=True,
                    aspect_ratio=aspect_ratio,
                    image_size=image_size,
                    has_site_context=bool(site_context_reference_path),
                    has_lighting_mood=bool(lighting_mood_reference_path),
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
        sync_prompt = build_sync_multiview_prompt(
            user_prompt=prompt,
            sync_prompt_config=sync_prompt_config,
            skill_directives=skill_directives,
            view_label=v_label,
            is_key_view=False,
            aspect_ratio=aspect_ratio,
            image_size=image_size,
            has_site_context=bool(site_context_reference_path),
            has_lighting_mood=bool(lighting_mood_reference_path),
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
