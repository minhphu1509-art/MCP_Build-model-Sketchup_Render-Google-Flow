import json
import time
from typing import Optional

from core.browser_cdp import (
    check_flow_desktop_status,
    fill_prompt_and_submit,
    launch_flow_desktop_app,
    open_cdp_page,
    resolve_flow_desktop_cdp_url,
    snapshot_large_image_srcs,
    upload_files_to_page,
    wait_and_download_new_image,
)
from core.camera_presets import build_architectural_json_prompt
from core.chatgpt_desktop import render_via_chatgpt_desktop
from core.config import CHATGPT_WEB_URL, CHROME_CDP_URL, FLOW_WEB_URL, GEMINI_WEB_URL, log_err
from core.gemini_desktop import render_via_gemini_desktop
from core.media import ALLOWED_IMAGE_EXTS, build_output_path, validate_image_file
from core.watermark_cleaner import clean_corner_watermark


def build_arch_config_directives(arch_config: Optional[dict]) -> str:
    """Chuyển đổi cấu hình đồ án kiến trúc từ Studio thành chỉ thị kỹ thuật chuẩn hóa."""
    if not arch_config or not isinstance(arch_config, dict):
        return ""
    parts = []
    building_type = str(arch_config.get("building_type") or "").strip()
    if building_type:
        parts.append(f"Building typology: {building_type}.")
    render_medium = str(arch_config.get("render_medium") or "").strip()
    if render_medium:
        parts.append(f"Presentation medium: {render_medium}.")
    focal_length = str(arch_config.get("focal_length") or "").strip()
    if focal_length:
        parts.append(f"Architectural lens optics: {focal_length}.")
    eye_level = str(arch_config.get("eye_level") or "").strip()
    if eye_level:
        parts.append(f"Camera elevation: {eye_level}.")
    if arch_config.get("tilt_shift", True):
        parts.append(
            "Strict 2-point architectural perspective with vertical tilt-shift correction (all vertical edges strictly parallel and plumb)."
        )
    weather = str(arch_config.get("weather") or "").strip()
    if weather:
        parts.append(f"Sky & weather atmosphere: {weather}.")
    entourage = str(arch_config.get("entourage") or "").strip()
    if entourage:
        parts.append(f"Greenery & human entourage: {entourage}.")
    fidelity = str(arch_config.get("geometry_fidelity") or "").strip()
    if fidelity:
        parts.append(f"Geometry fidelity: {fidelity}.")
    neg = str(arch_config.get("negative_prompt") or "").strip()
    if neg:
        parts.append(f"Strictly avoid: {neg}.")
    return " ".join(parts)


def _is_prebuilt_json_prompt(text: str) -> bool:
    """Kiểm tra xem prompt đầu vào đã là JSON prompt chuẩn kiến trúc chưa để tránh lồng JSON 2 lớp."""
    stripped = (text or "").strip()
    if not (stripped.startswith("{") and stripped.endswith("}")):
        return False
    try:
        parsed = json.loads(stripped)
        return isinstance(parsed, dict) and "camera_specification" in parsed and "task" in parsed
    except Exception:
        return False


def render_arch_perspective(
    prompt: str,
    input_image_path: Optional[str] = None,
    style_reference_path: Optional[str] = None,
    site_context_reference_path: Optional[str] = None,
    lighting_mood_reference_path: Optional[str] = None,
    output_filename: Optional[str] = None,
    aspect_ratio: str = "16:9",
    image_size: str = "2K",
    target: str = "gemini",
    remove_watermark: bool = True,
    timeout_seconds: int = 180,
    arch_config: Optional[dict] = None,
    camera_angle: Optional[str] = None,
    sync_prompt_config: Optional[dict] = None,
    is_key_view: bool = True,
    force_preserve_source_camera: bool = False,
    skill_directives: str = "",
) -> dict:
    """
    Render phối cảnh kiến trúc/nội thất trực tiếp qua trình duyệt Chrome / Desktop App
    (Gemini Web, Gemini Desktop, Google Flow Web/Desktop, ChatGPT Web/Desktop).
    Tự động đóng gói JSON Prompt chuẩn hóa có mô tả góc camera chi tiết & khóa đồng bộ
    tuyệt đối hình khối, đường nét, vật liệu, ánh sáng và bối cảnh công trình.
    """
    files_to_upload = []

    if input_image_path:
        files_to_upload.append(validate_image_file(input_image_path))
    if style_reference_path:
        files_to_upload.append(validate_image_file(style_reference_path))
    if site_context_reference_path:
        files_to_upload.append(validate_image_file(site_context_reference_path))
    if lighting_mood_reference_path:
        files_to_upload.append(validate_image_file(lighting_mood_reference_path))

    if _is_prebuilt_json_prompt(prompt):
        full_prompt = prompt.strip()
    else:
        full_prompt = build_architectural_json_prompt(
            prompt=prompt,
            camera_angle=camera_angle,
            has_input_image=bool(input_image_path),
            has_style_reference=bool(style_reference_path),
            has_site_context=bool(site_context_reference_path),
            has_lighting_mood=bool(lighting_mood_reference_path),
            aspect_ratio=aspect_ratio,
            image_size=image_size,
            arch_config=arch_config,
            sync_prompt_config=sync_prompt_config,
            is_key_view=is_key_view,
            force_preserve_source_camera=force_preserve_source_camera,
            skill_directives=skill_directives,
        )

    target_norm = target.strip().lower()
    use_desktop = target_norm in {"gemini_app", "gemini-desktop", "desktop"}
    use_chatgpt_app = target_norm in {"chatgpt_app", "chatgpt-desktop", "gpt_app", "gpt-desktop"}
    use_flow_app = target_norm in {"flow_app", "flow-desktop", "google_flow_desktop"}
    use_flow = target_norm == "flow" or use_flow_app
    use_chatgpt = target_norm in {"chatgpt", "chatgpt_web", "chatgpt-web", "gpt"}

    out_path = build_output_path(
        output_filename=output_filename,
        prefix="render",
        default_ext=".png",
        allowed_exts=ALLOWED_IMAGE_EXTS,
    )

    if use_desktop:
        saved_path = render_via_gemini_desktop(
            prompt=full_prompt,
            image_paths=files_to_upload,
            out_path=out_path,
            aspect_ratio=aspect_ratio,
            new_chat=False,
            timeout_seconds=timeout_seconds,
        )
        backend_label = "gemini-desktop"
    elif use_chatgpt_app:
        saved_path = render_via_chatgpt_desktop(
            prompt=full_prompt,
            image_paths=files_to_upload,
            out_path=out_path,
            aspect_ratio=aspect_ratio,
            new_chat=False,
            timeout_seconds=timeout_seconds,
        )
        backend_label = "chatgpt-desktop"
    else:
        selected_cdp_url = None
        if use_flow_app:
            if not check_flow_desktop_status().get("connected"):
                launch_flow_desktop_app(wait_seconds=12, force_open_window=True)
            selected_cdp_url = resolve_flow_desktop_cdp_url() or CHROME_CDP_URL
        if use_chatgpt:
            target_url = CHATGPT_WEB_URL
            match_hosts = ["chatgpt.com", "chat.openai.com"]
            navigate_if_found = False
            backend_label = "chatgpt-web"
        elif use_flow:
            target_url = FLOW_WEB_URL
            match_hosts = ["flow.google.com", "labs.google"]
            navigate_if_found = False
            backend_label = "flow-desktop" if use_flow_app else "flow-web"
        else:
            target_url = GEMINI_WEB_URL
            match_hosts = ["gemini.google.com"]
            navigate_if_found = True
            backend_label = "gemini-web"

        with open_cdp_page(
            target_url=target_url,
            match_hosts=match_hosts,
            cdp_url=selected_cdp_url,
            navigate_if_found=navigate_if_found,
        ) as page:
            before_srcs = snapshot_large_image_srcs(page)
            if files_to_upload:
                upload_files_to_page(page, files_to_upload)
                page.wait_for_timeout(1500)
                before_srcs |= snapshot_large_image_srcs(page)
            fill_prompt_and_submit(page, full_prompt)
            if use_flow:
                # Chờ 6 giây sau khi bấm Start generation để thumbnail ảnh tham chiếu trong card prompt mới
                # xuất hiện và được ghi nhận vào before_srcs, tránh tải nhầm ảnh đầu vào ở 0.0s.
                page.wait_for_timeout(6000)
                before_srcs |= snapshot_large_image_srcs(page)
            saved_path = wait_and_download_new_image(
                page=page,
                before_srcs=before_srcs,
                out_path=out_path,
                timeout_seconds=timeout_seconds,
            )

    watermark_cleaned = False
    if remove_watermark:
        try:
            clean_corner_watermark(saved_path)
            watermark_cleaned = True
        except Exception as exc:
            log_err(f"Cảnh báo: không thể xóa watermark ({exc})")

    return {
        "status": "success",
        "backend": backend_label,
        "output_path": str(saved_path.resolve()),
        "aspect_ratio": aspect_ratio,
        "image_size": image_size,
        "watermark_cleaned": watermark_cleaned,
    }


def _extract_last_gemini_response_text(page: object) -> str:
    """Đọc nội dung phản hồi văn bản mới nhất trên Gemini Web."""
    selectors = [
        "model-response .markdown",
        "message-content .markdown",
        ".response-container .markdown",
        "model-response",
    ]
    for sel in selectors:
        loc = page.locator(sel)
        count = loc.count()
        if count > 0:
            text = (loc.nth(count - 1).inner_text() or "").strip()
            if text:
                return text
    return ""


def review_arch_render(
    rendered_image_path: str,
    original_image_path: Optional[str] = None,
    requirements: str = (
        "Kiểm tra bám sát hình khối, chất liệu chân thực, "
        "ánh sáng tự nhiên và không có lỗi AI/watermark."
    ),
    timeout_seconds: int = 90,
) -> str:
    """
    Thẩm định chất lượng ảnh phối cảnh đối chiếu với ảnh thô SketchUp trực tiếp
    qua trình duyệt Chrome đã đăng nhập gemini.google.com (KHÔNG cần GEMINI_API_KEY).
    """
    files_to_upload = []
    if original_image_path:
        files_to_upload.append(validate_image_file(original_image_path))
    files_to_upload.append(validate_image_file(rendered_image_path))

    img_desc = (
        "Ảnh 1 là ảnh thô SketchUp gốc, Ảnh 2 là ảnh phối cảnh AI vừa render. "
        if original_image_path
        else "Ảnh đính kèm là ảnh phối cảnh AI cần kiểm duyệt. "
    )
    review_prompt = (
        f"{img_desc}Bạn là Kiến trúc sư trưởng thẩm định hồ sơ diễn họa. Yêu cầu: {requirements}. "
        "Đánh giá ngắn gọn, chấm điểm thang 10 cho 4 tiêu chí: "
        "(1) Bám sát hình khối & góc máy, (2) Vật liệu & chi tiết kiến trúc, "
        "(3) Ánh sáng & bối cảnh, (4) Độ sạch (không biến dạng, không watermark/chữ/logo). "
        "Kết thúc bằng đúng 1 trong 2 nhãn: 'VERDICT: PASS' (nếu mọi tiêu chí >= 8 và không sai hình khối) "
        "hoặc 'VERDICT: RETRY' kèm hướng dẫn chỉnh prompt tiếng Anh cụ thể để render lại."
    )

    with open_cdp_page(
        target_url=GEMINI_WEB_URL,
        match_hosts=["gemini.google.com"],
    ) as page:
        prev_text = _extract_last_gemini_response_text(page)
        upload_files_to_page(page, files_to_upload)
        fill_prompt_and_submit(page, review_prompt)

        start = time.monotonic()
        last_seen = ""
        stable_ticks = 0
        while time.monotonic() - start < timeout_seconds:
            page.wait_for_timeout(2000)
            current = _extract_last_gemini_response_text(page)
            if current and current != prev_text:
                if current == last_seen:
                    stable_ticks += 1
                    if stable_ticks >= 2 or "VERDICT:" in current:
                        log_err("Đã nhận phản hồi thẩm định từ Gemini Web.")
                        return current
                else:
                    last_seen = current
                    stable_ticks = 0

        if last_seen:
            return last_seen
        raise TimeoutError(
            f"Quá thời gian chờ ({timeout_seconds}s) phản hồi thẩm định từ Gemini Web."
        )
