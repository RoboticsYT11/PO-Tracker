# 🚀 Purchase Order Tracking System - Complete Setup Guide

## 📋 Prerequisites

Before running the project, ensure you have the following installed:

### Required Software
- **Python 3.8+** (Download from [python.org](https://python.org))
- **Node.js 16+** (Download from [nodejs.org](https://nodejs.org))
- **Git** (Download from [git-scm.com](https://git-scm.com))

### Optional (for Docker setup)
- **Docker** (Download from [docker.com](https://docker.com))
- **Docker Compose** (Usually included with Docker Desktop)

## 🎯 Quick Start Options

### Option 1: Docker Setup (Easiest - Recommended)

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd po-tracking-system
   ```

2. **Start with Docker Compose**
   ```bash
   docker-compose up --build
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Option 2: Automated Scripts

#### Windows Users:
```cmd
# Double-click start.bat or run in command prompt
start.bat
```

#### Linux/Mac Users:
```bash
chmod +x start.sh
./start.sh
```

### Option 3: Manual Setup (Step by Step)

#### Step 1: Setup Backend
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start backend server
python -m uvicorn main:app --reload --port 8000
```

#### Step 2: Setup Frontend (New Terminal)
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 🗄️ Database Configuration

### Default Setup (SQLite)
The project comes pre-configured with SQLite for easy setup:
- **Database file**: `backend/po_tracking.db` (auto-created)
- **No additional setup required**
- **Perfect for development and testing**

### PostgreSQL Setup (Production Recommended)

#### Step 1: Install PostgreSQL
- **Windows**: Download from [postgresql.org](https://postgresql.org)
- **Mac**: `brew install postgresql`
- **Linux**: `sudo apt-get install postgresql postgresql-contrib`

#### Step 2: Create Database
```sql
-- Connect to PostgreSQL as superuser
psql -U postgres

-- Create database
CREATE DATABASE po_tracking;

-- Create user (optional)
CREATE USER po_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE po_tracking TO po_user;
```

#### Step 3: Update Environment Variables
Edit `backend/.env` file:
```env
DATABASE_URL=postgresql://po_user:your_password@localhost:5432/po_tracking
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
UPLOAD_DIR=uploads
MAX_FILE_SIZE=10485760
```

### Docker PostgreSQL Setup
If using Docker Compose, PostgreSQL is automatically configured:
```yaml
# Already included in docker-compose.yml
postgres:
  image: postgres:15
  environment:
    POSTGRES_DB: po_tracking
    POSTGRES_USER: postgres
    POSTGRES_PASSWORD: postgres
```

## 🔧 Database Management

### Automatic Table Creation
The application automatically creates all required tables on first startup:
- `users` - User accounts and authentication
- `purchase_orders` - PO master records
- `po_items` - Individual line items
- `po_receipts` - Receipt history
- `uploaded_files` - File metadata
- `audit_logs` - System audit trail

### Default Admin User
On first startup, the system creates a default admin user:
- **Username**: `admin`
- **Password**: `admin123`
- **Email**: `admin@company.com`
- **Role**: `IT_ADMIN` (full access)

### Database Reset (if needed)
```bash
# For SQLite (delete the database file)
rm backend/po_tracking.db

# For PostgreSQL (drop and recreate)
psql -U postgres -c "DROP DATABASE IF EXISTS po_tracking;"
psql -U postgres -c "CREATE DATABASE po_tracking;"

# Restart the backend - tables will be recreated automatically
```

## 🧪 Testing Your Setup

### 1. Verify Installation
```bash
python test_setup.py
```
This checks:
- Python version compatibility
- Node.js and npm installation
- Required files presence
- Dependencies validation

### 2. Test API Functionality
```bash
# Make sure backend is running first
python test_api.py
```
This tests:
- API connectivity
- Authentication system
- Database operations
- PO creation and management

## 🌐 Accessing the Application

### Frontend (Main Application)
- **URL**: http://localhost:3000
- **Login**: admin / admin123
- **Features**: Full web interface for all user roles

### Backend API
- **URL**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs (Interactive API docs)
- **Health Check**: http://localhost:8000/api/auth/me

## 👥 User Roles and Access

### 1. PO Generator (`PO_GENERATOR`)
- Upload PO documents (PDF, DOC, Images)
- Create purchase orders
- Auto-extract data from uploaded files
- Manage PO items and details

### 2. Factory Entry (`FACTORY_ENTRY`)
- Search POs by number
- Record material receipts
- Update received quantities
- Track partial deliveries

### 3. Accounts Admin (`ACCOUNTS_ADMIN`)
- View all purchase orders
- Generate reports and analytics
- Download original documents
- Monitor PO status and history

### 4. IT Admin (`IT_ADMIN`)
- Full system access
- User management (create/edit/delete users)
- System settings and configuration
- Audit log monitoring

## 🔒 Security Configuration

### Environment Variables (Production)
Update `backend/.env` for production:
```env
# Database
DATABASE_URL=postgresql://user:password@host:port/database

# Security
SECRET_KEY=generate-a-very-long-random-secret-key-here
ALGORITHM=HS256

# Token Expiration
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# File Upload
UPLOAD_DIR=uploads
MAX_FILE_SIZE=10485760  # 10MB
```

### Generate Secure Secret Key
```python
import secrets
print(secrets.token_urlsafe(32))
```

## 🐛 Troubleshooting

### Common Issues and Solutions

#### 1. Port Already in Use
```bash
# Kill processes on ports 3000 and 8000
# Windows:
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -ti:3000 | xargs kill -9
lsof -ti:8000 | xargs kill -9
```

#### 2. Database Connection Error
- Check if PostgreSQL is running: `pg_isready`
- Verify DATABASE_URL in .env file
- Ensure database exists and user has permissions

#### 3. Module Not Found Errors
```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

#### 4. File Upload Issues
```bash
# Create uploads directory
mkdir backend/uploads

# Check permissions (Linux/Mac)
chmod 755 backend/uploads
```

#### 5. OCR Not Working
```bash
# Install Tesseract OCR
# Windows: Download from GitHub releases
# Mac: brew install tesseract
# Linux: sudo apt-get install tesseract-ocr
```

## 📊 Database Schema Overview

```sql
-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    username VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR NOT NULL,
    role VARCHAR NOT NULL,  -- PO_GENERATOR, FACTORY_ENTRY, ACCOUNTS_ADMIN, IT_ADMIN
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

-- Purchase Orders table
CREATE TABLE purchase_orders (
    id SERIAL PRIMARY KEY,
    po_number VARCHAR UNIQUE NOT NULL,
    vendor_name VARCHAR NOT NULL,
    po_date TIMESTAMP NOT NULL,
    status VARCHAR DEFAULT 'Pending',  -- Pending, Remaining, Completed
    total_amount DECIMAL DEFAULT 0.0,
    created_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

-- PO Items table
CREATE TABLE po_items (
    id SERIAL PRIMARY KEY,
    po_id INTEGER REFERENCES purchase_orders(id),
    item_name VARCHAR NOT NULL,
    item_code VARCHAR,
    quantity_ordered DECIMAL NOT NULL,
    quantity_received DECIMAL DEFAULT 0.0,
    unit VARCHAR NOT NULL,
    unit_price DECIMAL DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

-- And more tables for receipts, files, and audit logs...
```

## 🚀 Production Deployment

### Environment Setup
1. Use PostgreSQL instead of SQLite
2. Set strong SECRET_KEY
3. Configure proper CORS origins
4. Use HTTPS in production
5. Set up proper logging
6. Configure file storage (AWS S3, etc.)

### Docker Production
```bash
# Build for production
docker-compose -f docker-compose.prod.yml up --build

# Or use environment-specific configs
export NODE_ENV=production
docker-compose up --build
```

## 📞 Support

If you encounter issues:
1. Run `python test_setup.py` to verify installation
2. Check the troubleshooting section above
3. Review logs in terminal/console
4. Ensure all prerequisites are installed
5. Verify database connectivity

## 🎉 Success Indicators

You'll know everything is working when:
- ✅ Backend starts without errors on port 8000
- ✅ Frontend loads successfully on port 3000
- ✅ You can login with admin/admin123
- ✅ Dashboard shows without errors
- ✅ All navigation links work
- ✅ Test scripts pass successfully

**Happy coding! 🚀**