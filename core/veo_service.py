import time
from typing import Optional

from core.browser_cdp import (
    check_flow_desktop_status,
    fill_prompt_and_submit,
    launch_flow_desktop_app,
    open_cdp_page,
    resolve_flow_desktop_cdp_url,
    snapshot_video_srcs,
    upload_files_to_page,
    wait_and_download_new_video,
)
from core.config import FLOW_WEB_URL
from core.media import ALLOWED_VIDEO_EXTS, build_output_path, validate_image_file


def generate_arch_video(
    prompt: str,
    first_frame_path: str,
    last_frame_path: Optional[str] = None,
    output_filename: Optional[str] = None,
    aspect_ratio: str = "16:9",
    duration_seconds: int = 8,
    target: str = "flow",
    poll_interval_seconds: int = 8,
    max_wait_seconds: int = 540,
) -> dict:
    """
    Tạo video chuyển động camera kiến trúc từ 1 ảnh (hoặc nội suy 2 ảnh đầu - cuối)
    trực tiếp qua Google Flow Web/Desktop. Chỉ chấp nhận các target Flow.
    """
    start_time = time.monotonic()
    files_to_upload = [validate_image_file(first_frame_path)]
    if last_frame_path:
        files_to_upload.append(validate_image_file(last_frame_path))

    target_norm = target.strip().lower()
    use_flow_app = target_norm in {"flow_app", "flow-desktop", "google_flow_desktop"}
    if target_norm not in {"flow", "flow_app", "flow-desktop", "google_flow_desktop"}:
        raise ValueError("Tạo video chỉ hỗ trợ Google Flow (target='flow' hoặc 'flow_app').")
    selected_cdp_url = None
    if use_flow_app:
        if not check_flow_desktop_status().get("connected"):
            launch_flow_desktop_app(wait_seconds=12, force_open_window=True)
        selected_cdp_url = resolve_flow_desktop_cdp_url()
    target_url = FLOW_WEB_URL
    match_hosts = ["flow.google.com", "labs.google"]

    interp_note = (
        "Smoothly interpolate camera motion from Image 1 (start frame) to Image 2 (end frame). "
        if last_frame_path
        else "Animate smoothly from the attached architectural image. "
    )
    full_prompt = (
        f"Create a {duration_seconds}-second {aspect_ratio} cinematic architectural video. "
        f"{interp_note}Physically accurate lighting and materials, stable geometry with natural camera motion. "
        f"Full-bleed clean architectural cinematography. Motion & scene: {prompt}"
    )

    out_path = build_output_path(
        output_filename=output_filename,
        prefix="video",
        default_ext=".mp4",
        allowed_exts=ALLOWED_VIDEO_EXTS,
    )

    with open_cdp_page(
        target_url=target_url,
        match_hosts=match_hosts,
        cdp_url=selected_cdp_url,
    ) as page:
        before_srcs = snapshot_video_srcs(page)
        upload_files_to_page(page, files_to_upload)
        fill_prompt_and_submit(page, full_prompt)
        saved_path = wait_and_download_new_video(
            page=page,
            before_srcs=before_srcs,
            out_path=out_path,
            poll_interval_seconds=poll_interval_seconds,
            max_wait_seconds=max_wait_seconds,
        )

    elapsed_total = round(time.monotonic() - start_time, 1)
    return {
        "status": "success",
        "backend": "flow-desktop" if use_flow_app else "flow-web",
        "output_path": str(saved_path.resolve()),
        "aspect_ratio": aspect_ratio,
        "duration_seconds": duration_seconds,
        "elapsed_seconds": elapsed_total,
    }
