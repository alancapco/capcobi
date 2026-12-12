"""V2 routers"""
from fastapi import APIRouter

from src.web.v2.routers import stream_agent

router = APIRouter()
router.include_router(stream_agent.router)
