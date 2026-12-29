"""Core storage and reporting functions for Shorts Workflow Kit."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

DATA_FILE = Path("shorts_workflow_data.json")
STATUSES = {"idea", "script", "production", "editing", "scheduled", "published"}


def load_items(path: Path = DATA_FILE) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, list):
        raise ValueError(f"{path} must contain a JSON list.")
    return data


def save_items(items: list[dict[str, Any]], path: Path = DATA_FILE) -> None:
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def add_item(title: str, hook: str = "", format: str = "9:16",
             duration: int = 30, path: Path = DATA_FILE) -> dict[str, Any]:
    if not title.strip():
        raise ValueError("Title cannot be empty.")
    if duration <= 0:
        raise ValueError("Duration must be a positive number.")
    items = load_items(path)
    next_id = max((int(item.get("id", 0)) for item in items), default=0) + 1
    item = {
        "id": next_id,
        "title": title.strip(),
        "hook": hook.strip(),
        "format": format,
        "duration_seconds": duration,
        "status": "idea",
        "script": "",
        "visual_notes": "",
        "caption": "",
    }
    items.append(item)
    save_items(items, path)
    return item


def set_status(item_id: int, status: str, path: Path = DATA_FILE) -> dict[str, Any]:
    if status not in STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(sorted(STATUSES))}")
    items = load_items(path)
    for item in items:
        if int(item.get("id", -1)) == item_id:
            item["status"] = status
            save_items(items, path)
            return item
    raise KeyError(f"No video found with id {item_id}.")


def production_brief(item: dict[str, Any]) -> str:
    return f\"\"\"# Production brief: {item['title']}

- **ID:** {item['id']}
- **Status:** {item.get('status', 'idea')}
- **Format:** {item.get('format', '9:16')}
- **Target duration:** {item.get('duration_seconds', 30)} seconds

## Opening hook

{item.get('hook') or '_Add the first 1–3 second hook._'}

## Script

{item.get('script') or '_Add narration, dialogue, or on-screen action._'}

## Visual direction

{item.get('visual_notes') or '_Describe shots, characters, setting, camera movement, and visual continuity._'}

## Caption

{item.get('caption') or '_Write the caption and relevant hashtags._'}

## Production checklist

- [ ] Hook is clear in the opening seconds
- [ ] Story has a beginning, development, and payoff
- [ ] Visuals are consistent across shots
- [ ] Audio and subtitles have been checked
- [ ] Export is vertical and correctly framed
- [ ] Title, description, and caption are proofread
- [ ] Final video has been reviewed before publishing
\"\"\"


def _normalise_key(key: str) -> str:
    return " ".join(key.strip().lower().replace("_", " ").split())


def _number(value: Any) -> float:
    if value is None:
        return 0.0
    cleaned = str(value).replace(",", "").replace(" ", "")
    if cleaned.endswith("%"):
        cleaned = cleaned[:-1]
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def analyse_csv(csv_path: Path) -> dict[str, Any]:
    if not csv_path.exists():
        raise FileNotFoundError(csv_path)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV has no header row.")
        rows = list(reader)

    keys = {_normalise_key(k): k for k in reader.fieldnames if k}
    title_key = next((keys[k] for k in ("video title", "title", "video") if k in keys), None)
    views_key = next((keys[k] for k in ("views", "view count") if k in keys), None)
    likes_key = next((keys[k] for k in ("likes", "like count") if k in keys), None)
    comments_key = next((keys[k] for k in ("comments", "comment count") if k in keys), None)

    if not views_key:
        raise ValueError("Could not find a Views column. Export a CSV with a 'Views' header.")

    results = []
    for row in rows:
        results.append({
            "title": (row.get(title_key, "") if title_key else "").strip() or "(untitled)",
            "views": _number(row.get(views_key)),
            "likes": _number(row.get(likes_key)) if likes_key else 0,
            "comments": _number(row.get(comments_key)) if comments_key else 0,
        })

    total_views = sum(r["views"] for r in results)
    total_likes = sum(r["likes"] for r in results)
    total_comments = sum(r["comments"] for r in results)
    top = sorted(results, key=lambda r: r["views"], reverse=True)[:5]
    return {
        "video_count": len(results),
        "total_views": total_views,
        "total_likes": total_likes,
        "total_comments": total_comments,
        "top_videos": top,
    }
