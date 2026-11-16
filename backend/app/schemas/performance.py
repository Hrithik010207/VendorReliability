from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class DeliveryRecordBase(BaseModel):
    vendor_id: int
    vendor_name: str
    po_id: Optional[int] = None
    po_number: str
    expected_delivery_date: datetime
    actual_delivery_date: Optional[datetime] = None
    is_on_time: Optional[bool] = True
    delay_days: Optional[int] = 0
    items_count: Optional[int] = 1
    delivered_items_count: Optional[int] = 1
    status: Optional[str] = "Delivered"
    notes: Optional[str] = None


class DeliveryRecordCreate(DeliveryRecordBase):
    pass


class DeliveryRecordOut(DeliveryRecordBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class QualityInspectionBase(BaseModel):
    vendor_id: int
    vendor_name: str
    po_id: Optional[int] = None
    po_number: str
    inspector_id: str
    inspector_name: str
    total_inspected: Optional[int] = 100
    rejected_items: Optional[int] = 0
    defect_rate: Optional[float] = 0.0
    quality_score: Optional[float] = 95.0
    status: Optional[str] = "Passed"
    notes: Optional[str] = None


class QualityInspectionCreate(QualityInspectionBase):
    inspection_date: Optional[datetime] = None


class QualityInspectionOut(QualityInspectionBase):
    id: int
    inspection_date: datetime
    model_config = ConfigDict(from_attributes=True)


class ServiceRatingBase(BaseModel):
    vendor_id: int
    vendor_name: str
    rating_user_id: str
    rating_user_name: str
    rating_role: str
    category: Optional[str] = "General"
    overall_rating: float
    delivery_rating: Optional[float] = 5.0
    quality_rating: Optional[float] = 5.0
    communication_rating: Optional[float] = 5.0
    pricing_rating: Optional[float] = 5.0
    review: Optional[str] = None


class ServiceRatingCreate(ServiceRatingBase):
    pass


class ServiceRatingOut(ServiceRatingBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
