# 🚀 PO Tracker - Deployment Guide

## Repository Information
- **GitHub Repository**: https://github.com/RoboticsYT11/PO-Tracker.git
- **Project**: Complete Purchase Order Tracking System
- **Tech Stack**: FastAPI (Python) + React + PostgreSQL/SQLite

## Quick Deployment Options

### 1. Clone and Run Locally

```bash
# Clone the repository
git clone https://github.com/RoboticsYT11/PO-Tracker.git
cd PO-Tracker

# Option A: One-command start (Recommended)
python run.py

# Option B: Docker deployment
docker-compose up --build

# Option C: Manual setup
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

### 2. Replit Deployment

1. **Import to Replit**:
   - Go to [Replit](https://replit.com)
   - Click "Create Repl" → "Import from GitHub"
   - Enter: `https://github.com/RoboticsYT11/PO-Tracker.git`

2. **Setup in Replit**:
   ```bash
   # Install backend dependencies
   cd backend
   pip install -r requirements.txt
   
   # Start backend
   python main.py
   ```

3. **Frontend Setup** (new tab):
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

### 3. Heroku Deployment

1. **Prepare for Heroku**:
   ```bash
   # Create Procfile for backend
   echo "web: cd backend && uvicorn main:app --host 0.0.0.0 --port \$PORT" > Procfile
   
   # Create runtime.txt
   echo "python-3.11.0" > runtime.txt
   ```

2. **Deploy**:
   ```bash
   heroku create your-po-tracker-app
   heroku addons:create heroku-postgresql:hobby-dev
   git push heroku main
   ```

### 4. Vercel/Netlify (Frontend Only)

For frontend deployment:
```bash
cd frontend
npm run build
# Deploy the dist/ folder to Vercel or Netlify
```

## Environment Configuration

### Production Environment Variables
Create `.env` file in backend directory:

```env
# Database (Use PostgreSQL for production)
DATABASE_URL=postgresql://user:password@host:port/database

# Security (Generate strong keys)
SECRET_KEY=your-super-long-random-secret-key-here
ALGORITHM=HS256

# Token Settings
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# File Upload
UPLOAD_DIR=uploads
MAX_FILE_SIZE=10485760

# CORS (Add your domain)
CORS_ORIGINS=["http://localhost:3000", "https://yourdomain.com"]
```

### Generate Secure Secret Key
```python
import secrets
print(secrets.token_urlsafe(32))
```

## Database Setup

### SQLite (Development)
- Automatically created on first run
- No additional setup required
- File: `backend/po_tracking.db`

### PostgreSQL (Production)
```sql
-- Create database
CREATE DATABASE po_tracking;
CREATE USER po_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE po_tracking TO po_user;
```

## Default Login Credentials

After deployment, use these credentials to access the system:
- **Username**: `admin`
- **Password**: `admin123`
- **Role**: IT Admin (full access)

⚠️ **Important**: Change the default password immediately after first login!

## Testing Your Deployment

### 1. Verify Setup
```bash
python test_setup.py
```

### 2. Test API
```bash
python test_api.py
```

### 3. Manual Testing
- Frontend: `http://your-domain:3000`
- Backend API: `http://your-domain:8000`
- API Docs: `http://your-domain:8000/docs`

## Features Available

### ✅ Complete System Features
- **4 User Roles**: PO Generator, Factory Entry, Accounts Admin, IT Admin
- **File Upload**: PDF/DOC/Image with OCR extraction
- **PO Management**: Create, track, and manage purchase orders
- **Receipt Tracking**: Record material receipts and update status
- **Reporting**: Comprehensive PO reports and analytics
- **User Management**: Full user administration
- **Audit Logging**: Complete system audit trail
- **Security**: JWT auth, role-based access, input validation

### 🎯 User Workflows
1. **PO Generator**: Upload → Extract → Create PO
2. **Factory Entry**: Search PO → Record Receipts → Update Status
3. **Accounts Admin**: View Reports → Download Files → Monitor Status
4. **IT Admin**: Manage Users → System Settings → Audit Logs

## Troubleshooting

### Common Issues
1. **Port conflicts**: Change ports in configuration
2. **Database errors**: Check DATABASE_URL and permissions
3. **File upload issues**: Verify upload directory permissions
4. **CORS errors**: Update CORS_ORIGINS in backend

### Support
- Check `SETUP_GUIDE.md` for detailed setup instructions
- Run test scripts to verify functionality
- Review logs for error details

## Security Checklist for Production

- [ ] Change default admin password
- [ ] Use PostgreSQL instead of SQLite
- [ ] Set strong SECRET_KEY
- [ ] Configure proper CORS origins
- [ ] Enable HTTPS
- [ ] Set up proper logging
- [ ] Configure file storage limits
- [ ] Regular database backups
- [ ] Monitor audit logs

## Repository Structure

```
PO-Tracker/
├── backend/           # FastAPI backend
├── frontend/          # React frontend
├── SETUP_GUIDE.md     # Detailed setup instructions
├── DEPLOYMENT.md      # This file
├── run.py            # One-command startup
├── manage_db.py      # Database management
├── test_*.py         # Testing scripts
└── docker-compose.yml # Docker configuration
```

## Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m "Add feature"`
4. Push to branch: `git push origin feature-name`
5. Submit pull request

---

**🎉 Your PO Tracker is now deployed and ready to use!**

For support or questions, check the documentation or create an issue on GitHub.