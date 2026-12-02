"""Đọc và nạp toàn bộ Skills & Rules từ thư mục .agents/ của dự án."""

from typing import Dict, List

from core.config import BASE_DIR

SKILLS_DIR = BASE_DIR / ".agents" / "skills"
RULES_DIR = BASE_DIR / ".agents" / "rules"


def _parse_frontmatter(text: str) -> Dict[str, str]:
    """Parse nhẹ YAML frontmatter (name, description) không cần thư viện ngoài."""
    meta: Dict[str, str] = {}
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return meta

    current_key = None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line and not line.startswith((" ", "\t")):
            key, val = line.split(":", 1)
            key = key.strip().lower()
            val = val.strip().strip('"').strip("'")
            if val in ("|", ">", "|-", ">-"):
                meta[key] = ""
                current_key = key
            else:
                meta[key] = val
                current_key = key
        elif current_key and line.startswith((" ", "\t")):
            meta[current_key] = (meta[current_key] + " " + line.strip()).strip()
    return meta


def list_project_skills() -> List[dict]:
    """Liệt kê toàn bộ Skills có trong .agents/skills/*/SKILL.md."""
    skills: List[dict] = []
    if not SKILLS_DIR.is_dir():
        return skills

    for skill_dir in sorted(SKILLS_DIR.iterdir()):
        if not skill_dir.is_dir():
            continue
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            continue
        content = skill_file.read_text(encoding="utf-8", errors="replace")
        meta = _parse_frontmatter(content)
        skills.append(
            {
                "id": skill_dir.name,
                "name": meta.get("name") or skill_dir.name,
                "description": meta.get("description")
                or "Skill điều phối quy trình diễn họa kiến trúc.",
                "path": str(skill_file.resolve()),
                "line_count": len(content.splitlines()),
                "content": content,
            }
        )
    return skills


def list_project_rules() -> List[dict]:
    """Liệt kê toàn bộ Rules có trong .agents/rules/*.md."""
    rules: List[dict] = []
    if not RULES_DIR.is_dir():
        return rules

    for rule_file in sorted(RULES_DIR.glob("*.md")):
        content = rule_file.read_text(encoding="utf-8", errors="replace")
        rules.append(
            {
                "id": rule_file.stem,
                "name": rule_file.name,
                "path": str(rule_file.resolve()),
                "content": content,
            }
        )
    return rules


SKILL_DIRECTIVES: List[tuple[str, str]] = [
    (
        "sketchup-flow-workflow",
        "Follow structured multi-stage execution (Track A-E) and preserve PROJECT_DNA across every gate.",
    ),
    (
        "arch-render-prompt-pro",
        "Apply professional architectural photography standards: physically accurate PBR materials, "
        "realistic micro-imperfections, true-to-scale human/landscape proportions, 24mm tilt-shift lens.",
    ),
    (
        "synchronized-multiview-arch-render",
        "Maintain 100% cross-view consistency: identical facade cladding, exact window mullion color, "
        "fixed left-to-right site context map, same sky condition, and aligned 3D vanishing points.",
    ),
    (
        "sketchup-flow-multiview-render",
        "Deliver full-bleed edge-to-edge high-resolution architectural photography with clean, unobstructed framing across reference attachments.",
    ),
    (
        "sketchup-flow-urban-site-composite",
        "Blend the architectural mass seamlessly into its real urban/site context: comply with road right-of-way "
        "and sidewalk setbacks, zero sidewalk encroachment, coherent curb lines, and neighboring massing scale.",
    ),
    (
        "sketchup-expert-3d-modeling",
        "Respect every structural column, cornice, louver, railing, recessed glazing depth, and roof edge from the 3D SketchUp geometry.",
    ),
    (
        "archviz-visual-qa-inspector",
        "Ensure zero geometry drift, zero reversed left/right context, spotless newly completed surfaces, "
        "straight verticals, and complete watermark removal suitable for strict Visual QA PASS.",
    ),
    (
        "archviz-cinema-video-director",
        "Enforce zero architectural morphing and deliberate stabilized 24fps cinema camera physics "
        "(rigid walls/columns/mullions with subtle ambient motion in foliage, water, and sky reflections).",
    ),
    (
        "archviz-channel-router",
        "Adapt prompt clarity cleanly to the active AI channel strengths while maintaining strict architectural accuracy.",
    ),
    (
        "archviz-interior-staging-expert",
        "Use 3-layer architectural interior lighting (natural daylight, 3000K-3500K ambient cove, 2700K warm accents), "
        "tactile PBR wood/stone/linen finishes, and restrained editorial staging without altering fixed walls or millwork.",
    ),
    (
        "archviz-delivery-packager",
        "Produce crisp, color-consistent, watermark-free high-resolution imagery ready for client presentation and before/after comparison.",
    ),
]


def build_skill_prompt_directives(selected_skill_ids: List[str]) -> str:
    """Chuyển đổi các skill được bật + bài học tự tiến hóa thành chỉ dẫn kỹ thuật cô đọng chèn vào prompt render."""
    selected = set(selected_skill_ids or [])
    directives = [
        text
        for skill_id, text in SKILL_DIRECTIVES
        if skill_id in selected
    ]
    try:
        from core.self_evolution import get_active_evolution_directives

        evolved = get_active_evolution_directives(selected_skill_ids)
        if evolved:
            directives.append(evolved)
    except Exception:
        pass
    return " ".join(directives)
