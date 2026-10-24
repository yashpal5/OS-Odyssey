"""Syllabus catalogue integrity (FR-01): every topic is represented and linked correctly."""

from app.services.content import load_syllabus


def test_topic_ids_unique_and_related_links_resolve():
    data = load_syllabus()
    topics = [t for u in data["units"] for t in u["topics"]]
    ids = [t["id"] for t in topics]
    assert len(ids) == len(set(ids)), "duplicate topic ids"
    for t in topics:
        for rel in t.get("related", []):
            assert rel in ids, f"{t['id']} links to unknown topic {rel}"


def test_every_topic_has_learning_content():
    for unit in load_syllabus()["units"]:
        assert unit["topics"], f"unit {unit['number']} has no topics"
        for t in unit["topics"]:
            assert t["coverage"] in ("interactive_lab", "guided")
            assert t["summary"] and t["objectives"] and t["key_points"]


def test_lab_topics_reference_known_labs():
    data = load_syllabus()
    lab_ids = {lab["id"] for lab in data["labs"]}
    for unit in data["units"]:
        for t in unit["topics"]:
            if t["coverage"] == "interactive_lab":
                assert t.get("lab_id") in lab_ids, t["id"]
            else:
                assert "lab_id" not in t, t["id"]
