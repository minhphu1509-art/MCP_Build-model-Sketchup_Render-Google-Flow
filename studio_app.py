"""
Studio Control Panel Backend (FastAPI) cho hệ thống MCP SketchUp + Gemini Web / Google Flow.
Chạy cục bộ trên http://127.0.0.1:8765 — chia sẻ trực tiếp lõi core/ và thư mục inputs/outputs với MCP Server.
"""

import io
import re
import shutil
import socket
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel, Field

from core.browser_cdp import (
    check_cdp_status,
    check_flow_desktop_status,
    launch_flow_desktop_app,
    open_cdp_page,
    open_or_launch_chrome_web_tab,
)
from core.chatgpt_desktop import (
    check_chatgpt_desktop_status,
    launch_chatgpt_desktop,
)
from core.config import (
    BASE_DIR,
    CHATGPT_WEB_URL,
    CHROME_CDP_URL,
    FLOW_APP_SHORTCUT_PATH,
    FLOW_WEB_URL,
    GEMINI_APP_SHORTCUT_PATH,
    GEMINI_WEB_URL,
    INPUT_DIR,
    OUTPUT_DIR,
)
from core.dispatch_bridge import create_dispatch, list_dispatches
from core.gemini_desktop import (
    check_gemini_desktop_status,
    launch_gemini_desktop,
    new_gemini_desktop_chat,
)
from core.gemini_service import render_arch_perspective, review_arch_render
from core.media import (
    ALLOWED_IMAGE_EXTS,
    list_workspace_files,
    validate_image_file,
)
from core.skills_loader import list_project_rules, list_project_skills
from core.veo_service import generate_arch_video
from core.watermark_cleaner import clean_corner_watermark
from core.workflow_service import run_synchronized_multiview_pipeline

UI_DIR = BASE_DIR / "studio_ui"

app = FastAPI(
    title="PhuDong MCP Render",
    version="2.0.0",
    description="PhuDong MCP Render — Hệ thống điều phối diễn họa kiến trúc chuyên nghiệp kết nối SketchUp, Gemini Desktop App, Gemini Web, Google Flow và Antigravity.",
)

EXECUTOR = ThreadPoolExecutor(max_workers=1)
STATUS_CACHE: Dict[str, Any] = {
    "ts": 0.0,
    "gemini_desktop": None,
    "chatgpt_desktop": None,
}
STATUS_CACHE_TTL = 12.0
JOBS: Dict[str, Dict[str, Any]] = {}
SESSIONS_DIR = BASE_DIR / "sessions"
CURRENT_SESSION: Dict[str, str] = {
    "name": "Phiên mặc định",
    "started_at": datetime.now().isoformat(timespec="seconds"),
}


def _check_sketchup_socket(host: str = "127.0.0.1", port: int = 9876) -> dict:
    try:
        with socket.create_connection((host, port), timeout=0.6):
            return {"connected": True, "host": host, "port": port}
    except OSError:
        return {"connected": False, "host": host, "port": port}


def _resolve_folder(folder: str) -> Path:
    return INPUT_DIR if folder.lower() == "inputs" else OUTPUT_DIR


def _start_job(job_type: str, label: str, fn, *args, **kwargs) -> dict:
    job_id = uuid.uuid4().hex[:10]
    record = {
        "id": job_id,
        "type": job_type,
        "label": label,
        "status": "running",
        "progress": "Đang khởi chạy...",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "started_monotonic": time.monotonic(),
        "elapsed_seconds": 0.0,
        "result": None,
        "error": None,
    }
    JOBS[job_id] = record

    if kwargs.pop("_inject_progress_cb", False):
        kwargs["progress_cb"] = lambda msg: record.__setitem__("progress", msg)

    def _runner():
        try:
            res = fn(*args, **kwargs)
            record["result"] = res
            record["status"] = "completed"
            record["progress"] = "Hoàn tất"
        except Exception as exc:
            record["error"] = str(exc)
            record["status"] = "failed"
            record["progress"] = "Lỗi"
        finally:
            record["elapsed_seconds"] = round(
                time.monotonic() - record["started_monotonic"], 1
            )

    EXECUTOR.submit(_runner)
    return _public_job(record)


def _public_job(rec: Dict[str, Any]) -> dict:
    elapsed = (
        round(time.monotonic() - rec["started_monotonic"], 1)
        if rec["status"] == "running"
        else rec["elapsed_seconds"]
    )
    return {
        "id": rec["id"],
        "type": rec["type"],
        "label": rec["label"],
        "status": rec["status"],
        "progress": rec.get("progress", ""),
        "created_at": rec["created_at"],
        "elapsed_seconds": elapsed,
        "result": rec["result"],
        "error": rec["error"],
    }


class RenderRequest(BaseModel):
    prompt: str = Field(..., min_length=3)
    camera_angle: Optional[str] = None
    input_image_path: Optional[str] = None
    style_reference_path: Optional[str] = None
    site_context_reference_path: Optional[str] = None
    lighting_mood_reference_path: Optional[str] = None
    output_filename: Optional[str] = None
    aspect_ratio: str = "16:9"
    image_size: str = "2K"
    target: str = "gemini"
    remove_watermark: bool = True
    timeout_seconds: int = 180
    arch_config: Optional[Dict[str, Any]] = None


class CameraQueueRequest(BaseModel):
    camera_angles: List[str] = Field(..., min_length=1)
    prompt: str = Field(..., min_length=3)
    input_image_path: Optional[str] = None
    style_reference_path: Optional[str] = None
    site_context_reference_path: Optional[str] = None
    lighting_mood_reference_path: Optional[str] = None
    output_prefix: Optional[str] = None
    aspect_ratio: str = "16:9"
    image_size: str = "2K"
    target: str = "gemini"
    sync_from_first: bool = True
    remove_watermark: bool = True
    timeout_seconds: int = 180
    arch_config: Optional[Dict[str, Any]] = None


class ReviewRequest(BaseModel):
    rendered_image_path: str
    original_image_path: Optional[str] = None
    requirements: str = (
        "Kiểm tra bám sát hình khối, chất liệu chân thực, "
        "ánh sáng tự nhiên và không có lỗi AI/watermark."
    )
    timeout_seconds: int = 90


class VideoRequest(BaseModel):
    prompt: str = Field(..., min_length=3)
    first_frame_path: str
    last_frame_path: Optional[str] = None
    output_filename: Optional[str] = None
    aspect_ratio: str = "16:9"
    duration_seconds: int = 8
    target: str = "flow"
    max_wait_seconds: int = 540


class SyncMultiviewRequest(BaseModel):
    image_paths: List[str] = Field(..., min_length=1)
    prompt: str = Field(..., min_length=3)
    aspect_ratio: str = "16:9"
    image_size: str = "2K"
    target: str = "gemini"
    auto_review: bool = True
    max_retries: int = 1
    selected_skills: List[str] = Field(default_factory=list)
    site_context_reference_path: Optional[str] = None
    lighting_mood_reference_path: Optional[str] = None
    remove_watermark: bool = True
    output_prefix: str = "sync_view"
    sync_prompt_config: Optional[Dict[str, Any]] = None
    view_labels: List[str] = Field(default_factory=list)


class ResetSessionRequest(BaseModel):
    session_name: Optional[str] = None
    archive_existing: bool = True
    clear_inputs: bool = True
    clear_outputs: bool = True
    clear_jobs: bool = True
    clear_dispatches: bool = False
    reset_gemini_chat: bool = True


class AntigravityDispatchRequest(BaseModel):
    action: str = Field(..., description="render | sync_multiview | video | review")
    target: str = "gemini"
    prompt: str = ""
    aspect_ratio: str = "16:9"
    image_size: str = "2K"
    duration_seconds: int = 8
    remove_watermark: bool = True
    auto_review: bool = True
    max_retries: int = 1
    output_filename: Optional[str] = None
    output_prefix: Optional[str] = None
    input_image_path: Optional[str] = None
    image_paths: List[str] = Field(default_factory=list)
    style_reference_path: Optional[str] = None
    site_context_reference_path: Optional[str] = None
    lighting_mood_reference_path: Optional[str] = None
    first_frame_path: Optional[str] = None
    last_frame_path: Optional[str] = None
    rendered_image_path: Optional[str] = None
    original_image_path: Optional[str] = None
    requirements: Optional[str] = None
    selected_skills: List[str] = Field(default_factory=list)
    sync_prompt_config: Optional[Dict[str, Any]] = None
    view_labels: List[str] = Field(default_factory=list)


@app.get("/api/status")
def api_status() -> dict:
    cdp = check_cdp_status()
    flow_desktop = check_flow_desktop_status(cdp)
    sketchup = _check_sketchup_socket()
    now = time.monotonic()
    if (
        STATUS_CACHE["gemini_desktop"] is None
        or STATUS_CACHE["chatgpt_desktop"] is None
        or (now - STATUS_CACHE["ts"]) >= STATUS_CACHE_TTL
    ):
        with ThreadPoolExecutor(max_workers=2) as pool:
            f_gem = pool.submit(check_gemini_desktop_status)
            f_gpt = pool.submit(check_chatgpt_desktop_status)
            STATUS_CACHE["gemini_desktop"] = f_gem.result()
            STATUS_CACHE["chatgpt_desktop"] = f_gpt.result()
            STATUS_CACHE["ts"] = time.monotonic()
    gemini_desktop = STATUS_CACHE["gemini_desktop"]
    chatgpt_desktop = STATUS_CACHE["chatgpt_desktop"]
    inputs_info = list_workspace_files("inputs")
    outputs_info = list_workspace_files("outputs")
    return {
        "session": CURRENT_SESSION,
        "chrome_cdp": cdp,
        "flow_desktop": flow_desktop,
        "gemini_desktop": gemini_desktop,
        "chatgpt_desktop": chatgpt_desktop,
        "sketchup": sketchup,
        "config": {
            "chrome_cdp_url": CHROME_CDP_URL,
            "gemini_web_url": GEMINI_WEB_URL,
            "flow_web_url": FLOW_WEB_URL,
            "chatgpt_web_url": CHATGPT_WEB_URL,
            "gemini_app_shortcut_path": GEMINI_APP_SHORTCUT_PATH,
            "flow_app_shortcut_path": FLOW_APP_SHORTCUT_PATH,
            "input_dir": str(INPUT_DIR.resolve()),
            "output_dir": str(OUTPUT_DIR.resolve()),
        },
        "counts": {
            "inputs": inputs_info["count"],
            "outputs": outputs_info["count"],
        },
    }


@app.post("/api/launch-flow-app")
def api_launch_flow_app() -> dict:
    try:
        res = launch_flow_desktop_app(wait_seconds=12, force_open_window=True)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Không thể khởi chạy Google Flow Desktop: {exc}")
    cdp_url = res.get("cdp_url") or "CDP :9224"
    return {
        "status": "ready" if res.get("connected") else "launched",
        "flow_desktop": res,
        "message": (
            f"Đã mở cửa sổ Google Flow Desktop sẵn sàng trên {cdp_url}!"
            if res.get("connected")
            else (res.get("message") or "Đã khởi chạy Google Flow Desktop. Vui lòng kiểm tra cửa sổ ứng dụng.")
        ),
    }


@app.post("/api/launch-flow-web")
def api_launch_flow_web() -> dict:
    try:
        res = open_or_launch_chrome_web_tab(
            target_url=FLOW_WEB_URL,
            match_hosts=["flow.google.com", "labs.google"],
            initial_urls=[FLOW_WEB_URL],
            title_keywords=["google flow", "flow", "google chrome"],
            wait_seconds=12,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Không thể mở Google Flow Web: {exc}")
    return {
        "status": res.get("status", "ready"),
        "chrome_cdp": res.get("cdp"),
        "window_focused": res.get("window_focused", False),
        "message": "Đã mở & đưa Google Flow Web (flow.google.com) lên trước trên Chrome CDP :9222!",
    }


@app.post("/api/launch-gemini-app")
def api_launch_gemini_app() -> dict:
    try:
        res = launch_gemini_desktop(restart_if_needed=True)
        STATUS_CACHE["gemini_desktop"] = res
        STATUS_CACHE["ts"] = time.monotonic()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Không thể khởi chạy Gemini Desktop App: {exc}")
    return {
        "status": "ready" if res.get("connected") else res.get("state", "launched"),
        "gemini_desktop": res,
        "message": (
            "Đã kết nối Gemini Desktop App sẵn sàng render!"
            if res.get("connected")
            else (res.get("message") or "Đã mở Gemini Desktop App. Vui lòng kiểm tra cửa sổ ứng dụng.")
        ),
    }


@app.post("/api/launch-chrome")
def api_launch_chrome() -> dict:
    try:
        res = open_or_launch_chrome_web_tab(
            target_url=GEMINI_WEB_URL,
            match_hosts=["gemini.google.com"],
            initial_urls=[GEMINI_WEB_URL],
            title_keywords=["gemini", "google chrome"],
            wait_seconds=12,
        )
        return {
            "status": res.get("status", "ready"),
            "chrome_cdp": res.get("cdp"),
            "window_focused": res.get("window_focused", False),
            "message": "Đã mở & đưa Google Chrome Debug (CDP :9222) lên trước!",
        }
    except Exception as exc:
        launcher = BASE_DIR / "start_chrome_debug.bat"
        if launcher.is_file():
            try:
                import subprocess as _sp
                _sp.Popen(
                    ["cmd", "/c", str(launcher)],
                    cwd=str(BASE_DIR),
                    creationflags=getattr(_sp, "CREATE_NEW_CONSOLE", 0),
                )
                return {
                    "status": "launched",
                    "message": "Đã khởi chạy Google Chrome (CDP port 9222). Vui lòng kiểm tra cửa sổ Chrome.",
                }
            except Exception:
                pass
        raise HTTPException(status_code=500, detail=f"Không thể mở Google Chrome Debug: {exc}")


@app.post("/api/launch-chatgpt")
def api_launch_chatgpt() -> dict:
    try:
        res = open_or_launch_chrome_web_tab(
            target_url=CHATGPT_WEB_URL,
            match_hosts=["chatgpt.com", "chat.openai.com"],
            initial_urls=[CHATGPT_WEB_URL],
            title_keywords=["chatgpt", "google chrome"],
            wait_seconds=12,
        )
        return {
            "status": res.get("status", "ready"),
            "chrome_cdp": res.get("cdp"),
            "window_focused": res.get("window_focused", False),
            "message": "Đã mở & đưa tab ChatGPT Web (chatgpt.com) lên trước trên Chrome CDP :9222!",
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Không thể mở ChatGPT Web: {exc}")


@app.post("/api/launch-chatgpt-app")
def api_launch_chatgpt_app() -> dict:
    try:
        res = launch_chatgpt_desktop(restart_if_needed=True)
        STATUS_CACHE["chatgpt_desktop"] = res
        STATUS_CACHE["ts"] = time.monotonic()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Không thể khởi chạy ChatGPT Desktop App: {exc}")
    return {
        "status": "ready" if res.get("connected") else res.get("state", "launched"),
        "chatgpt_desktop": res,
        "message": (
            "Đã kết nối ChatGPT Desktop App sẵn sàng render!"
            if res.get("connected")
            else (res.get("message") or "Đã mở ChatGPT Desktop App. Vui lòng kiểm tra cửa sổ ứng dụng.")
        ),
    }


@app.get("/api/files")
def api_list_files(folder: str = "inputs") -> dict:
    folder_norm = "inputs" if folder.lower() == "inputs" else "outputs"
    data = list_workspace_files(folder_norm)
    for item in data["files"]:
        item["url"] = f"/media/{folder_norm}/{item['name']}"
        ext = Path(item["name"]).suffix.lower()
        item["kind"] = "video" if ext in {".mp4", ".mov"} else "image"
    return data


@app.post("/api/upload")
async def api_upload_images(
    files: List[UploadFile] = File(...),
    replace_existing: bool = Query(False),
) -> dict:
    if not files:
        raise HTTPException(status_code=400, detail="Không có tệp ảnh nào được gửi lên.")

    # Xác thực toàn bộ tệp trong bộ nhớ trước khi xóa ảnh cũ để tránh mất dữ liệu khi tệp mới lỗi
    validated_uploads: List[tuple[str, str, bytes]] = []
    for uf in files:
        raw_name = Path(uf.filename or "upload.png").name
        suffix = Path(raw_name).suffix.lower()
        if suffix not in ALLOWED_IMAGE_EXTS:
            raise HTTPException(
                status_code=400,
                detail=f"Tệp '{raw_name}' không phải định dạng ảnh hỗ trợ ({sorted(ALLOWED_IMAGE_EXTS)}).",
            )
        content = await uf.read()
        try:
            with Image.open(io.BytesIO(content)) as img:
                img.verify()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Ảnh '{raw_name}' không hợp lệ: {exc}")
        validated_uploads.append((raw_name, suffix, content))

    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    deleted_count = 0
    if replace_existing:
        for existing in list(INPUT_DIR.iterdir()):
            if existing.is_file() and existing.name != ".gitkeep":
                try:
                    existing.unlink(missing_ok=True)
                    deleted_count += 1
                except OSError:
                    pass

    saved = []
    for raw_name, suffix, content in validated_uploads:
        dest = INPUT_DIR / raw_name
        if dest.exists():
            stamp = datetime.now().strftime("%H%M%S")
            dest = INPUT_DIR / f"{dest.stem}_{stamp}{suffix}"
        dest.write_bytes(content)
        try:
            validate_image_file(str(dest))
        except Exception as exc:
            dest.unlink(missing_ok=True)
            raise HTTPException(status_code=400, detail=f"Ảnh '{raw_name}' không hợp lệ: {exc}")
        saved.append(
            {
                "name": dest.name,
                "path": str(dest.resolve()),
                "url": f"/media/inputs/{dest.name}",
            }
        )
    return {
        "status": "uploaded",
        "count": len(saved),
        "deleted_count": deleted_count,
        "files": saved,
    }


@app.delete("/api/files/{folder}/{filename}")
def api_delete_file(folder: str, filename: str) -> dict:
    target_dir = _resolve_folder(folder)
    safe_name = Path(filename).name
    target_file = target_dir / safe_name
    if not target_file.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp cần xóa.")
    target_file.unlink()
    return {"status": "deleted", "name": safe_name}


@app.get("/media/{folder}/{filename}")
def serve_media(folder: str, filename: str):
    target_dir = _resolve_folder(folder)
    safe_name = Path(filename).name
    target_file = target_dir / safe_name
    if not target_file.is_file():
        raise HTTPException(status_code=404, detail="Tệp không tồn tại.")
    return FileResponse(path=target_file)


def _run_camera_angle_queue(
    camera_angles: List[str],
    prompt: str,
    input_image_path: Optional[str],
    style_reference_path: Optional[str],
    site_context_reference_path: Optional[str],
    lighting_mood_reference_path: Optional[str],
    output_prefix: Optional[str],
    aspect_ratio: str,
    image_size: str,
    target: str,
    sync_from_first: bool,
    remove_watermark: bool,
    timeout_seconds: int,
    arch_config: Optional[Dict[str, Any]] = None,
    progress_cb=None,
) -> dict:
    clean_angles = [a.strip() for a in camera_angles if a and a.strip()]
    if not clean_angles:
        raise ValueError("Hàng chờ góc camera đang trống.")

    safe_prefix = (
        re.sub(r"[^0-9A-Za-z_\-]", "_", (output_prefix or "cam_render").strip()).strip("_")
        or "cam_render"
    )
    total = len(clean_angles)
    results = []
    anchor_style = style_reference_path

    failed_angles = []

    for idx, angle_desc in enumerate(clean_angles, start=1):
        effective_style_ref = (
            anchor_style if (idx > 1 and sync_from_first and anchor_style) else style_reference_path
        )

        last_err = None
        res = None
        for attempt in range(2):
            if progress_cb:
                retry_tag = " (thử lại)" if attempt > 0 else ""
                progress_cb(f"[Góc {idx}/{total}] Đang render{retry_tag}: {angle_desc}...")
            try:
                res = render_arch_perspective(
                    prompt=prompt.strip(),
                    camera_angle=angle_desc,
                    input_image_path=input_image_path,
                    style_reference_path=effective_style_ref,
                    site_context_reference_path=site_context_reference_path,
                    lighting_mood_reference_path=lighting_mood_reference_path,
                    output_filename=f"{safe_prefix}_{idx:02d}.png",
                    aspect_ratio=aspect_ratio,
                    image_size=image_size,
                    target=target,
                    remove_watermark=remove_watermark,
                    timeout_seconds=timeout_seconds,
                    arch_config=arch_config,
                    is_key_view=(idx == 1),
                    force_preserve_source_camera=False,
                )
                last_err = None
                break
            except Exception as exc:
                last_err = str(exc)
                if attempt == 0:
                    time.sleep(3.0)

        if res is not None:
            if idx == 1 and sync_from_first and not anchor_style:
                anchor_style = res.get("output_path")
            results.append(
                {
                    "index": idx,
                    "camera_angle": angle_desc,
                    "status": "completed",
                    "output_path": res.get("output_path"),
                    "backend": res.get("backend"),
                }
            )
        else:
            failed_angles.append({"index": idx, "camera_angle": angle_desc, "error": last_err})
            results.append(
                {
                    "index": idx,
                    "camera_angle": angle_desc,
                    "status": "failed",
                    "output_path": None,
                    "error": last_err,
                }
            )
            if progress_cb:
                progress_cb(f"[Góc {idx}/{total}] Lỗi ({last_err}) — tiếp tục góc kế tiếp...")

        if idx < total:
            time.sleep(4.0)

    if len(failed_angles) == total:
        raise RuntimeError(
            f"Toàn bộ {total} góc trong hàng chờ đều lỗi. Lỗi gần nhất: {failed_angles[-1]['error']}"
        )

    return {
        "status": "partial_success" if failed_angles else "success",
        "total_views": total,
        "completed_views": total - len(failed_angles),
        "failed_views": len(failed_angles),
        "target": target,
        "views": results,
    }


@app.post("/api/render-camera-queue")
def api_render_camera_queue(req: CameraQueueRequest) -> dict:
    return _start_job(
        job_type="camera_queue",
        label=f"Hàng chờ Camera ({len(req.camera_angles)} góc · {req.target.upper()})",
        fn=_run_camera_angle_queue,
        camera_angles=req.camera_angles,
        prompt=req.prompt,
        input_image_path=req.input_image_path or None,
        style_reference_path=req.style_reference_path or None,
        site_context_reference_path=req.site_context_reference_path or None,
        lighting_mood_reference_path=req.lighting_mood_reference_path or None,
        output_prefix=req.output_prefix or None,
        aspect_ratio=req.aspect_ratio,
        image_size=req.image_size,
        target=req.target,
        sync_from_first=req.sync_from_first,
        remove_watermark=req.remove_watermark,
        timeout_seconds=req.timeout_seconds,
        arch_config=req.arch_config,
        _inject_progress_cb=True,
    )


@app.post("/api/render")
def api_render(req: RenderRequest) -> dict:
    return _start_job(
        job_type="render",
        label=f"Render ({req.target.upper()}, {req.aspect_ratio}, {req.image_size})",
        fn=render_arch_perspective,
        prompt=req.prompt,
        camera_angle=req.camera_angle,
        input_image_path=req.input_image_path or None,
        style_reference_path=req.style_reference_path or None,
        site_context_reference_path=req.site_context_reference_path or None,
        lighting_mood_reference_path=req.lighting_mood_reference_path or None,
        output_filename=req.output_filename or None,
        aspect_ratio=req.aspect_ratio,
        image_size=req.image_size,
        target=req.target,
        remove_watermark=req.remove_watermark,
        timeout_seconds=req.timeout_seconds,
        arch_config=req.arch_config,
    )


@app.post("/api/review")
def api_review(req: ReviewRequest) -> dict:
    return _start_job(
        job_type="review",
        label=f"Thẩm định {Path(req.rendered_image_path).name}",
        fn=review_arch_render,
        rendered_image_path=req.rendered_image_path,
        original_image_path=req.original_image_path or None,
        requirements=req.requirements,
        timeout_seconds=req.timeout_seconds,
    )


@app.post("/api/video")
def api_video(req: VideoRequest) -> dict:
    if req.target.strip().lower() not in {"flow", "flow_app", "flow-desktop", "google_flow_desktop"}:
        raise HTTPException(status_code=400, detail="Tạo video chỉ hỗ trợ Google Flow Web/Desktop.")
    return _start_job(
        job_type="video",
        label=f"Video ({req.target.upper()}, {req.duration_seconds}s, {req.aspect_ratio})",
        fn=generate_arch_video,
        prompt=req.prompt,
        first_frame_path=req.first_frame_path,
        last_frame_path=req.last_frame_path or None,
        output_filename=req.output_filename or None,
        aspect_ratio=req.aspect_ratio,
        duration_seconds=req.duration_seconds,
        target=req.target,
        max_wait_seconds=req.max_wait_seconds,
    )


@app.get("/api/skills")
def api_list_skills() -> dict:
    skills = list_project_skills()
    rules = list_project_rules()
    return {
        "count": len(skills),
        "skills": skills,
        "rules": rules,
    }


@app.get("/api/evolution/lessons")
def api_list_evolution_lessons(skill_id: Optional[str] = None) -> dict:
    """Liệt kê toàn bộ bài học tự tiến hóa trong .agents/memory/learned_lessons.json."""
    from core.self_evolution import list_lessons

    lessons = list_lessons(skill_id=skill_id)
    return {"count": len(lessons), "lessons": lessons}


@app.post("/api/pipeline/sync-multiview")
def api_sync_multiview(req: SyncMultiviewRequest) -> dict:
    return _start_job(
        job_type="sync_multiview",
        label=f"Render Đồng bộ ({len(req.image_paths)} góc · {req.target.upper()})",
        fn=run_synchronized_multiview_pipeline,
        image_paths=req.image_paths,
        prompt=req.prompt,
        aspect_ratio=req.aspect_ratio,
        image_size=req.image_size,
        target=req.target,
        auto_review=req.auto_review,
        max_retries=req.max_retries,
        selected_skills=req.selected_skills,
        site_context_reference_path=req.site_context_reference_path or None,
        lighting_mood_reference_path=req.lighting_mood_reference_path or None,
        remove_watermark=req.remove_watermark,
        output_prefix=req.output_prefix,
        sync_prompt_config=req.sync_prompt_config,
        view_labels=req.view_labels,
        _inject_progress_cb=True,
    )


@app.post("/api/clean-watermark/{filename}")
def api_clean_watermark(filename: str) -> dict:
    """Xóa watermark góc dưới phải cho một ảnh đã có trong outputs/."""
    safe_name = Path(filename).name
    target_file = OUTPUT_DIR / safe_name
    if not target_file.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy ảnh trong outputs/.")
    try:
        cleaned = clean_corner_watermark(target_file)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi xóa watermark: {exc}")
    return {
        "status": "cleaned",
        "name": cleaned.name,
        "path": str(cleaned),
        "url": f"/media/outputs/{cleaned.name}?t={int(time.time())}",
    }


@app.post("/api/session/reset")
def api_reset_session(req: ResetSessionRequest) -> dict:
    """Reset phiên làm việc cũ (tùy chọn lưu trữ sang sessions/) và khởi tạo phiên làm việc mới."""
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_path = None
    moved_or_deleted = {"inputs": 0, "outputs": 0, "dispatches": 0}
    skipped_files: List[str] = []

    def _clean_folder(src_dir: Path, key: str) -> None:
        nonlocal archive_path
        src_dir.mkdir(parents=True, exist_ok=True)
        items = [p for p in src_dir.iterdir() if p.is_file() and p.name != ".gitkeep"]
        if not items:
            return
        if req.archive_existing:
            if archive_path is None:
                prev_slug = re.sub(r"[^0-9A-Za-z_\-]", "_", CURRENT_SESSION["name"]).strip("_") or "session"
                archive_path = SESSIONS_DIR / f"{prev_slug}_{stamp}"
            dest_sub = archive_path / key
            dest_sub.mkdir(parents=True, exist_ok=True)
            for p in items:
                try:
                    shutil.move(str(p), str(dest_sub / p.name))
                    moved_or_deleted[key] += 1
                except PermissionError:
                    try:
                        shutil.copy2(str(p), str(dest_sub / p.name))
                        p.unlink(missing_ok=True)
                        moved_or_deleted[key] += 1
                    except OSError:
                        skipped_files.append(p.name)
        else:
            for p in items:
                try:
                    p.unlink(missing_ok=True)
                    moved_or_deleted[key] += 1
                except OSError:
                    skipped_files.append(p.name)

    if req.clear_inputs:
        _clean_folder(INPUT_DIR, "inputs")
    if req.clear_outputs:
        _clean_folder(OUTPUT_DIR, "outputs")
    if req.clear_jobs:
        JOBS.clear()
    if req.clear_dispatches:
        queue_dir = BASE_DIR / "antigravity_queue"
        if queue_dir.exists():
            for p in queue_dir.iterdir():
                if p.is_file() and p.name != ".gitkeep":
                    try:
                        p.unlink(missing_ok=True)
                        moved_or_deleted["dispatches"] += 1
                    except OSError:
                        skipped_files.append(p.name)

    if req.reset_gemini_chat:
        def _bg_reset_gemini() -> None:
            try:
                cdp = check_cdp_status()
                if cdp.get("connected"):
                    with open_cdp_page(
                        target_url=GEMINI_WEB_URL,
                        match_hosts=["gemini.google.com"],
                        navigate_if_found=True,
                    ):
                        pass
            except Exception:
                pass
            try:
                gd = check_gemini_desktop_status()
                if gd.get("connected"):
                    new_gemini_desktop_chat()
            except Exception:
                pass

        EXECUTOR.submit(_bg_reset_gemini)

    new_name = (req.session_name or "").strip() or f"Phiên_{stamp}"
    CURRENT_SESSION["name"] = new_name
    CURRENT_SESSION["started_at"] = datetime.now().isoformat(timespec="seconds")

    return {
        "status": "reset",
        "session": CURRENT_SESSION,
        "archived_to": str(archive_path.resolve()) if archive_path else None,
        "processed_files": moved_or_deleted,
        "skipped_files": skipped_files,
        "gemini_chat_reset": bool(req.reset_gemini_chat),
    }


@app.post("/api/antigravity/dispatch")
def api_antigravity_dispatch(req: AntigravityDispatchRequest) -> dict:
    """Đóng gói ảnh + thông số + prompt lưu vào hàng đợi cầu nối để Google Antigravity thực thi."""
    record = create_dispatch(req.model_dump())
    dispatch_id = record["dispatch_id"]
    target_norm = req.target.lower()
    if target_norm in {"flow_app", "flow-desktop", "google_flow_desktop"}:
        target_label = "Google Flow Desktop"
    elif target_norm == "flow":
        target_label = "Google Flow"
    elif target_norm in {"chatgpt_app", "chatgpt-desktop", "gpt_app", "gpt-desktop"}:
        target_label = "ChatGPT Desktop App"
    elif target_norm in {"chatgpt", "chatgpt_web", "chatgpt-web", "gpt"}:
        target_label = "ChatGPT Web"
    elif target_norm in {"gemini_app", "gemini-desktop", "desktop"}:
        target_label = "Gemini Desktop App"
    else:
        target_label = "Gemini Web"
    trigger_command = (
        f"Hãy gọi tool get_studio_dispatch(dispatch_id='{dispatch_id}') từ MCP 'gemini-arch-studio' "
        f"để đọc toàn bộ ảnh nguồn, ảnh tham chiếu, bộ Skills và thông số vừa gửi từ Arch Studio Control Panel, "
        f"sau đó thực thi quy trình '{req.action}' trên {target_label} rồi gọi complete_studio_dispatch báo kết quả."
    )
    return {
        "status": "dispatched",
        "dispatch": record,
        "trigger_command": trigger_command,
    }


@app.get("/api/antigravity/dispatches")
def api_list_antigravity_dispatches() -> dict:
    return {"dispatches": list_dispatches(limit=15)}


@app.get("/api/jobs")
def api_list_jobs() -> dict:
    items = [_public_job(j) for j in reversed(list(JOBS.values()))]
    return {"jobs": items[:30]}


@app.get("/api/jobs/{job_id}")
def api_get_job(job_id: str) -> dict:
    rec = JOBS.get(job_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Không tìm thấy job.")
    return _public_job(rec)


if UI_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=str(UI_DIR)), name="assets")


@app.get("/favicon.ico", include_in_schema=False)
def serve_favicon():
    ico_file = BASE_DIR / "installer" / "PhuDongMCPRender.ico"
    if ico_file.is_file():
        return FileResponse(ico_file, media_type="image/x-icon")
    return Response(status_code=204)


@app.get("/")
def serve_index():
    index_file = UI_DIR / "index.html"
    if not index_file.is_file():
        raise HTTPException(status_code=404, detail="Thiếu tệp studio_ui/index.html")
    return FileResponse(index_file)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="info")
