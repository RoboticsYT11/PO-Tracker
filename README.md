# Purchase Order Tracking System

A complete, production-ready web application for tracking purchase orders with role-based access control.

## Tech Stack

**Backend:**
- Python FastAPI
- PostgreSQL with SQLAlchemy ORM
- JWT Authentication
- Pydantic validation
- File upload handling

**Frontend:**
- React with Vite
- Tailwind CSS
- Axios for API calls
- React Router for routing

## User Roles

1. **PO_GENERATOR** - Upload and create purchase orders
2. **FACTORY_ENTRY** - Record material receipts
3. **ACCOUNTS_ADMIN** - View PO reports and details
4. **IT_ADMIN** - Full system administration

## Quick Start

### Option 1: Using Docker (Recommended)
```bash
# Clone the repository
git clone <repository-url>
cd po-tracking-system

# Start with Docker Compose
docker-compose up --build

# Or use the startup script
chmod +x start.sh
./start.sh
```

### Option 2: Manual Setup

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start backend server
python -m uvicorn main:app --reload --port 8000
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start frontend server
npm run dev
```

### Default Admin Login
- Username: admin
- Password: admin123
- Email: admin@company.com

## Environment Variables

The backend includes a default `.env` file. For production, update:
```
DATABASE_URL=postgresql://user:password@localhost/po_tracking
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
UPLOAD_DIR=uploads
MAX_FILE_SIZE=10485760
```

## Database Setup

The application uses SQLite by default and will automatically create tables on first run.
For PostgreSQL, update the DATABASE_URL in the .env file.

## Features

- Secure JWT authentication with refresh tokens
- Role-based access control
- File upload with security validation
- OCR/PDF parsing for PO data extraction
- Real-time PO status tracking
- Comprehensive audit logging
- Responsive UI with Tailwind CSS

## Security Features

- Password hashing with bcrypt
- JWT token validation
- Input sanitization
- File upload security
- SQL injection prevention
- XSS protection
- Rate limiting
- Audit trails

## Testing

### Setup Verification
Run the setup verification script to check if all dependencies are installed:
```bash
python test_setup.py
```

### API Testing
After starting the backend server, test the API endpoints:
```bash
python test_api.py
```

## Project Structure

```
po-tracking-system/
├── backend/                 # FastAPI backend
│   ├── main.py             # Main application file
│   ├── models.py           # Database models
│   ├── schemas.py          # Pydantic schemas
│   ├── auth.py             # Authentication logic
│   ├── utils.py            # Utility functions
│   ├── database.py         # Database configuration
│   ├── requirements.txt    # Python dependencies
│   ├── .env               # Environment variables
│   └── Dockerfile         # Docker configuration
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── contexts/      # React contexts
│   │   ├── services/      # API services
│   │   └── App.jsx        # Main app component
│   ├── package.json       # Node.js dependencies
│   └── Dockerfile         # Docker configuration
├── docker-compose.yml      # Docker Compose configuration
├── start.sh               # Linux/Mac startup script
├── start.bat              # Windows startup script
├── test_setup.py          # Setup verification script
├── test_api.py            # API testing script
└── README.md              # This file
```

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh access token
- `GET /api/auth/me` - Get current user info

### Purchase Orders
- `GET /api/pos` - List purchase orders (with filters)
- `POST /api/pos` - Create new purchase order
- `GET /api/pos/{id}` - Get purchase order details
- `POST /api/pos/upload` - Upload and extract PO from file
- `POST /api/pos/{id}/receive` - Record item receipts

### User Management (IT_ADMIN only)
- `GET /api/users` - List users
- `POST /api/users` - Create user
- `PUT /api/users/{id}` - Update user

### Files & Audit
- `GET /api/files/{id}` - Download uploaded file
- `GET /api/audit-logs` - View audit logs (IT_ADMIN only)

## Role-Based Access Control

| Feature | PO_GENERATOR | FACTORY_ENTRY | ACCOUNTS_ADMIN | IT_ADMIN |
|---------|--------------|---------------|----------------|----------|
| Upload PO Files | ✅ | ❌ | ❌ | ✅ |
| Create POs | ✅ | ❌ | ❌ | ✅ |
| Record Receipts | ❌ | ✅ | ❌ | ✅ |
| View PO Reports | ❌ | ❌ | ✅ | ✅ |
| Download Files | ❌ | ❌ | ✅ | ✅ |
| User Management | ❌ | ❌ | ❌ | ✅ |
| Audit Logs | ❌ | ❌ | ❌ | ✅ |

## Deployment

### Production Deployment
1. Update environment variables in `.env`
2. Use PostgreSQL instead of SQLite
3. Set strong SECRET_KEY
4. Configure proper CORS origins
5. Use reverse proxy (nginx) for production
6. Enable HTTPS
7. Set up proper logging and monitoring

### Replit Deployment
The application is designed to work on Replit:
1. Import the repository to Replit
2. The system will auto-detect the configuration
3. Run `python backend/main.py` to start the backend
4. In a new tab, run `cd frontend && npm run dev` for frontend
5. Access the application through Replit's web view

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check DATABASE_URL in .env file
   - Ensure PostgreSQL is running (if using PostgreSQL)
   - For SQLite, ensure write permissions in the directory

2. **File Upload Issues**
   - Check UPLOAD_DIR exists and has write permissions
   - Verify MAX_FILE_SIZE setting
   - Install tesseract-ocr for OCR functionality

3. **Authentication Issues**
   - Verify SECRET_KEY is set
   - Check token expiration settings
   - Clear browser localStorage if needed

4. **Frontend Connection Issues**
   - Ensure backend is running on port 8000
   - Check CORS settings in main.py
   - Verify API proxy configuration in vite.config.js

### Performance Optimization

1. **Database**
   - Add indexes for frequently queried fields
   - Use connection pooling for high traffic
   - Consider read replicas for reporting

2. **File Storage**
   - Use cloud storage (AWS S3, etc.) for production
   - Implement file compression
   - Add CDN for file delivery

3. **Caching**
   - Implement Redis for session storage
   - Cache frequently accessed data
   - Use browser caching for static assets

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Check the troubleshooting section above
- Review the API documentation
- Test with the provided test scripts
- Ensure all dependencies are properly installed