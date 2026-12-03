import inspect
from typing import Optional

from fastmcp import FastMCP

from core.browser_cdp import check_cdp_status as _check_cdp_status
from core.config import log_err
from core.dispatch_bridge import (
    get_dispatch as _get_dispatch,
    update_dispatch_status as _update_dispatch_status,
)
from core.gemini_service import (
    render_arch_perspective as _render_arch_perspective,
    review_arch_render as _review_arch_render,
)
from core.media import list_workspace_files as _list_workspace_files
from core.veo_service import generate_arch_video as _generate_arch_video

mcp = FastMCP("gemini-arch-studio")


@mcp.tool
def check_browser_status() -> dict:
    """
    Kiểm tra trạng thái kết nối Chrome CDP (mặc định http://127.0.0.1:9222) và
    xem các tab gemini.google.com / flow.google.com đã mở sẵn hay chưa.
    """
    return _check_cdp_status()


@mcp.tool
def list_workspace_files(folder: str = "inputs") -> dict:
    """
    Liệt kê danh sách tệp ảnh/video hiện có trong thư mục 'inputs' hoặc 'outputs',
    sắp xếp từ mới nhất đến cũ nhất để Agent chọn đúng đường dẫn xử lý.
    """
    return _list_workspace_files(folder=folder)


@mcp.tool
def render_arch_perspective(
    prompt: str,
    input_image_path: Optional[str] = None,
    style_reference_path: Optional[str] = None,
    site_context_reference_path: Optional[str] = None,
    lighting_mood_reference_path: Optional[str] = None,
    output_filename: Optional[str] = None,
    aspect_ratio: str = "16:9",
    image_size: str = "2K",
    target: str = "flow",
    remove_watermark: bool = True,
    timeout_seconds: int = 180,
    camera_angle: Optional[str] = None,
) -> dict:
    """
    Render phối cảnh kiến trúc/nội thất trực tiếp trên kênh được chọn:
    'gemini' (Gemini Web), 'gemini_app' (Gemini Desktop App), 'flow' (Google Flow Web),
    'flow_app' (Google Flow Desktop), 'chatgpt' (ChatGPT Web), hoặc 'chatgpt_app' (ChatGPT Desktop App).
    - input_image_path: Đường dẫn tuyệt đối ảnh thô 3D cần giữ nguyên hình khối & kiến trúc.
    - style_reference_path: (Tùy chọn) Ảnh đã render đạt chuẩn để đồng bộ vật liệu, ánh sáng & bối cảnh.
    - site_context_reference_path: (Tùy chọn) Ảnh bối cảnh & hiện trạng đô thị (tuân thủ quy hoạch lộ giới, không lấn vỉa hè, hài hòa tuyến phố & tỷ lệ công trình lân cận).
    - lighting_mood_reference_path: (Tùy chọn) Ảnh tham chiếu mood ánh sáng & bầu khí quyển.
    - camera_angle: (Tùy chọn) Góc máy yêu cầu (vd: 'Góc chính diện mặt tiền công trình', 'Góc 3/4 bên trái mặt tiền công trình', 'Góc 3/4 bên phải mặt tiền công trình', 'Góc sâu bên trái mặt tiền chính của công trình', 'Góc sâu bên phải mặt tiền chính của công trình', 'Góc chim bay toàn cảnh công trình từ trên cao').
    """
    return _render_arch_perspective(
        prompt=prompt,
        input_image_path=input_image_path,
        style_reference_path=style_reference_path,
        site_context_reference_path=site_context_reference_path,
        lighting_mood_reference_path=lighting_mood_reference_path,
        output_filename=output_filename,
        aspect_ratio=aspect_ratio,
        image_size=image_size,
        target=target,
        remove_watermark=remove_watermark,
        timeout_seconds=timeout_seconds,
        camera_angle=camera_angle,
    )


@mcp.tool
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
    Thẩm định chất lượng ảnh phối cảnh đối chiếu với ảnh thô SketchUp trực tiếp trên
    Gemini Web (gemini.google.com). Trả về VERDICT: PASS hoặc VERDICT: RETRY.
    """
    return _review_arch_render(
        rendered_image_path=rendered_image_path,
        original_image_path=original_image_path,
        requirements=requirements,
        timeout_seconds=timeout_seconds,
    )


@mcp.tool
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
    Tạo video chuyển động camera kiến trúc từ 1 ảnh (hoặc nội suy giữa 2 ảnh đầu - cuối)
    trên Google Flow Web hoặc Google Flow Desktop. Chỉ chấp nhận target='flow' hoặc 'flow_app'.
    """
    if target.strip().lower() not in {"flow", "flow_app", "flow-desktop", "google_flow_desktop"}:
        raise ValueError("Tạo video chỉ hỗ trợ Google Flow (target='flow' hoặc 'flow_app').")
    return _generate_arch_video(
        prompt=prompt,
        first_frame_path=first_frame_path,
        last_frame_path=last_frame_path,
        output_filename=output_filename,
        aspect_ratio=aspect_ratio,
        duration_seconds=duration_seconds,
        target=target,
        poll_interval_seconds=poll_interval_seconds,
        max_wait_seconds=max_wait_seconds,
    )


@mcp.tool
def get_studio_dispatch(dispatch_id: Optional[str] = None) -> dict:
    """
    Đọc gói lệnh và danh sách đường dẫn ảnh mới nhất được gửi từ phần mềm máy tính
    Arch Studio Control Panel (lưu tại antigravity_queue/latest_dispatch.json)
    để Antigravity thực thi trực tiếp trên Gemini Web hoặc Google Flow.
    """
    return _get_dispatch(dispatch_id=dispatch_id)


@mcp.tool
def complete_studio_dispatch(
    dispatch_id: str,
    status: str = "completed",
    output_paths: Optional[list[str]] = None,
    summary: Optional[str] = None,
) -> dict:
    """
    Báo cáo kết quả thực thi (status='completed' hoặc 'failed', danh sách tệp kết quả và tóm tắt)
    từ Google Antigravity trả ngược về phần mềm Arch Studio Control Panel.
    """
    return _update_dispatch_status(
        dispatch_id=dispatch_id,
        status=status,
        output_paths=output_paths,
        summary=summary,
    )


def main() -> None:
    log_err("Starting MCP stdio server 'gemini-arch-studio' (Chrome CDP Web Mode)...")
    run_params = inspect.signature(mcp.run).parameters
    if "show_banner" in run_params:
        mcp.run(show_banner=False)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
