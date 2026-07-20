from fastapi import APIRouter, HTTPException, Query

from app.schemas.complaint import ComplaintRecord
from app.services.complaint_service import ComplaintService

router = APIRouter(prefix="/api/history", tags=["history"])
service = ComplaintService()


@router.get("", response_model=list[ComplaintRecord], summary="List complaint history")
async def list_history(skip: int = Query(default=0, ge=0), limit: int = Query(default=20, ge=1, le=100)):
    return await service.get_history(skip=skip, limit=limit)


@router.get("/{complaint_id}", response_model=ComplaintRecord, summary="Get one complaint")
async def get_history_item(complaint_id: str):
    return await service.get_by_id(complaint_id)


@router.patch("/{complaint_id}", response_model=ComplaintRecord, summary="Update complaint status")
async def update_history_item(complaint_id: str, update: dict[str, str]):
    return await service.update(complaint_id, update)


@router.delete("/{complaint_id}", summary="Delete complaint")
async def delete_history_item(complaint_id: str):
    await service.delete(complaint_id)
    return {"success": True, "message": "Complaint deleted"}
