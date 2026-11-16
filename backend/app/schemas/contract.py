from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from app.models.contract import ContractStatus, CertificationStatus, ComplianceStatus


class ContractRenewalBase(BaseModel):
    new_end_date: datetime
    renewed_by: str
    notes: Optional[str] = None


class ContractRenewalCreate(ContractRenewalBase):
    contract_id: int


class ContractRenewalOut(ContractRenewalBase):
    id: int
    contract_id: int
    previous_end_date: datetime
    renewed_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ContractBase(BaseModel):
    contract_number: str
    vendor_id: int
    vendor_name: str
    title: str
    category: Optional[str] = "General"
    contract_type: Optional[str] = "Fixed Price"
    start_date: datetime
    end_date: datetime
    total_value: Optional[float] = 0.0
    currency: Optional[str] = "INR"
    payment_terms: Optional[str] = "Net 30"
    auto_renew: Optional[bool] = False
    renewal_notice_days: Optional[int] = 30
    status: Optional[ContractStatus] = ContractStatus.ACTIVE
    document_url: Optional[str] = None


class ContractCreate(ContractBase):
    pass


class ContractUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    end_date: Optional[datetime] = None
    total_value: Optional[float] = None
    payment_terms: Optional[str] = None
    auto_renew: Optional[bool] = None
    status: Optional[ContractStatus] = None
    document_url: Optional[str] = None


class ContractOut(ContractBase):
    id: int
    created_at: datetime
    updated_at: datetime
    renewals: List[ContractRenewalOut] = []
    model_config = ConfigDict(from_attributes=True)


class CertificationBase(BaseModel):
    vendor_id: int
    vendor_name: str
    name: str
    issuing_authority: str
    certificate_number: str
    issue_date: datetime
    expiry_date: datetime
    status: Optional[CertificationStatus] = CertificationStatus.VALID
    document_url: Optional[str] = None


class CertificationCreate(CertificationBase):
    pass


class CertificationOut(CertificationBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ComplianceRecordBase(BaseModel):
    vendor_id: int
    vendor_name: str
    compliance_type: str
    requirement: str
    status: Optional[ComplianceStatus] = ComplianceStatus.COMPLIANT
    last_audit_date: Optional[datetime] = None
    next_audit_date: Optional[datetime] = None
    auditor_notes: Optional[str] = None


class ComplianceRecordCreate(ComplianceRecordBase):
    pass


class ComplianceRecordOut(ComplianceRecordBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
