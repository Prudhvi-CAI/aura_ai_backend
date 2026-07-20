from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from app.schemas.complaint import ComplaintAnalyzeRequest, ComplaintCreateResult
from app.services.complaint_service import ComplaintService

router = APIRouter(prefix="/api/complaints", tags=["complaints"])
service = ComplaintService()


@router.post("/analyze", response_model=ComplaintCreateResult, summary="Analyze a complaint")
async def analyze_complaint(
    request: Request,
    title: Annotated[str, Form()] = "",
    description: Annotated[str, Form()] = "",
    language: Annotated[str, Form()] = "en",
    category: Annotated[str | None, Form()] = None,
    file: UploadFile | None = File(default=None),
):
    payload_data = None
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        payload_data = await request.json()

    if payload_data is not None:
        payload = ComplaintAnalyzeRequest(**payload_data)
    else:
        if not title.strip() or not description.strip():
            raise HTTPException(status_code=422, detail="Title and description are required")
        payload = ComplaintAnalyzeRequest(title=title, description=description, language=language, category=category)

    return await service.analyze(payload, uploaded_file=file)
