"""
Database Seeder for VendorIQ
Populates registered users, vendors, procurement requests, purchase orders, and invoices.
"""
from datetime import datetime, date
from app.database import SessionLocal, Base, engine
from app.models.user import User, UserRole
from app.models.vendor import Vendor, VendorStatus, VendorApprovalStatus
from app.models.procurement import (
    ProcurementRequest, ProcurementPriority, ProcurementStatus,
    PurchaseOrder, DeliveryStatus, Invoice, PaymentStatus
)
from app.core import security

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        # 1. Seed Registered Users
        default_users = [
            {
                "email": "admin@vendor-iq.com",
                "full_name": "Hrithik Sharma",
                "role": UserRole.ADMIN,
                "employee_id": "EMP-ADMIN-01",
                "mobile_number": "+91 98765 43210"
            },
            {
                "email": "procurement@vendor-iq.com",
                "full_name": "Rohan Verma",
                "role": UserRole.PROCUREMENT_MANAGER,
                "employee_id": "EMP-PROC-02",
                "mobile_number": "+91 98765 43211"
            },
            {
                "email": "supplychain@vendor-iq.com",
                "full_name": "Priya Nair",
                "role": UserRole.SUPPLY_CHAIN_MANAGER,
                "employee_id": "EMP-SCM-03",
                "mobile_number": "+91 98765 43212"
            },
            {
                "email": "vendor@vendor-iq.com",
                "full_name": "Vikram Mehta",
                "role": UserRole.VENDOR,
                "company_name": "TechCorp Solutions Pvt Ltd",
                "mobile_number": "+91 98765 43213"
            },
            {
                "email": "finance@vendor-iq.com",
                "full_name": "Ananya Iyer",
                "role": UserRole.FINANCE_OFFICER,
                "employee_id": "EMP-FIN-05",
                "mobile_number": "+91 98765 43214"
            },
            {
                "email": "auditor@vendor-iq.com",
                "full_name": "Sanjay Patel",
                "role": UserRole.AUDITOR,
                "employee_id": "EMP-AUD-06",
                "mobile_number": "+91 98765 43215"
            },
            # Common Google Accounts
            {
                "email": "hrithik.admin@gmail.com",
                "full_name": "Hrithik Sharma",
                "role": UserRole.ADMIN,
                "employee_id": "EMP-G-001",
                "mobile_number": "+91 98111 22233"
            },
            {
                "email": "procurement.team@gmail.com",
                "full_name": "Rohan Verma",
                "role": UserRole.PROCUREMENT_MANAGER,
                "employee_id": "EMP-G-002",
                "mobile_number": "+91 98222 33344"
            }
        ]

        pwd_hash = security.get_password_hash("password123")
        for u in default_users:
            existing = db.query(User).filter(User.email == u["email"]).first()
            if not existing:
                user = User(
                    email=u["email"],
                    hashed_password=pwd_hash,
                    full_name=u["full_name"],
                    role=u["role"],
                    employee_id=u.get("employee_id"),
                    company_name=u.get("company_name"),
                    mobile_number=u.get("mobile_number"),
                    is_active=True
                )
                db.add(user)
        db.commit()
        print("Users seeded successfully.")

        # 2. Seed Vendors
        default_vendors = [
            {
                "vendor_code": "VND-001",
                "company_name": "TechCorp Solutions Pvt Ltd",
                "category": "IT Vendors",
                "contact_person": "Vikram Mehta",
                "email": "contact@techcorp.in",
                "phone": "+91 98100 12345",
                "gst_number": "27AAACT1234A1Z5",
                "pan_number": "AAACT1234A",
                "status": VendorStatus.ACTIVE,
                "approval_status": VendorApprovalStatus.APPROVED,
                "city": "Mumbai",
                "state": "Maharashtra"
            },
            {
                "vendor_code": "VND-002",
                "company_name": "Global Logistics & Freight",
                "category": "Logistics Partners",
                "contact_person": "Rahul Sharma",
                "email": "ops@globallogistics.in",
                "phone": "+91 98200 23456",
                "gst_number": "27AABCG5678B1Z2",
                "pan_number": "AABCG5678B",
                "status": VendorStatus.ACTIVE,
                "approval_status": VendorApprovalStatus.APPROVED,
                "city": "Pune",
                "state": "Maharashtra"
            },
            {
                "vendor_code": "VND-003",
                "company_name": "Zenith Office Supplies",
                "category": "Service Providers",
                "contact_person": "Anita Desai",
                "email": "sales@zenithsupplies.com",
                "phone": "+91 98300 34567",
                "gst_number": "29AABCZ9012C1Z8",
                "pan_number": "AABCZ9012C",
                "status": VendorStatus.ACTIVE,
                "approval_status": VendorApprovalStatus.APPROVED,
                "city": "Bengaluru",
                "state": "Karnataka"
            },
            {
                "vendor_code": "VND-004",
                "company_name": "EquipMax Machinery Ltd",
                "category": "Equipment Vendors",
                "contact_person": "Suresh Patel",
                "email": "info@equipmax.co.in",
                "phone": "+91 98400 45678",
                "gst_number": "24AABCE3456D1Z1",
                "pan_number": "AABCE3456D",
                "status": VendorStatus.ACTIVE,
                "approval_status": VendorApprovalStatus.APPROVED,
                "city": "Ahmedabad",
                "state": "Gujarat"
            },
            {
                "vendor_code": "VND-005",
                "company_name": "NovaSec Systems Pvt Ltd",
                "category": "IT Vendors",
                "contact_person": "Arun Kumar",
                "email": "support@novasec.in",
                "phone": "+91 98500 56789",
                "gst_number": "07AABCN7890E1Z4",
                "pan_number": "AABCN7890E",
                "status": VendorStatus.ACTIVE,
                "approval_status": VendorApprovalStatus.APPROVED,
                "city": "New Delhi",
                "state": "Delhi"
            }
        ]

        for v in default_vendors:
            existing = db.query(Vendor).filter(Vendor.vendor_code == v["vendor_code"]).first()
            if not existing:
                vendor = Vendor(**v)
                db.add(vendor)
        db.commit()
        print("Vendors seeded successfully.")

        # 3. Seed Procurement Requests
        default_prs = [
            {
                "request_number": "PR-2026-0001",
                "request_title": "Developer Workstations – Q3 Refresh",
                "department_name": "Engineering",
                "requested_by": 2,
                "item_name": "Intel i9 Workstation (32 GB RAM, 1 TB NVMe)",
                "product_category": "IT Hardware",
                "quantity": 8,
                "unit_of_measurement": "Units",
                "estimated_budget": 960000,
                "required_delivery_date": date(2026, 8, 15),
                "priority": ProcurementPriority.HIGH,
                "business_justification": "Current workstations are failing CI/CD builds",
                "status": ProcurementStatus.ORDERED,
                "assigned_vendor_id": 1
            },
            {
                "request_number": "PR-2026-0002",
                "request_title": "Office Ergonomic Chairs",
                "department_name": "Operations",
                "requested_by": 2,
                "item_name": "High-back Mesh Ergonomic Office Chair",
                "product_category": "Office Furniture",
                "quantity": 25,
                "unit_of_measurement": "Units",
                "estimated_budget": 375000,
                "required_delivery_date": date(2026, 8, 20),
                "priority": ProcurementPriority.MEDIUM,
                "business_justification": "Expansion of Operations floor",
                "status": ProcurementStatus.APPROVED,
                "assigned_vendor_id": 3
            }
        ]

        for pr in default_prs:
            existing = db.query(ProcurementRequest).filter(ProcurementRequest.request_number == pr["request_number"]).first()
            if not existing:
                db_pr = ProcurementRequest(**pr)
                db.add(db_pr)
        db.commit()
        print("Procurement requests seeded.")

        # 4. Seed Purchase Orders
        default_pos = [
            {
                "po_number": "PO-2026-0001",
                "request_id": 1,
                "vendor_id": 1,
                "product_details": "Intel i9 Workstation (32 GB RAM, 1 TB NVMe) x 8 units",
                "quantity_ordered": 8,
                "unit_price": 120000,
                "total_cost": 960000,
                "tax_details": "GST 18%",
                "po_status": "Approved",
                "po_date": date(2026, 7, 10),
                "expected_delivery_date": date(2026, 8, 15),
                "payment_terms": "Net 30",
                "shipping_address": "VendorIQ HQ, Sector 5, Salt Lake, Kolkata 700091",
                "approved_by": 2
            }
        ]

        for po in default_pos:
            existing = db.query(PurchaseOrder).filter(PurchaseOrder.po_number == po["po_number"]).first()
            if not existing:
                db_po = PurchaseOrder(**po)
                db.add(db_po)
        db.commit()
        print("Purchase orders seeded.")

        # 5. Seed Contracts & Compliance
        from app.models.contract import Contract, ContractStatus, Certification, ComplianceRecord, ComplianceStatus
        default_contracts = [
            {
                "contract_number": "CNT-2026-001",
                "vendor_id": 1,
                "vendor_name": "Apex Industrial Supplies Ltd",
                "title": "Annual Raw Materials Supply Framework Agreement",
                "category": "Raw Materials",
                "contract_type": "Framework Agreement",
                "start_date": datetime(2026, 1, 1),
                "end_date": datetime(2026, 12, 31),
                "total_value": 4500000.0,
                "currency": "INR",
                "payment_terms": "Net 30",
                "auto_renew": True,
                "renewal_notice_days": 45,
                "status": ContractStatus.ACTIVE,
            },
            {
                "contract_number": "CNT-2026-002",
                "vendor_id": 2,
                "vendor_name": "Nexus IT Systems Pvt Ltd",
                "title": "Cloud Infrastructure & Server Maintenance MSA",
                "category": "IT Services",
                "contract_type": "Master Service Agreement",
                "start_date": datetime(2026, 3, 1),
                "end_date": datetime(2026, 8, 30),
                "total_value": 1850000.0,
                "currency": "INR",
                "payment_terms": "Net 15",
                "auto_renew": False,
                "renewal_notice_days": 30,
                "status": ContractStatus.EXPIRING_SOON,
            }
        ]
        for c in default_contracts:
            if not db.query(Contract).filter(Contract.contract_number == c["contract_number"]).first():
                db.add(Contract(**c))
        db.commit()
        print("Contracts seeded.")

        # 6. Seed Certifications & Compliance
        default_certs = [
            {
                "vendor_id": 1,
                "vendor_name": "Apex Industrial Supplies Ltd",
                "name": "ISO 9001:2015 Quality Management",
                "issuing_authority": "BSI Global",
                "certificate_number": "CERT-ISO-9001-8842",
                "issue_date": datetime(2024, 6, 1),
                "expiry_date": datetime(2027, 6, 1),
            },
            {
                "vendor_id": 2,
                "vendor_name": "Nexus IT Systems Pvt Ltd",
                "name": "SOC 2 Type II Security Compliance",
                "issuing_authority": "Deloitte Assurance",
                "certificate_number": "SOC2-2026-NEXUS",
                "issue_date": datetime(2025, 1, 15),
                "expiry_date": datetime(2026, 12, 15),
            }
        ]
        for ct in default_certs:
            if not db.query(Certification).filter(Certification.certificate_number == ct["certificate_number"]).first():
                db.add(Certification(**ct))
        db.commit()

        # 7. Seed Performance Records
        from app.models.performance import DeliveryRecord, QualityInspection, ServiceRating
        default_deliveries = [
            {
                "vendor_id": 1,
                "vendor_name": "Apex Industrial Supplies Ltd",
                "po_number": "PO-2026-0001",
                "expected_delivery_date": datetime(2026, 8, 15),
                "actual_delivery_date": datetime(2026, 8, 14),
                "is_on_time": True,
                "delay_days": 0,
                "items_count": 8,
                "delivered_items_count": 8,
                "status": "Delivered",
            }
        ]
        for d in default_deliveries:
            if not db.query(DeliveryRecord).filter(DeliveryRecord.po_number == d["po_number"]).first():
                db.add(DeliveryRecord(**d))

        default_inspections = [
            {
                "vendor_id": 1,
                "vendor_name": "Apex Industrial Supplies Ltd",
                "po_number": "PO-2026-0001",
                "inspector_id": "EMP-PROC-02",
                "inspector_name": "Rohan Verma",
                "total_inspected": 8,
                "rejected_items": 0,
                "defect_rate": 0.0,
                "quality_score": 98.5,
                "status": "Passed",
                "notes": "All hardware passed thermal and benchmark stress tests.",
            }
        ]
        for ins in default_inspections:
            if not db.query(QualityInspection).filter(QualityInspection.po_number == ins["po_number"]).first():
                db.add(QualityInspection(**ins))

        default_ratings = [
            {
                "vendor_id": 1,
                "vendor_name": "Apex Industrial Supplies Ltd",
                "rating_user_id": "EMP-PROC-02",
                "rating_user_name": "Rohan Verma",
                "rating_role": "Procurement Manager",
                "category": "Raw Materials",
                "overall_rating": 4.9,
                "delivery_rating": 5.0,
                "quality_rating": 4.9,
                "communication_rating": 4.8,
                "pricing_rating": 4.8,
                "review": "Exceptional supplier consistency and prompt dispatch.",
            }
        ]
        for r in default_ratings:
            if not db.query(ServiceRating).filter(ServiceRating.vendor_id == r["vendor_id"]).first():
                db.add(ServiceRating(**r))
        db.commit()
        print("Performance records seeded.")

        # 8. Seed Communications & Discussions
        from app.models.communication import Discussion, DiscussionParticipant, DiscussionReply, Message
        if not db.query(Discussion).filter(Discussion.discussion_id == "DISC-2026-001").first():
            disc = Discussion(
                discussion_id="DISC-2026-001",
                title="Q3 Hardware Upgrades Delivery Schedule Review",
                created_by_id="EMP-PROC-02",
                created_by_name="Rohan Verma",
                created_by_role="Procurement Manager",
                related_entity_type="Purchase Order",
                related_entity_number="PO-2026-0001",
                status="Open",
            )
            db.add(disc)
            db.add(DiscussionParticipant(
                discussion_id="DISC-2026-001",
                user_id="EMP-PROC-02",
                name="Rohan Verma",
                role="Procurement Manager",
            ))
            db.add(DiscussionParticipant(
                discussion_id="DISC-2026-001",
                user_id="EMP-SCM-03",
                name="Priya Nair",
                role="Supply Chain Manager",
            ))
            db.add(DiscussionReply(
                discussion_id="DISC-2026-001",
                sender_id="EMP-PROC-02",
                sender_name="Rohan Verma",
                sender_role="Procurement Manager",
                content="Please confirm if customs clearance has completed for shipment.",
            ))
            db.commit()
            print("Discussions seeded.")

        # 9. Seed Notifications
        from app.models.notification import Notification
        default_notifs = [
            {
                "role": "Procurement Manager",
                "title": "Purchase Order PO-2026-0001 Approved",
                "message": "Purchase order for Intel Workstations has been approved and dispatched to Apex Industrial.",
                "category": "Procurement",
                "priority": "Medium",
                "related_module": "Procurement",
                "entity_id": "PO-2026-0001",
            },
            {
                "role": "All",
                "title": "Quarterly Reliability Recalculation Complete",
                "message": "Vendor reliability index updated across all registered suppliers.",
                "category": "Reliability",
                "priority": "Low",
                "related_module": "Reliability",
            }
        ]
        for n in default_notifs:
            if not db.query(Notification).filter(Notification.title == n["title"]).first():
                db.add(Notification(**n))
        db.commit()
        print("Notifications seeded.")

    except Exception as e:
        print(f"Error during seeding: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed()
