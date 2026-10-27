from fastapi import APIRouter

from . import health, linux_lab, quizzes, runs, simulations, syllabus

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(syllabus.router)
api_router.include_router(simulations.router)
api_router.include_router(runs.router)
api_router.include_router(quizzes.router)
api_router.include_router(linux_lab.router)
