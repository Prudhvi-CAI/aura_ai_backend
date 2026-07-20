from fastapi import APIRouter

from app.services.complaint_service import ComplaintService

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])
service = ComplaintService()


@router.get("", summary="Get dashboard metrics")
async def get_dashboard():
    return await service.get_dashboard_stats()
