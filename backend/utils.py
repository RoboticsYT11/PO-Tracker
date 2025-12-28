import os
import uuid
import magic
from typing import Optional
from fastapi import UploadFile, HTTPException
from decouple import config
import PyPDF2
import io
from PIL import Image
import pytesseract
import re
from datetime import datetime

# Configuration
UPLOAD_DIR = config("UPLOAD_DIR", default="uploads")
MAX_FILE_SIZE = config("MAX_FILE_SIZE", default=10485760, cast=int)  # 10MB

# Allowed file types
ALLOWED_MIME_TYPES = [
    "application/pdf",
    "image/jpeg",
    "image/png",
    "image/tiff",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
]

def ensure_upload_dir():
    """Ensure upload directory exists"""
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

def validate_file(file: UploadFile) -> bool:
    """Validate uploaded file"""
    # Check file size
    if file.size > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large")
    
    # Check MIME type
    file_content = file.file.read()
    file.file.seek(0)  # Reset file pointer
    
    mime_type = magic.from_buffer(file_content, mime=True)
    if mime_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=400, detail="File type not allowed")
    
    return True

def generate_secure_filename(original_filename: str) -> str:
    """Generate secure filename with UUID"""
    file_extension = os.path.splitext(original_filename)[1]
    secure_name = str(uuid.uuid4()) + file_extension
    return secure_name

async def save_uploaded_file(file: UploadFile) -> tuple:
    """Save uploaded file and return file info"""
    ensure_upload_dir()
    validate_file(file)
    
    secure_filename = generate_secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_DIR, secure_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Get MIME type
    mime_type = magic.from_file(file_path, mime=True)
    
    return {
        "original_filename": file.filename,
        "stored_filename": secure_filename,
        "file_path": file_path,
        "file_size": len(content),
        "mime_type": mime_type
    }

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
        return ""

def extract_text_from_image(file_path: str) -> str:
    """Extract text from image using OCR"""
    try:
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        print(f"Error extracting image text: {e}")
        return ""

def parse_po_data(text: str) -> dict:
    """Parse PO data from extracted text"""
    po_data = {
        "po_number": "",
        "vendor_name": "",
        "po_date": None,
        "items": []
    }
    
    # Extract PO Number
    po_patterns = [
        r"PO\s*#?\s*:?\s*([A-Z0-9\-]+)",
        r"Purchase\s*Order\s*#?\s*:?\s*([A-Z0-9\-]+)",
        r"P\.O\.\s*#?\s*:?\s*([A-Z0-9\-]+)"
    ]
    
    for pattern in po_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            po_data["po_number"] = match.group(1).strip()
            break
    
    # Extract Vendor Name
    vendor_patterns = [
        r"Vendor\s*:?\s*([^\n\r]+)",
        r"Supplier\s*:?\s*([^\n\r]+)",
        r"Company\s*:?\s*([^\n\r]+)"
    ]
    
    for pattern in vendor_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            po_data["vendor_name"] = match.group(1).strip()
            break
    
    # Extract Date
    date_patterns = [
        r"Date\s*:?\s*(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})",
        r"(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})"
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                date_str = match.group(1)
                # Try different date formats
                for fmt in ["%m/%d/%Y", "%d/%m/%Y", "%m-%d-%Y", "%d-%m-%Y"]:
                    try:
                        po_data["po_date"] = datetime.strptime(date_str, fmt)
                        break
                    except ValueError:
                        continue
            except:
                pass
            break
    
    # Extract Items (basic pattern)
    lines = text.split('\n')
    for line in lines:
        # Look for lines that might contain item information
        if re.search(r'\d+\s+[A-Za-z]', line):
            parts = line.split()
            if len(parts) >= 3:
                try:
                    qty = float(parts[0])
                    item_name = ' '.join(parts[1:-1]) if len(parts) > 3 else parts[1]
                    unit = parts[-1] if parts[-1].isalpha() else "PCS"
                    
                    po_data["items"].append({
                        "item_name": item_name,
                        "quantity_ordered": qty,
                        "unit": unit,
                        "item_code": "",
                        "unit_price": 0.0
                    })
                except ValueError:
                    continue
    
    return po_data

def extract_po_from_file(file_path: str, mime_type: str) -> dict:
    """Extract PO data from uploaded file"""
    text = ""
    
    if mime_type == "application/pdf":
        text = extract_text_from_pdf(file_path)
    elif mime_type.startswith("image/"):
        text = extract_text_from_image(file_path)
    
    if text:
        return parse_po_data(text)
    
    return {
        "po_number": "",
        "vendor_name": "",
        "po_date": None,
        "items": []
    }

def log_audit_action(db, user_id: int, action: str, po_id: Optional[int] = None, details: Optional[str] = None, ip_address: Optional[str] = None, user_agent: Optional[str] = None):
    """Log audit action"""
    from models import AuditLog
    
    audit_log = AuditLog(
        user_id=user_id,
        po_id=po_id,
        action=action,
        details=details,
        ip_address=ip_address,
        user_agent=user_agent
    )
    db.add(audit_log)
    db.commit()