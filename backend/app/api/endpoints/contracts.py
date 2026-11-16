"""
Contract & Compliance Management Endpoints
Module 6: Contract Repository, Renewals, Compliance Monitoring & Certifications
"""
from typing import Any, List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api import deps
from app.models.contract import (
    Contract, ContractRenewal, Certification, ComplianceRecord, ContractStatus
)
from app.schemas import contract as schemas

router = APIRouter()


@router.get("/", response_model=List[schemas.ContractOut])
def get_contracts(
    vendor_id: Optional[int] = None,
    status: Optional[str] = None,
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(deps.get_db),
) -> Any:
    q = db.query(Contract)
    if vendor_id:
        q = q.filter(Contract.vendor_id == vendor_id)
    if status and status != "All":
        q = q.filter(Contract.status == status)
    if category and category != "All":
        q = q.filter(Contract.category == category)
    return q.offset(skip).limit(limit).all()


@router.get("/expiring", response_model=List[schemas.ContractOut])
def get_expiring_contracts(
    days: int = Query(30, ge=1, le=180),
    db: Session = Depends(deps.get_db),
) -> Any:
    now = datetime.utcnow()
    target = now + timedelta(days=days)
    return db.query(Contract).filter(
        Contract.end_date >= now,
        Contract.end_date <= target,
        Contract.status != ContractStatus.EXPIRED,
        Contract.status != ContractStatus.TERMINATED
    ).all()


@router.get("/{contract_id}", response_model=schemas.ContractOut)
def get_contract(
    contract_id: int,
    db: Session = Depends(deps.get_db),
) -> Any:
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract


@router.post("/", response_model=schemas.ContractOut)
def create_contract(
    payload: schemas.ContractCreate,
    db: Session = Depends(deps.get_db),
) -> Any:
    existing = db.query(Contract).filter(Contract.contract_number == payload.contract_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="Contract number already exists")
    
    contract = Contract(**payload.model_dump())
    db.add(contract)
    db.commit()
    db.refresh(contract)
    return contract


@router.put("/{contract_id}", response_model=schemas.ContractOut)
def update_contract(
    contract_id: int,
    payload: schemas.ContractUpdate,
    db: Session = Depends(deps.get_db),
) -> Any:
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    update_data = payload.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(contract, field, val)
    
    db.commit()
    db.refresh(contract)
    return contract


@router.post("/{contract_id}/renew", response_model=schemas.ContractRenewalOut)
def renew_contract(
    contract_id: int,
    payload: schemas.ContractRenewalBase,
    db: Session = Depends(deps.get_db),
) -> Any:
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    prev_end = contract.end_date
    renewal = ContractRenewal(
        contract_id=contract.id,
        previous_end_date=prev_end,
        new_end_date=payload.new_end_date,
        renewed_by=payload.renewed_by,
        notes=payload.notes,
    )
    contract.end_date = payload.new_end_date
    contract.status = ContractStatus.ACTIVE
    
    db.add(renewal)
    db.commit()
    db.refresh(renewal)
    return renewal


# ─── CERTIFICATIONS ──────────────────────────────────────────────────────────

@router.get("/certifications/", response_model=List[schemas.CertificationOut])
def get_certifications(
    vendor_id: Optional[int] = None,
    db: Session = Depends(deps.get_db),
) -> Any:
    q = db.query(Certification)
    if vendor_id:
        q = q.filter(Certification.vendor_id == vendor_id)
    return q.all()


@router.post("/certifications/", response_model=schemas.CertificationOut)
def create_certification(
    payload: schemas.CertificationCreate,
    db: Session = Depends(deps.get_db),
) -> Any:
    cert = Certification(**payload.model_dump())
    db.add(cert)
    db.commit()
    db.refresh(cert)
    return cert


# ─── COMPLIANCE RECORDS ──────────────────────────────────────────────────────

@router.get("/compliance/", response_model=List[schemas.ComplianceRecordOut])
def get_compliance_records(
    vendor_id: Optional[int] = None,
    db: Session = Depends(deps.get_db),
) -> Any:
    q = db.query(ComplianceRecord)
    if vendor_id:
        q = q.filter(ComplianceRecord.vendor_id == vendor_id)
    return q.all()


@router.post("/compliance/", response_model=schemas.ComplianceRecordOut)
def create_compliance_record(
    payload: schemas.ComplianceRecordCreate,
    db: Session = Depends(deps.get_db),
) -> Any:
    record = ComplianceRecord(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
