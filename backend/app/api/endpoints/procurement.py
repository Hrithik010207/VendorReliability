"""
Procurement API Endpoints
Handles requests, approvals, purchase orders, tracking, and invoices.
Triggers event-driven email notifications on key workflow state changes.
"""
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app import schemas
from app.api import deps
from app.models.procurement import (
    ProcurementRequest, ProcurementApproval, PurchaseOrder,
    ProcurementStatus, ApprovalStatus, Invoice, PaymentStatus
)
from app.models.vendor import Vendor
from app.models.user import User
from app.services import procurement as proc_service
from app.services import email_service

router = APIRouter()

class AssignVendorPayload(BaseModel):
    vendor_id: int

class ApprovalPayload(BaseModel):
    approval_status: str # Approved | Rejected | Sent Back
    remarks: Optional[str] = None

class POStatusPayload(BaseModel):
    status: str # Draft | Approved | In Transit | Delivered | Cancelled
    remarks: Optional[str] = None

class NotifyEventPayload(BaseModel):
    to_email: str
    event_title: str
    event_description: str
    related_module: str
    related_id: str

@router.post("/notify-event")
def notify_custom_event(payload: NotifyEventPayload) -> Any:
    """Dispatches an event notification to the given email address and records it."""
    mail = email_service.send_event_notification_email(
        to_email=payload.to_email,
        event_title=payload.event_title,
        event_description=payload.event_description,
        related_module=payload.related_module,
        related_id=payload.related_id
    )
    return {"message": "Notification dispatched", "mail_id": mail.get("id"), "sent_via_smtp": mail.get("sent_via_smtp")}


@router.get("/requests")
def get_procurement_requests(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
) -> Any:
    q = db.query(ProcurementRequest)
    if status:
        q = q.filter(ProcurementRequest.status == status)
    requests = q.offset(skip).limit(limit).all()
    
    # Enrich with requester and vendor names
    result = []
    for r in requests:
        vendor_name = None
        if r.assigned_vendor_id:
            v = db.query(Vendor).filter(Vendor.id == r.assigned_vendor_id).first()
            if v:
                vendor_name = v.company_name
        requester_name = "Procurement Team"
        if r.requested_by:
            u = db.query(User).filter(User.id == r.requested_by).first()
            if u:
                requester_name = u.full_name
        
        result.append({
            "id": r.id,
            "request_number": r.request_number,
            "request_title": r.request_title,
            "department_name": r.department_name,
            "requested_by": r.requested_by,
            "requested_by_name": requester_name,
            "item_name": r.item_name,
            "product_category": r.product_category,
            "quantity": float(r.quantity) if r.quantity is not None else 0,
            "unit_of_measurement": r.unit_of_measurement,
            "estimated_budget": float(r.estimated_budget) if r.estimated_budget is not None else 0,
            "required_delivery_date": str(r.required_delivery_date),
            "priority": r.priority.value if hasattr(r.priority, "value") else str(r.priority),
            "business_justification": r.business_justification,
            "additional_remarks": r.additional_remarks,
            "status": r.status.value if hasattr(r.status, "value") else str(r.status),
            "assigned_vendor_id": r.assigned_vendor_id,
            "assigned_vendor_name": vendor_name,
            "created_at": r.created_at.isoformat() if r.created_at else None
        })
    return result


@router.post("/requests")
def create_procurement_request(
    *,
    db: Session = Depends(deps.get_db),
    payload: schemas.ProcurementRequestCreate,
) -> Any:
    user_id = 2 # Default Procurement Manager ID
    created = proc_service.create_procurement_request(db, payload, requested_by=user_id)
    
    # Send event notification email
    email_service.send_event_notification_email(
        to_email="procurement@vendor-iq.com",
        event_title=f"New Procurement Request Raised ({created.request_number})",
        event_description=f"Request '{created.request_title}' for {created.item_name} has been raised and is awaiting approval.",
        related_module="Procurement",
        related_id=created.request_number
    )
    return created


@router.post("/requests/{req_id}/approve")
def approve_request(
    req_id: int,
    payload: ApprovalPayload,
    db: Session = Depends(deps.get_db),
) -> Any:
    pr = db.query(ProcurementRequest).filter(ProcurementRequest.id == req_id).first()
    if not pr:
        raise HTTPException(status_code=404, detail="Procurement request not found")
    
    is_approved = payload.approval_status.lower() == "approved"
    pr.status = ProcurementStatus.APPROVED if is_approved else ProcurementStatus.CANCELLED
    
    approval = ProcurementApproval(
        request_id=pr.id,
        approval_status=ApprovalStatus.APPROVED if is_approved else ApprovalStatus.REJECTED,
        approved_by=2,
        remarks=payload.remarks
    )
    db.add(approval)
    db.commit()
    db.refresh(pr)

    # Trigger event notification email
    email_service.send_event_notification_email(
        to_email="procurement@vendor-iq.com",
        event_title=f"Procurement Request {pr.request_number} {payload.approval_status}",
        event_description=f"Request '{pr.request_title}' was marked as {payload.approval_status}. Remarks: {payload.remarks or 'N/A'}",
        related_module="Procurement",
        related_id=pr.request_number
    )
    return {"message": f"Request marked as {payload.approval_status}", "status": pr.status}


@router.post("/requests/{req_id}/vendor")
def assign_vendor(
    req_id: int,
    payload: AssignVendorPayload,
    db: Session = Depends(deps.get_db),
) -> Any:
    pr = db.query(ProcurementRequest).filter(ProcurementRequest.id == req_id).first()
    if not pr:
        raise HTTPException(status_code=404, detail="Procurement request not found")
    vendor = db.query(Vendor).filter(Vendor.id == payload.vendor_id).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    
    pr.assigned_vendor_id = vendor.id
    db.commit()
    db.refresh(pr)

    # Notify vendor & procurement manager
    email_service.send_event_notification_email(
        to_email=vendor.email,
        event_title=f"Vendor Assigned: Request {pr.request_number}",
        event_description=f"Congratulations, your company '{vendor.company_name}' has been assigned for procurement request {pr.request_number} ({pr.item_name}).",
        related_module="Procurement",
        related_id=pr.request_number
    )
    return {"message": "Vendor assigned successfully", "vendor_name": vendor.company_name}


@router.get("/purchase-orders")
def get_purchase_orders(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    orders = db.query(PurchaseOrder).offset(skip).limit(limit).all()
    result = []
    for po in orders:
        vendor_name = "Unknown Vendor"
        if po.vendor_id:
            v = db.query(Vendor).filter(Vendor.id == po.vendor_id).first()
            if v:
                vendor_name = v.company_name
        result.append({
            "id": po.id,
            "po_number": po.po_number,
            "request_id": po.request_id,
            "vendor_id": po.vendor_id,
            "vendor_name": vendor_name,
            "product_details": po.product_details,
            "quantity_ordered": float(po.quantity_ordered) if po.quantity_ordered is not None else 0,
            "unit_price": float(po.unit_price) if po.unit_price is not None else 0,
            "total_cost": float(po.total_cost) if po.total_cost is not None else 0,
            "tax_details": po.tax_details,
            "shipping_address": po.shipping_address,
            "expected_delivery_date": str(po.expected_delivery_date) if po.expected_delivery_date else None,
            "payment_terms": po.payment_terms,
            "po_status": po.po_status,
            "po_date": str(po.po_date) if po.po_date else None,
            "created_at": po.created_at.isoformat() if po.created_at else None
        })
    return result


@router.post("/purchase-orders")
def create_purchase_order(
    *,
    db: Session = Depends(deps.get_db),
    payload: schemas.PurchaseOrderCreate,
) -> Any:
    user_id = 2
    po = proc_service.create_purchase_order(db, payload, approved_by=user_id)
    
    vendor = db.query(Vendor).filter(Vendor.id == po.vendor_id).first()
    v_email = vendor.email if vendor else "vendor@vendor-iq.com"

    # Send event notification email
    email_service.send_event_notification_email(
        to_email=v_email,
        event_title=f"Purchase Order Generated: {po.po_number}",
        event_description=f"Purchase Order {po.po_number} has been officially issued for total amount ₹{float(po.total_cost):,.2f}.",
        related_module="Purchase Orders",
        related_id=po.po_number
    )
    return po


@router.patch("/purchase-orders/{po_id}/status")
def update_po_status(
    po_id: int,
    payload: POStatusPayload,
    db: Session = Depends(deps.get_db),
) -> Any:
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    if not po:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    po.po_status = payload.status
    db.commit()
    db.refresh(po)

    email_service.send_event_notification_email(
        to_email="procurement@vendor-iq.com",
        event_title=f"Purchase Order {po.po_number} Status Updated: {payload.status}",
        event_description=f"PO {po.po_number} is now marked as '{payload.status}'. Remarks: {payload.remarks or 'N/A'}",
        related_module="Purchase Orders",
        related_id=po.po_number
    )
    return {"message": "Status updated successfully", "status": po.po_status}
