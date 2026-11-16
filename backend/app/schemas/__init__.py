from app.schemas.user import (
    User, UserCreate, UserUpdate,
    ForgotPasswordRequest, ResetPasswordRequest, ChangePasswordRequest,
    LoginJSONRequest, GoogleLoginRequest
)
from app.schemas.vendor import (
    VendorOut as Vendor,
    VendorCreate, VendorUpdate, VendorListItem,
    VendorApprovalAction, VendorDocumentOut
)
from app.schemas.procurement import (
    ProcurementRequestCreate, ProcurementRequestUpdate, ProcurementRequestResponse,
    ProcurementApprovalCreate, ProcurementApprovalUpdate, ProcurementApprovalResponse,
    PurchaseOrderCreate, PurchaseOrderUpdate, PurchaseOrderResponse
)
from app.schemas.token import Token, TokenPayload
from app.schemas.contract import (
    ContractCreate, ContractUpdate, ContractOut,
    ContractRenewalCreate, ContractRenewalOut,
    CertificationCreate, CertificationOut,
    ComplianceRecordCreate, ComplianceRecordOut
)
from app.schemas.communication import (
    MessageCreate, MessageOut,
    DiscussionCreate, DiscussionOut, DiscussionReplyCreate, DiscussionReplyOut,
    SharedFileCreate, SharedFileOut,
    ActivityLogCreate, ActivityLogOut
)
from app.schemas.performance import (
    DeliveryRecordCreate, DeliveryRecordOut,
    QualityInspectionCreate, QualityInspectionOut,
    ServiceRatingCreate, ServiceRatingOut
)
from app.schemas.notification import (
    NotificationCreate, NotificationOut,
    NotificationSettingBase, NotificationSettingUpdate, NotificationSettingOut
)
