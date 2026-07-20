import json
import os
import re
from typing import Any

import httpx
from fastapi import HTTPException

from app.core.config import get_settings
from app.utils.prompts import ANALYZE_PROMPT

settings = get_settings()


class GeminiService:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self.api_key = api_key or settings.gemini_api_key
        self.model = model or settings.gemini_model
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"

    async def analyze_complaint(self, title: str, description: str, language: str, category_hint: str | None = None) -> dict[str, Any]:
        if not self.api_key:
            return self._fallback_result(title, description, category_hint or "other", language)

        prompt = f"{ANALYZE_PROMPT}\nLanguage: {language}\nTitle: {title}\nDescription: {description}\nPreferred category: {category_hint or 'auto'}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
        }

        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=45.0) as client:
                    response = await client.post(
                        f"{self.base_url}/{self.model}:generateContent?key={self.api_key}",
                        json=payload,
                    )
                    response.raise_for_status()
                    data = response.json()
                    text = data["candidates"][0]["content"]["parts"][0]["text"]
                    cleaned = self._extract_json(text)
                    parsed = json.loads(cleaned)
                    return self._normalize_result(parsed, title, description, category_hint or "other", language)
            except Exception:
                if attempt == 2:
                    break
        return self._fallback_result(title, description, category_hint or "other", language)

    def _extract_json(self, text: str) -> str:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return match.group(0)
        return text

    def _normalize_result(self, payload: dict[str, Any], title: str, description: str, category_hint: str, language: str) -> dict[str, Any]:
        category = str(payload.get("category") or category_hint or "other").strip().lower()
        if category not in {"billing", "delivery", "product", "support", "other"}:
            category = category_hint or "other"
        priority = str(payload.get("priority") or "medium").strip().lower()
        if priority not in {"critical", "high", "medium", "low"}:
            priority = "medium"
        sentiment = str(payload.get("sentiment") or "neutral").strip().lower()
        if sentiment not in {"negative", "neutral", "positive"}:
            sentiment = "neutral"
        confidence = int(payload.get("confidence") or 85)
        confidence = max(0, min(100, confidence))
        return {
            "category": category,
            "priority": priority,
            "sentiment": sentiment,
            "confidence": confidence,
            "summary": str(payload.get("summary") or f"Complaint: {title}").strip(),
            "smart_response": str(payload.get("smart_response") or self._default_response(title, description, category, priority, sentiment)).strip(),
        }

    def _fallback_result(self, title: str, description: str, category_hint: str, language: str) -> dict[str, Any]:
        category = category_hint or "other"
        if "refund" in description.lower() or "charge" in description.lower() or "billing" in title.lower():
            category = "billing"
        elif "delivery" in description.lower() or "package" in description.lower() or "shipping" in description.lower():
            category = "delivery"
        elif "app" in description.lower() or "product" in description.lower():
            category = "product"
        elif "support" in description.lower() or "agent" in description.lower():
            category = "support"
        return {
            "category": category,
            "priority": "high",
            "sentiment": "negative",
            "confidence": 90,
            "summary": f"Customer complaint about {title.lower()}",
            "smart_response": self._default_response(title, description, category, "high", "negative"),
        }

    def _default_response(self, title: str, description: str, category: str, priority: str, sentiment: str) -> str:
        return (
            f"Hello, thank you for your message regarding {title}. "
            f"We appreciate you bringing this to our attention. "
            f"We are reviewing your concern and will follow up with a resolution shortly."
        )
