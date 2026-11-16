"""
AI Intelligence Endpoints powered by Coarena Free Model API
Supports OpenAI-compatible chat completions and feedback rating.
"""
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api import deps
from app.services import ai_service
from app.models.vendor import Vendor
from app.models.procurement import PurchaseOrder

router = APIRouter()


class ChatMessage(BaseModel):
    role: str = Field(..., description="Role: 'system', 'user', or 'assistant'")
    content: str = Field(..., description="Message text content")


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    model: Optional[str] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 1200
    api_key: Optional[str] = None


class FeedbackRequest(BaseModel):
    request_id: str = Field(..., description="Request ID of the AI reply being rated")
    rating: Optional[str] = Field("up", description="'up' for thumbs up, 'down' for thumbs down, or null")
    tags: Optional[List[str]] = Field(default=[], description="Feedback tags e.g. ['helpful', 'fast']")
    note: Optional[str] = Field(default="", description="Optional commentary up to 2000 chars")
    api_key: Optional[str] = None


class VendorAssessmentRequest(BaseModel):
    vendor_id: int
    model: Optional[str] = None
    custom_question: Optional[str] = None


@router.get("/models")
def get_ai_models() -> Any:
    """List all available models dynamically from Coarena."""
    return ai_service.list_models()


@router.post("/chat")
def create_chat(payload: ChatRequest) -> Any:
    """Generate response using Coarena's Model API."""
    msgs = [{"role": m.role, "content": m.content} for m in payload.messages]
    result = ai_service.create_chat_completion(
        messages=msgs,
        model=payload.model,
        temperature=payload.temperature or 0.7,
        max_tokens=payload.max_tokens or 1200,
        api_key=payload.api_key,
    )
    return result


@router.post("/feedback")
def submit_feedback(payload: FeedbackRequest) -> Any:
    """
    Rate a model response using Coarena's feedback endpoint:
    POST https://coarena.ai/api/v1/feedback
    """
    return ai_service.submit_feedback(
        request_id=payload.request_id,
        rating=payload.rating,
        tags=payload.tags,
        note=payload.note,
        api_key=payload.api_key,
    )


@router.post("/vendor-assessment")
def generate_vendor_assessment(
    payload: VendorAssessmentRequest,
    db: Session = Depends(deps.get_db),
) -> Any:
    """
    Generate an AI reliability & risk assessment for a specific vendor in the database.
    """
    vendor = db.query(Vendor).filter(Vendor.id == payload.vendor_id).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    pos = db.query(PurchaseOrder).filter(PurchaseOrder.vendor_id == vendor.id).all()
    completed = [p for p in pos if str(p.po_status).lower() in ("completed", "approved", "delivered")]

    vendor_summary = (
        f"Vendor Name: {vendor.company_name}\n"
        f"Category: {vendor.category}\n"
        f"Status: {vendor.status}\n"
        f"Total POs: {len(pos)} (Completed: {len(completed)})\n"
        f"GSTIN: {vendor.tax_id}\n"
    )

    system_prompt = (
        "You are an expert Chief Procurement Officer and Vendor Reliability Intelligence AI. "
        "Analyze the provided vendor metrics and produce an actionable 3-point reliability summary, "
        "risk mitigation recommendations, and suitable procurement actions."
    )

    user_prompt = f"Analyze this vendor profile:\n{vendor_summary}"
    if payload.custom_question:
        user_prompt += f"\nSpecific Question: {payload.custom_question}"

    result = ai_service.create_chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        model=payload.model,
    )

    return {
        "vendor_id": vendor.id,
        "vendor_name": vendor.company_name,
        "assessment": result["content"],
        "request_id": result["request_id"],
        "model": result["model"],
        "is_fallback": result.get("is_fallback", False),
    }
