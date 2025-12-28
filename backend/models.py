from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Text, ForeignKey, Enum
from sqlalchemy.relationship import relationship
from sqlalchemy.sql import func
from database import Base
import enum

class UserRole(str, enum.Enum):
    PO_GENERATOR = "PO_GENERATOR"
    FACTORY_ENTRY = "FACTORY_ENTRY"
    ACCOUNTS_ADMIN = "ACCOUNTS_ADMIN"
    IT_ADMIN = "IT_ADMIN"

class POStatus(str, enum.Enum):
    PENDING = "Pending"
    REMAINING = "Remaining"
    COMPLETED = "Completed"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    purchase_orders = relationship("PurchaseOrder", back_populates="created_by_user")
    audit_logs = relationship("AuditLog", back_populates="user")

class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"
    
    id = Column(Integer, primary_key=True, index=True)
    po_number = Column(String, unique=True, index=True, nullable=False)
    vendor_name = Column(String, nullable=False)
    po_date = Column(DateTime, nullable=False)
    status = Column(Enum(POStatus), default=POStatus.PENDING)
    total_amount = Column(Float, default=0.0)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    created_by_user = relationship("User", back_populates="purchase_orders")
    items = relationship("POItem", back_populates="purchase_order", cascade="all, delete-orphan")
    uploaded_files = relationship("UploadedFile", back_populates="purchase_order")
    audit_logs = relationship("AuditLog", back_populates="purchase_order")

class POItem(Base):
    __tablename__ = "po_items"
    
    id = Column(Integer, primary_key=True, index=True)
    po_id = Column(Integer, ForeignKey("purchase_orders.id"))
    item_name = Column(String, nullable=False)
    item_code = Column(String, nullable=True)
    quantity_ordered = Column(Float, nullable=False)
    quantity_received = Column(Float, default=0.0)
    unit = Column(String, nullable=False)
    unit_price = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    purchase_order = relationship("PurchaseOrder", back_populates="items")
    receipts = relationship("POReceipt", back_populates="po_item", cascade="all, delete-orphan")
    
    @property
    def quantity_remaining(self):
        return self.quantity_ordered - self.quantity_received

class POReceipt(Base):
    __tablename__ = "po_receipts"
    
    id = Column(Integer, primary_key=True, index=True)
    po_item_id = Column(Integer, ForeignKey("po_items.id"))
    quantity_received = Column(Float, nullable=False)
    received_by = Column(Integer, ForeignKey("users.id"))
    received_at = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(Text, nullable=True)
    
    # Relationships
    po_item = relationship("POItem", back_populates="receipts")
    received_by_user = relationship("User")

class UploadedFile(Base):
    __tablename__ = "uploaded_files"
    
    id = Column(Integer, primary_key=True, index=True)
    po_id = Column(Integer, ForeignKey("purchase_orders.id"))
    original_filename = Column(String, nullable=False)
    stored_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String, nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    purchase_order = relationship("PurchaseOrder", back_populates="uploaded_files")
    uploaded_by_user = relationship("User")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    po_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=True)
    action = Column(String, nullable=False)
    details = Column(Text, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    purchase_order = relationship("PurchaseOrder", back_populates="audit_logs")