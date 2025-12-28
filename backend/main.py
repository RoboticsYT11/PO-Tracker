from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Request
from fastapi.security import HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List, Optional
import os

# Import modules
from database import SessionLocal, engine, get_db
import models
import schemas
import auth
import utils
from models import UserRole, POStatus

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Purchase Order Tracking System", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Initialize database with default admin user
def init_db():
    db = SessionLocal()
    try:
        # Check if admin user exists
        admin_user = db.query(models.User).filter(models.User.username == "admin").first()
        if not admin_user:
            admin_user = models.User(
                email="admin@company.com",
                username="admin",
                full_name="System Administrator",
                hashed_password=auth.get_password_hash("admin123"),
                role=UserRole.IT_ADMIN,
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            print("Default admin user created: admin / admin123")
    finally:
        db.close()

@app.on_event("startup")
async def startup_event():
    init_db()

# Authentication endpoints
@app.post("/api/auth/login", response_model=schemas.Token)
async def login(login_data: schemas.LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = auth.authenticate_user(db, login_data.username, login_data.password)
    if not user:
        utils.log_audit_action(db, None, "LOGIN_FAILED", details=f"Failed login attempt for {login_data.username}", ip_address=request.client.host)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    refresh_token = auth.create_refresh_token(data={"sub": user.username})
    
    utils.log_audit_action(db, user.id, "LOGIN_SUCCESS", ip_address=request.client.host)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@app.post("/api/auth/refresh", response_model=schemas.Token)
async def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    user = auth.verify_refresh_token(refresh_token, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    new_refresh_token = auth.create_refresh_token(data={"sub": user.username})
    
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }

@app.get("/api/auth/me", response_model=schemas.User)
async def read_users_me(current_user: models.User = Depends(auth.get_current_active_user)):
    return current_user

# User management endpoints (IT_ADMIN only)
@app.post("/api/users", response_model=schemas.User)
async def create_user(
    user: schemas.UserCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([UserRole.IT_ADMIN]))
):
    # Check if user already exists
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already taken")
    
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        hashed_password=hashed_password,
        role=user.role,
        is_active=user.is_active
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    utils.log_audit_action(db, current_user.id, "USER_CREATED", details=f"Created user {user.username}", ip_address=request.client.host)
    
    return db_user

@app.get("/api/users", response_model=List[schemas.User])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([UserRole.IT_ADMIN]))
):
    users = db.query(models.User).offset(skip).limit(limit).all()
    return users

@app.put("/api/users/{user_id}", response_model=schemas.User)
async def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([UserRole.IT_ADMIN]))
):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_update.dict(exclude_unset=True)
    if "password" in update_data:
        update_data["hashed_password"] = auth.get_password_hash(update_data.pop("password"))
    
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    
    utils.log_audit_action(db, current_user.id, "USER_UPDATED", details=f"Updated user {db_user.username}", ip_address=request.client.host)
    
    return db_user

# Purchase Order endpoints
@app.post("/api/pos/upload", response_model=dict)
async def upload_po_file(
    file: UploadFile = File(...),
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([UserRole.PO_GENERATOR, UserRole.IT_ADMIN]))
):
    # Save uploaded file
    file_info = await utils.save_uploaded_file(file)
    
    # Extract PO data from file
    po_data = utils.extract_po_from_file(file_info["file_path"], file_info["mime_type"])
    
    utils.log_audit_action(db, current_user.id, "FILE_UPLOADED", details=f"Uploaded file {file.filename}", ip_address=request.client.host if request else None)
    
    return {
        "file_info": file_info,
        "extracted_data": po_data
    }

@app.post("/api/pos", response_model=schemas.PurchaseOrder)
async def create_purchase_order(
    po: schemas.PurchaseOrderCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([UserRole.PO_GENERATOR, UserRole.IT_ADMIN]))
):
    # Check if PO number already exists
    existing_po = db.query(models.PurchaseOrder).filter(models.PurchaseOrder.po_number == po.po_number).first()
    if existing_po:
        raise HTTPException(status_code=400, detail="PO number already exists")
    
    # Create PO
    db_po = models.PurchaseOrder(
        po_number=po.po_number,
        vendor_name=po.vendor_name,
        po_date=po.po_date,
        total_amount=po.total_amount,
        created_by=current_user.id,
        status=POStatus.PENDING
    )
    db.add(db_po)
    db.commit()
    db.refresh(db_po)
    
    # Create PO items
    for item_data in po.items:
        db_item = models.POItem(
            po_id=db_po.id,
            item_name=item_data.item_name,
            item_code=item_data.item_code,
            quantity_ordered=item_data.quantity_ordered,
            unit=item_data.unit,
            unit_price=item_data.unit_price
        )
        db.add(db_item)
    
    db.commit()
    
    utils.log_audit_action(db, current_user.id, "PO_CREATED", po_id=db_po.id, details=f"Created PO {po.po_number}", ip_address=request.client.host)
    
    # Refresh to get items
    db.refresh(db_po)
    return db_po

@app.get("/api/pos", response_model=schemas.POListResponse)
async def list_purchase_orders(
    skip: int = 0,
    limit: int = 100,
    po_number: Optional[str] = None,
    vendor: Optional[str] = None,
    status: Optional[POStatus] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    query = db.query(models.PurchaseOrder)
    
    # Apply filters
    if po_number:
        query = query.filter(models.PurchaseOrder.po_number.contains(po_number))
    if vendor:
        query = query.filter(models.PurchaseOrder.vendor_name.contains(vendor))
    if status:
        query = query.filter(models.PurchaseOrder.status == status)
    
    total = query.count()
    pos = query.offset(skip).limit(limit).all()
    
    return {"total": total, "items": pos}

@app.get("/api/pos/{po_id}", response_model=schemas.PODetailResponse)
async def get_purchase_order(
    po_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    po = db.query(models.PurchaseOrder).filter(models.PurchaseOrder.id == po_id).first()
    if not po:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    
    # Get receipts history
    receipts = db.query(models.POReceipt).join(models.POItem).filter(models.POItem.po_id == po_id).all()
    
    # Get uploaded files
    files = db.query(models.UploadedFile).filter(models.UploadedFile.po_id == po_id).all()
    
    return {
        **po.__dict__,
        "receipts_history": receipts,
        "uploaded_files": files
    }

# Receiving endpoints
@app.post("/api/pos/{po_id}/receive")
async def receive_items(
    po_id: int,
    receiving_data: schemas.ReceivingUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([UserRole.FACTORY_ENTRY, UserRole.IT_ADMIN]))
):
    po = db.query(models.PurchaseOrder).filter(models.PurchaseOrder.id == po_id).first()
    if not po:
        raise HTTPException(status_code=404, detail="Purchase order not found")
    
    for item_update in receiving_data.items:
        item_id = item_update["item_id"]
        quantity_received = item_update["quantity_received"]
        
        # Get PO item
        po_item = db.query(models.POItem).filter(models.POItem.id == item_id).first()
        if not po_item or po_item.po_id != po_id:
            continue
        
        # Validate quantity
        if quantity_received <= 0:
            continue
        
        if po_item.quantity_received + quantity_received > po_item.quantity_ordered:
            raise HTTPException(
                status_code=400, 
                detail=f"Received quantity exceeds ordered quantity for item {po_item.item_name}"
            )
        
        # Create receipt record
        receipt = models.POReceipt(
            po_item_id=item_id,
            quantity_received=quantity_received,
            received_by=current_user.id,
            notes=receiving_data.notes
        )
        db.add(receipt)
        
        # Update item received quantity
        po_item.quantity_received += quantity_received
    
    # Update PO status
    all_items = db.query(models.POItem).filter(models.POItem.po_id == po_id).all()
    total_ordered = sum(item.quantity_ordered for item in all_items)
    total_received = sum(item.quantity_received for item in all_items)
    
    if total_received == 0:
        po.status = POStatus.PENDING
    elif total_received < total_ordered:
        po.status = POStatus.REMAINING
    else:
        po.status = POStatus.COMPLETED
    
    db.commit()
    
    utils.log_audit_action(db, current_user.id, "ITEMS_RECEIVED", po_id=po_id, details=f"Received items for PO {po.po_number}", ip_address=request.client.host)
    
    return {"message": "Items received successfully", "status": po.status}

# File download endpoint
@app.get("/api/files/{file_id}")
async def download_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    file_record = db.query(models.UploadedFile).filter(models.UploadedFile.id == file_id).first()
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Check if file exists
    if not os.path.exists(file_record.file_path):
        raise HTTPException(status_code=404, detail="File not found on disk")
    
    return FileResponse(
        path=file_record.file_path,
        filename=file_record.original_filename,
        media_type=file_record.mime_type
    )

# Audit logs endpoint (IT_ADMIN only)
@app.get("/api/audit-logs", response_model=List[schemas.AuditLog])
async def get_audit_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role([UserRole.IT_ADMIN]))
):
    logs = db.query(models.AuditLog).order_by(models.AuditLog.created_at.desc()).offset(skip).limit(limit).all()
    return logs

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)