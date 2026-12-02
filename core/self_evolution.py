"""Hệ thống Tự Tiến Hóa Liên Tục cho AI Agent & PhuDong MCP Render (Continuous Self-Evolution)."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from core.config import BASE_DIR, log_err

MEMORY_DIR = BASE_DIR / ".agents" / "memory"
LESSONS_FILE = MEMORY_DIR / "learned_lessons.json"
SKILLS_DIR = BASE_DIR / ".agents" / "skills"
AUTO_SECTION_HEADER = "## Learned Rules (Auto-Evolved)"
MAX_SKILL_LINES = 250


def _now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _load_lessons() -> List[Dict]:
    if not LESSONS_FILE.is_file():
        return []
    try:
        data = json.loads(LESSONS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data
    except Exception as exc:
        log_err(f"[self-evolution] Không đọc được learned_lessons.json: {exc}")
    return []


def _save_lessons(lessons: List[Dict]) -> None:
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    LESSONS_FILE.write_text(
        json.dumps(lessons, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def list_lessons(skill_id: Optional[str] = None) -> List[Dict]:
    """Liệt kê toàn bộ bài học đã tự tiến hóa (có thể lọc theo skill_id)."""
    lessons = _load_lessons()
    if skill_id:
        return [l for l in lessons if l.get("skill_id") == skill_id]
    return lessons


def _append_rule_to_skill_md(skill_id: str, atomic_rule: str) -> bool:
    """Chèn phẫu thuật quy tắc mới vào phân mục Learned Rules của SKILL.md (tránh trùng lặp, < 250 dòng)."""
    skill_file = SKILLS_DIR / skill_id / "SKILL.md"
    if not skill_file.is_file():
        return False

    content = skill_file.read_text(encoding="utf-8", errors="replace")
    rule_line = f"- {atomic_rule.strip()}"
    if atomic_rule.strip().lower() in content.lower():
        return False

    lines = content.splitlines()
    if len(lines) >= MAX_SKILL_LINES - 2:
        log_err(f"[self-evolution] {skill_id}/SKILL.md đạt ngưỡng {len(lines)} dòng — chỉ lưu vào learned_lessons.json.")
        return False

    if AUTO_SECTION_HEADER in content:
        updated = content.rstrip() + "\n" + rule_line + "\n"
    else:
        updated = content.rstrip() + f"\n\n---\n\n{AUTO_SECTION_HEADER}\n{rule_line}\n"

    skill_file.write_text(updated, encoding="utf-8")
    return True


def record_lesson(
    skill_id: str,
    error_key: str,
    root_cause: str,
    atomic_rule: str,
    prompt_patch: str = "",
    source_context: str = "",
    sync_to_skill_md: bool = True,
) -> Dict:
    """
    Ghi nhận một lỗi mới gặp vào bộ nhớ tiến hóa (deduplicate theo error_key),
    đồng thời tự động cập nhật quy tắc cứng vào SKILL.md mục tiêu.
    """
    lessons = _load_lessons()
    norm_key = re.sub(r"[^a-z0-9_]+", "_", error_key.strip().lower()).strip("_")
    now = _now_iso()

    for item in lessons:
        if item.get("error_key") == norm_key and item.get("skill_id") == skill_id:
            item["hit_count"] = int(item.get("hit_count", 1)) + 1
            item["last_seen"] = now
            if prompt_patch and not item.get("prompt_patch"):
                item["prompt_patch"] = prompt_patch.strip()
            _save_lessons(lessons)
            return item

    entry = {
        "error_key": norm_key,
        "skill_id": skill_id,
        "root_cause": root_cause.strip(),
        "atomic_rule": atomic_rule.strip(),
        "prompt_patch": prompt_patch.strip(),
        "source_context": source_context.strip()[:300],
        "hit_count": 1,
        "created_at": now,
        "last_seen": now,
    }
    lessons.append(entry)
    _save_lessons(lessons)

    if sync_to_skill_md and skill_id:
        _append_rule_to_skill_md(skill_id, atomic_rule)

    log_err(f"[self-evolution] Đã ghi nhận bài học mới [{skill_id}:{norm_key}]")
    return entry


# Bộ luật nhận diện mẫu lỗi phổ biến từ phản hồi QA / lỗi thực thi
_REVIEW_ERROR_PATTERNS = [
    (
        "geometry_hallucination",
        "synchronized-multiview-arch-render",
        r"(vòm cong|arched|lệch hình khối|thêm tầng|đổi hệ mái|tự ý sáng tạo|sai lệch chi tiết khối)",
        "AI tự ý thay đổi hình khối/kiểu cửa/hệ mái so với ảnh gốc.",
        "Khóa 100% đường nét hình khối, kiểu cửa (chữ nhật/vòm), vị trí ban công và hệ mái của Image 1; tuyệt đối không tự sáng tạo thêm chi tiết kiến trúc.",
        "Preserve 100% of the exact architectural geometry, rectangular/arched window shapes, balcony positions, and rooftop canopy of Image 1 without inventing or adding new architectural elements.",
    ),
    (
        "camera_angle_drift",
        "synchronized-multiview-arch-render",
        r"(trùng góc|không bám sát góc|góc chụp.*không khớp|same camera angle|duplicate of style)",
        "Ảnh đồng bộ Góc 2..N bị kéo theo góc chụp của Image 2 (Master Hero) thay vì góc của Image 1.",
        "Đặt lệnh CAMERA & GEOMETRY PRIORITY (Image 1) lên đầu prompt; không sao chép góc chụp của Image 2, chỉ lấy vật liệu, ánh sáng và bối cảnh từ Image 2.",
        "Use Image 1 as the exact camera and perspective blueprint; keep Image 1 framing and vanishing points while transferring only materials, lighting, and context from Image 2.",
    ),
    (
        "urban_setback_violation",
        "arch-render-prompt-pro",
        r"(lộ giới|vỉa hè|đường cụt|bó vỉa cắt ngang|dead-end|sidewalk encroachment)",
        "Đường giao thông hoặc bó vỉa hè vi phạm nguyên lý quy hoạch đô thị / lộ giới.",
        "Tuân thủ lộ giới vỉa hè và quy hoạch giao thông; công trình 2 mặt tiền bắt buộc nằm ở góc ngã 3 hoặc ngã tư đường liên thông, vỉa hè liên tục.",
        "Maintain continuous urban street grid and stone-paved sidewalks along both intersecting roads at a proper T-junction or 4-way intersection with consistent building setbacks.",
    ),
    (
        "raw_sketchup_passthrough",
        "sketchup-flow-multiview-render",
        r"(ảnh thô sketchup|nét viền đen|chưa chuyển hóa bề mặt|unrendered|viewport sketchup)",
        "Ảnh tải về còn nguyên nét SketchUp do tải nhầm ảnh ingredient hoặc chưa chuyển hóa vật liệu PBR.",
        "Snapshot ảnh trước upload, sau upload và sau bấm Start generation 6 giây; loại bỏ toàn bộ nét dựng hình SketchUp và thay bằng vật liệu PBR chân thực.",
        "Convert all 3D viewport linework and flat shading into authentic photorealistic PBR architectural materials with natural daylight and real urban streetscape.",
    ),
    (
        "policy_filter_trigger",
        "arch-render-prompt-pro",
        r"(violate our policies|policy|bị chặn|content filter)",
        "Prompt chứa từ khóa cấm/mệnh lệnh tiêu cực mạnh khiến bộ lọc Google Flow/Gemini chặn.",
        "Sử dụng văn phong mô tả nhiếp ảnh kiến trúc tích cực; tránh các từ khóa dễ bị bộ lọc chặn như policy, strictly, never, erase, remove watermarks, copyright.",
        "Full-bleed edge-to-edge architectural photography with clean unobstructed framing.",
    ),
]


def extract_and_evolve_from_review(
    review_text: str,
    selected_skills: Optional[List[str]] = None,
    sync_to_skill_md: bool = True,
) -> List[Dict]:
    """Phân tích tự động phản hồi VERDICT: RETRY hoặc lỗi runtime để rút bài học & cập nhật skill."""
    if not review_text:
        return []
    lowered = review_text.lower()
    recorded: List[Dict] = []
    for err_key, default_skill, pattern, root_cause, atomic_rule, prompt_patch in _REVIEW_ERROR_PATTERNS:
        if re.search(pattern, lowered, flags=re.IGNORECASE):
            skill_id = default_skill
            if selected_skills and default_skill not in selected_skills:
                skill_id = selected_skills[0]
            entry = record_lesson(
                skill_id=skill_id,
                error_key=err_key,
                root_cause=root_cause,
                atomic_rule=atomic_rule,
                prompt_patch=prompt_patch,
                source_context=review_text[:280],
                sync_to_skill_md=sync_to_skill_md,
            )
            recorded.append(entry)
    return recorded


def get_active_evolution_directives(
    selected_skills: Optional[List[str]] = None,
    max_rules: int = 5,
) -> str:
    """
    Trả về chuỗi prompt patch cô đọng, an toàn từ các bài học đã tiến hóa
    để tự động chèn vào prompt render, ngăn lỗi cũ tái diễn.
    """
    lessons = _load_lessons()
    if not lessons:
        return ""
    selected = set(selected_skills or [])
    matched = [
        l for l in lessons
        if l.get("prompt_patch") and (not selected or l.get("skill_id") in selected)
    ]
    # Ưu tiên các bài học hay gặp nhất / mới nhất
    matched.sort(key=lambda x: (int(x.get("hit_count", 1)), x.get("last_seen", "")), reverse=True)
    patches: List[str] = []
    seen = set()
    for item in matched:
        patch = item["prompt_patch"].strip()
        if patch and patch not in seen:
            seen.add(patch)
            patches.append(patch)
        if len(patches) >= max_rules:
            break
    return " ".join(patches)
