"""
Contract and Compliance Models
Module 6: Contract Repository, Renewals, Compliance Monitoring & Certifications
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
import enum
from app.database import Base


class ContractStatus(str, enum.Enum):
    ACTIVE = "Active"
    EXPIRING_SOON = "Expiring Soon"
    EXPIRED = "Expired"
    TERMINATED = "Terminated"
    DRAFT = "Draft"
    PENDING_APPROVAL = "Pending Approval"


class CertificationStatus(str, enum.Enum):
    VALID = "Valid"
    EXPIRING_SOON = "Expiring Soon"
    EXPIRED = "Expired"
    REVOKED = "Revoked"


class ComplianceStatus(str, enum.Enum):
    COMPLIANT = "Compliant"
    PARTIALLY_COMPLIANT = "Partially Compliant"
    NON_COMPLIANT = "Non-Compliant"
    UNDER_REVIEW = "Under Review"


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, index=True)
    contract_number = Column(String(64), unique=True, index=True, nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    vendor_name = Column(String(128), nullable=False)
    title = Column(String(255), nullable=False)
    category = Column(String(64), default="General")
    contract_type = Column(String(64), default="Fixed Price")
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    total_value = Column(Float, default=0.0)
    currency = Column(String(10), default="INR")
    payment_terms = Column(String(64), default="Net 30")
    auto_renew = Column(Boolean, default=False)
    renewal_notice_days = Column(Integer, default=30)
    status = Column(SQLEnum(ContractStatus), default=ContractStatus.ACTIVE)
    document_url = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    vendor = relationship("Vendor", backref="contracts")
    renewals = relationship("ContractRenewal", back_populates="contract", cascade="all, delete-orphan")


class ContractRenewal(Base):
    __tablename__ = "contract_renewals"

    id = Column(Integer, primary_key=True, index=True)
    contract_id = Column(Integer, ForeignKey("contracts.id"), nullable=False)
    previous_end_date = Column(DateTime, nullable=False)
    new_end_date = Column(DateTime, nullable=False)
    renewed_by = Column(String(128), nullable=False)
    notes = Column(Text, nullable=True)
    renewed_at = Column(DateTime, default=datetime.utcnow)

    contract = relationship("Contract", back_populates="renewals")


class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    vendor_name = Column(String(128), nullable=False)
    name = Column(String(128), nullable=False) # e.g. ISO 9001, CMMI Level 5
    issuing_authority = Column(String(128), nullable=False)
    certificate_number = Column(String(64), nullable=False)
    issue_date = Column(DateTime, nullable=False)
    expiry_date = Column(DateTime, nullable=False)
    status = Column(SQLEnum(CertificationStatus), default=CertificationStatus.VALID)
    document_url = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    vendor = relationship("Vendor", backref="certifications")


class ComplianceRecord(Base):
    __tablename__ = "compliance_records"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    vendor_name = Column(String(128), nullable=False)
    compliance_type = Column(String(64), nullable=False) # e.g. GST Compliance, Labor Laws, Environmental
    requirement = Column(String(255), nullable=False)
    status = Column(SQLEnum(ComplianceStatus), default=ComplianceStatus.COMPLIANT)
    last_audit_date = Column(DateTime, nullable=True)
    next_audit_date = Column(DateTime, nullable=True)
    auditor_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    vendor = relationship("Vendor", backref="compliance_records")
