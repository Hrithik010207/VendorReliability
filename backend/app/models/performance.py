"""
Performance Models
Module 4: Delivery Records, Quality Inspections & Service Ratings
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class DeliveryRecord(Base):
    __tablename__ = "delivery_records"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    vendor_name = Column(String(128), nullable=False)
    po_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=True)
    po_number = Column(String(64), nullable=False)
    expected_delivery_date = Column(DateTime, nullable=False)
    actual_delivery_date = Column(DateTime, nullable=True)
    is_on_time = Column(Boolean, default=True)
    delay_days = Column(Integer, default=0)
    items_count = Column(Integer, default=1)
    delivered_items_count = Column(Integer, default=1)
    status = Column(String(32), default="Delivered") # 'Delivered', 'Delayed', 'In Transit', 'Pending'
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    vendor = relationship("Vendor", backref="deliveries")


class QualityInspection(Base):
    __tablename__ = "quality_inspections"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    vendor_name = Column(String(128), nullable=False)
    po_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=True)
    po_number = Column(String(64), nullable=False)
    inspection_date = Column(DateTime, default=datetime.utcnow)
    inspector_id = Column(String(64), nullable=False)
    inspector_name = Column(String(128), nullable=False)
    total_inspected = Column(Integer, default=100)
    rejected_items = Column(Integer, default=0)
    defect_rate = Column(Float, default=0.0) # Percentage e.g. 1.5%
    quality_score = Column(Float, default=95.0) # Score out of 100
    status = Column(String(32), default="Passed") # 'Passed', 'Failed', 'Conditional Pass'
    notes = Column(Text, nullable=True)

    vendor = relationship("Vendor", backref="inspections")


class ServiceRating(Base):
    __tablename__ = "service_ratings"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    vendor_name = Column(String(128), nullable=False)
    rating_user_id = Column(String(64), nullable=False)
    rating_user_name = Column(String(128), nullable=False)
    rating_role = Column(String(64), nullable=False)
    category = Column(String(64), default="General")
    overall_rating = Column(Float, default=5.0) # 1.0 to 5.0
    delivery_rating = Column(Float, default=5.0)
    quality_rating = Column(Float, default=5.0)
    communication_rating = Column(Float, default=5.0)
    pricing_rating = Column(Float, default=5.0)
    review = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    vendor = relationship("Vendor", backref="service_ratings")
