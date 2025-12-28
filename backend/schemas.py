from pydantic import BaseModel, EmailStr, validator
from typing import List, Optional
from datetime import datetime
from models import UserRole, POStatus

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    role: UserRole
    is_active: bool = True

class UserCreate(UserBase):
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters long')
        return v

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None

class User(UserBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

# Auth Schemas
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class LoginRequest(BaseModel):
    username: str
    password: str

# PO Item Schemas
class POItemBase(BaseModel):
    item_name: str
    item_code: Optional[str] = None
    quantity_ordered: float
    unit: str
    unit_price: float = 0.0

class POItemCreate(POItemBase):
    pass

class POItemUpdate(BaseModel):
    item_name: Optional[str] = None
    item_code: Optional[str] = None
    quantity_ordered: Optional[float] = None
    unit: Optional[str] = None
    unit_price: Optional[float] = None

class POItem(POItemBase):
    id: int
    po_id: int
    quantity_received: float
    quantity_remaining: float
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

# PO Receipt Schemas
class POReceiptBase(BaseModel):
    quantity_received: float
    notes: Optional[str] = None

class POReceiptCreate(POReceiptBase):
    po_item_id: int

class POReceipt(POReceiptBase):
    id: int
    po_item_id: int
    received_by: int
    received_at: datetime
    
    class Config:
        from_attributes = True

# Purchase Order Schemas
class PurchaseOrderBase(BaseModel):
    po_number: str
    vendor_name: str
    po_date: datetime
    total_amount: float = 0.0

class PurchaseOrderCreate(PurchaseOrderBase):
    items: List[POItemCreate]

class PurchaseOrderUpdate(BaseModel):
    vendor_name: Optional[str] = None
    po_date: Optional[datetime] = None
    status: Optional[POStatus] = None
    total_amount: Optional[float] = None

class PurchaseOrder(PurchaseOrderBase):
    id: int
    status: POStatus
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime]
    items: List[POItem] = []
    
    class Config:
        from_attributes = True

# File Upload Schemas
class UploadedFileBase(BaseModel):
    original_filename: str
    file_size: int
    mime_type: str

class UploadedFile(UploadedFileBase):
    id: int
    po_id: int
    stored_filename: str
    uploaded_by: int
    uploaded_at: datetime
    
    class Config:
        from_attributes = True

# Audit Log Schemas
class AuditLogBase(BaseModel):
    action: str
    details: Optional[str] = None

class AuditLog(AuditLogBase):
    id: int
    user_id: int
    po_id: Optional[int]
    ip_address: Optional[str]
    user_agent: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Response Schemas
class POListResponse(BaseModel):
    total: int
    items: List[PurchaseOrder]

class PODetailResponse(PurchaseOrder):
    receipts_history: List[POReceipt] = []
    uploaded_files: List[UploadedFile] = []

# Receiving Update Schema
class ReceivingUpdate(BaseModel):
    items: List[dict]  # [{"item_id": int, "quantity_received": float}]
    notes: Optional[str] = None