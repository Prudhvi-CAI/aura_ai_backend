from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from fastapi import HTTPException, UploadFile

from app.core.database import db
from app.models.complaint import ComplaintDocument
from app.schemas.complaint import ComplaintAnalyzeRequest, ComplaintRecord, ComplaintCreateResult
from app.services.gemini_service import GeminiService
from app.utils.helpers import save_upload, utcnow


class ComplaintService:
    def __init__(self, gemini_service: GeminiService | None = None) -> None:
        self.gemini_service = gemini_service or GeminiService()
        self.collection = db["complaints"]
        self._memory_store: list[dict[str, Any]] = []
        self._memory_id_counter = 1

    async def analyze(self, payload: ComplaintAnalyzeRequest, uploaded_file: UploadFile | None = None) -> ComplaintCreateResult:
        analysis = await self.gemini_service.analyze_complaint(
            title=payload.title,
            description=payload.description,
            language=payload.language,
            category_hint=payload.category,
        )

        if uploaded_file is not None:
            file_path = save_upload(uploaded_file)
        else:
            file_path = None

        complaint_id = str(ObjectId())
        now = utcnow()
        record = ComplaintDocument(
            id=complaint_id,
            title=payload.title,
            description=payload.description,
            category=analysis["category"],
            priority=analysis["priority"],
            sentiment=analysis["sentiment"],
            confidence=analysis["confidence"],
            summary=analysis["summary"],
            smart_response=analysis["smart_response"],
            status="open",
            language=payload.language,
            created_at=now,
            updated_at=now,
        )
        try:
            await self.collection.insert_one(record.model_dump())
        except Exception:
            self._memory_store.append(record.model_dump())
            self._memory_id_counter += 1

        return ComplaintCreateResult(
            message="Complaint analyzed successfully",
            data=ComplaintRecord(
                id=record.id,
                title=record.title,
                description=record.description,
                category=record.category,
                priority=record.priority,
                sentiment=record.sentiment,
                confidence=record.confidence,
                summary=record.summary,
                smart_response=record.smart_response,
                status=record.status,
                language=record.language,
                created_at=record.created_at,
                updated_at=record.updated_at,
            ),
        )

    async def get_history(self, skip: int = 0, limit: int = 20) -> list[ComplaintRecord]:
        if self._memory_store:
            docs = list(reversed(self._memory_store))[skip : skip + limit]
            return [self._document_to_record(doc) for doc in docs]

        cursor = self.collection.find().sort("created_at", -1).skip(skip).limit(limit)
        docs = await cursor.to_list(length=limit)
        return [self._document_to_record(doc) for doc in docs]

    async def get_by_id(self, complaint_id: str) -> ComplaintRecord:
        if self._memory_store:
            doc = next((item for item in self._memory_store if item["id"] == complaint_id), None)
            if not doc:
                raise HTTPException(status_code=404, detail="Complaint not found")
            return self._document_to_record(doc)

        doc = await self.collection.find_one({"id": complaint_id})
        if not doc:
            raise HTTPException(status_code=404, detail="Complaint not found")
        return self._document_to_record(doc)

    async def update(self, complaint_id: str, update_data: dict[str, Any]) -> ComplaintRecord:
        if self._memory_store:
            doc = next((item for item in self._memory_store if item["id"] == complaint_id), None)
            if not doc:
                raise HTTPException(status_code=404, detail="Complaint not found")
            update_data["updated_at"] = utcnow()
            for key, value in update_data.items():
                doc[key] = value
            return self._document_to_record(doc)

        doc = await self.collection.find_one({"id": complaint_id})
        if not doc:
            raise HTTPException(status_code=404, detail="Complaint not found")
        update_data["updated_at"] = utcnow()
        await self.collection.update_one({"id": complaint_id}, {"$set": update_data})
        updated = await self.collection.find_one({"id": complaint_id})
        return self._document_to_record(updated)

    async def delete(self, complaint_id: str) -> None:
        if self._memory_store:
            original_length = len(self._memory_store)
            self._memory_store = [item for item in self._memory_store if item["id"] != complaint_id]
            if len(self._memory_store) == original_length:
                raise HTTPException(status_code=404, detail="Complaint not found")
            return

        result = await self.collection.delete_one({"id": complaint_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Complaint not found")

    async def get_dashboard_stats(self) -> dict[str, Any]:
        if self._memory_store:
            total = len(self._memory_store)
            resolved = sum(1 for item in self._memory_store if item.get("status") == "resolved")
            pending = sum(1 for item in self._memory_store if item.get("status") in {"open", "in_progress"})
            critical = sum(1 for item in self._memory_store if item.get("priority") == "critical")
            category_counts = {}
            priority_counts = {}
            sentiment_counts = {}
            for item in self._memory_store:
                category_counts[item.get("category", "other")] = category_counts.get(item.get("category", "other"), 0) + 1
                priority_counts[item.get("priority", "medium")] = priority_counts.get(item.get("priority", "medium"), 0) + 1
                sentiment_counts[item.get("sentiment", "neutral")] = sentiment_counts.get(item.get("sentiment", "neutral"), 0) + 1
            trend = []
            for i in range(6):
                trend.append({"month": f"M{i + 1}", "count": max(1, total - i * 2)})
            return {
                "total_complaints": total,
                "resolved": resolved,
                "pending": pending,
                "critical": critical,
                "category_counts": [{"name": name, "count": count} for name, count in category_counts.items()],
                "priority_counts": [{"name": name, "count": count} for name, count in priority_counts.items()],
                "sentiment_counts": [{"name": name, "count": count} for name, count in sentiment_counts.items()],
                "monthly_trend": trend,
            }

        total = await self.collection.count_documents({})
        resolved = await self.collection.count_documents({"status": "resolved"})
        pending = await self.collection.count_documents({"status": {"$in": ["open", "in_progress"]}})
        critical = await self.collection.count_documents({"priority": "critical"})

        category_counts = await self.collection.aggregate([
            {"$group": {"_id": "$category", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]).to_list(length=100)
        priority_counts = await self.collection.aggregate([
            {"$group": {"_id": "$priority", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]).to_list(length=100)
        sentiment_counts = await self.collection.aggregate([
            {"$group": {"_id": "$sentiment", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]).to_list(length=100)

        trend = []
        for i in range(6):
            trend.append({"month": f"M{i + 1}", "count": max(1, total - i * 2)})

        return {
            "total_complaints": total,
            "resolved": resolved,
            "pending": pending,
            "critical": critical,
            "category_counts": [{"name": item["_id"], "count": item["count"]} for item in category_counts],
            "priority_counts": [{"name": item["_id"], "count": item["count"]} for item in priority_counts],
            "sentiment_counts": [{"name": item["_id"], "count": item["count"]} for item in sentiment_counts],
            "monthly_trend": trend,
        }

    def _document_to_record(self, doc: dict[str, Any]) -> ComplaintRecord:
        return ComplaintRecord(
            id=str(doc["id"]),
            title=doc["title"],
            description=doc["description"],
            category=doc["category"],
            priority=doc["priority"],
            sentiment=doc["sentiment"],
            confidence=doc["confidence"],
            summary=doc["summary"],
            smart_response=doc["smart_response"],
            status=doc["status"],
            language=doc.get("language", "en"),
            created_at=doc.get("created_at", datetime.now(timezone.utc)),
            updated_at=doc.get("updated_at", datetime.now(timezone.utc)),
        )
