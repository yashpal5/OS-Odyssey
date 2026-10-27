"""Syllabus catalogue access (FR-01). Content is data, not UI code."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from ..core.errors import NotFoundError

CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"


@lru_cache(maxsize=1)
def load_syllabus() -> dict[str, Any]:
    with (CONTENT_DIR / "syllabus.json").open(encoding="utf-8") as fh:
        data = json.load(fh)
    labs = {lab["id"]: lab for lab in data["labs"]}
    for unit in data["units"]:
        for topic in unit["topics"]:
            topic["unit"] = unit["number"]
            lab_id = topic.get("lab_id")
            topic["lab"] = labs.get(lab_id) if lab_id else None
    return data


def _counts(topics: list[dict[str, Any]]) -> dict[str, int]:
    labs = sum(1 for t in topics if t["coverage"] == "interactive_lab")
    available = sum(1 for t in topics if t.get("lab") and t["lab"]["status"] == "available")
    return {"topics": len(topics), "interactive_lab": labs, "guided": len(topics) - labs,
            "labs_available": available}


def syllabus_overview() -> dict[str, Any]:
    data = load_syllabus()
    units = []
    for unit in data["units"]:
        units.append(
            {
                "id": unit["id"],
                "number": unit["number"],
                "title": unit["title"],
                "summary": unit["summary"],
                "coverage": _counts(unit["topics"]),
                "topics": [
                    {
                        "id": t["id"],
                        "title": t["title"],
                        "coverage": t["coverage"],
                        "summary": t["summary"],
                        "lab_id": t.get("lab_id"),
                        "lab_status": t["lab"]["status"] if t.get("lab") else None,
                    }
                    for t in unit["topics"]
                ],
            }
        )
    all_topics = [t for u in data["units"] for t in u["topics"]]
    return {
        "schema_version": data["schema_version"],
        "content_status": data["content_status"],
        "coverage": _counts(all_topics),
        "labs": data["labs"],
        "units": units,
    }


def get_topic(topic_id: str) -> dict[str, Any]:
    data = load_syllabus()
    titles = {t["id"]: t["title"] for u in data["units"] for t in u["topics"]}
    for unit in data["units"]:
        for topic in unit["topics"]:
            if topic["id"] == topic_id:
                lesson_path = CONTENT_DIR / "lessons" / f"{topic_id}.md"
                lesson_md = lesson_path.read_text(encoding="utf-8") if lesson_path.is_file() else None
                return {
                    **topic,
                    "unit_title": unit["title"],
                    "related": [{"id": r, "title": titles.get(r, r)} for r in topic.get("related", [])],
                    "lesson_markdown": lesson_md,
                }
    raise NotFoundError(f"Topic '{topic_id}' was not found.")


def list_labs() -> list[dict[str, Any]]:
    return load_syllabus()["labs"]
