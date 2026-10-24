from fastapi import APIRouter

from ...services import content

router = APIRouter(prefix="/syllabus", tags=["syllabus"])


@router.get("")
def list_syllabus() -> dict:
    return content.syllabus_overview()


@router.get("/{topic_id}")
def get_topic(topic_id: str) -> dict:
    return content.get_topic(topic_id)
