from fastapi import APIRouter

router = APIRouter(prefix="/api/health", tags=["health"])


@router.get("", summary="Health check")
async def health_check():
    return {"status": "ok", "service": "complaint-ai"}
