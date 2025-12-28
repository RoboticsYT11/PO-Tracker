#!/usr/bin/env python3
"""
API Test Script for Purchase Order Tracking System
Run this after starting the backend server to test basic functionality
"""

import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://localhost:8000/api"

def test_health():
    """Test if the API is running"""
    try:
        response = requests.get(f"{BASE_URL}/auth/me", timeout=5)
        # This should return 401 since we're not authenticated
        if response.status_code == 401:
            print("✅ API is running")
            return True
        else:
            print(f"❌ Unexpected response: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Is the backend server running?")
        return False
    except Exception as e:
        print(f"❌ Error testing API: {e}")
        return False

def test_login():
    """Test login with default admin credentials"""
    try:
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            if "access_token" in data and "refresh_token" in data:
                print("✅ Login successful")
                return data["access_token"]
            else:
                print("❌ Login response missing tokens")
                return None
        else:
            print(f"❌ Login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error testing login: {e}")
        return None

def test_authenticated_endpoint(token):
    """Test an authenticated endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/auth/me", headers=headers, timeout=5)
        
        if response.status_code == 200:
            user_data = response.json()
            print(f"✅ Authenticated request successful - User: {user_data.get('username')}")
            return True
        else:
            print(f"❌ Authenticated request failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing authenticated endpoint: {e}")
        return False

def test_po_list(token):
    """Test PO list endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/pos", headers=headers, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ PO list endpoint working - Found {data.get('total', 0)} POs")
            return True
        else:
            print(f"❌ PO list failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing PO list: {e}")
        return False

def test_create_sample_po(token):
    """Test creating a sample PO"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        sample_po = {
            "po_number": f"TEST-PO-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "vendor_name": "Test Vendor Inc.",
            "po_date": datetime.now().isoformat(),
            "total_amount": 1000.00,
            "items": [
                {
                    "item_name": "Test Item 1",
                    "item_code": "TEST001",
                    "quantity_ordered": 10.0,
                    "unit": "PCS",
                    "unit_price": 50.00
                },
                {
                    "item_name": "Test Item 2",
                    "item_code": "TEST002",
                    "quantity_ordered": 5.0,
                    "unit": "KG",
                    "unit_price": 100.00
                }
            ]
        }
        
        response = requests.post(f"{BASE_URL}/pos", json=sample_po, headers=headers, timeout=5)
        
        if response.status_code == 200:
            po_data = response.json()
            print(f"✅ Sample PO created successfully - ID: {po_data.get('id')}")
            return po_data.get('id')
        else:
            print(f"❌ PO creation failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error creating sample PO: {e}")
        return None

def main():
    """Run API tests"""
    print("🧪 Purchase Order Tracking System - API Tests\n")
    
    tests = [
        ("API Health Check", test_health, []),
        ("Admin Login", test_login, []),
    ]
    
    # Run initial tests
    token = None
    for name, test_func, args in tests:
        print(f"🔍 Testing {name}...")
        result = test_func(*args)
        if name == "Admin Login" and result:
            token = result
        elif name != "Admin Login" and not result:
            print(f"\n❌ {name} failed. Cannot continue with remaining tests.")
            return 1
    
    if not token:
        print("\n❌ Could not obtain authentication token. Cannot continue.")
        return 1
    
    # Run authenticated tests
    auth_tests = [
        ("Authenticated Endpoint", test_authenticated_endpoint, [token]),
        ("PO List Endpoint", test_po_list, [token]),
        ("Create Sample PO", test_create_sample_po, [token]),
    ]
    
    passed = 2  # Health check and login already passed
    total = len(tests) + len(auth_tests)
    
    for name, test_func, args in auth_tests:
        print(f"🔍 Testing {name}...")
        result = test_func(*args)
        if result:
            passed += 1
    
    print("\n" + "="*50)
    print("📊 API TEST SUMMARY")
    print("="*50)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All API tests passed! The system is working correctly.")
        print("\n🌐 You can now access the frontend at: http://localhost:3000")
        print("👤 Login with: admin / admin123")
    else:
        print(f"\n⚠️  {total - passed} tests failed. Check the backend server and database.")
        return 1
    
    return 0

if __name__ == "__main__":
    print("Make sure the backend server is running on http://localhost:8000")
    print("Press Enter to continue or Ctrl+C to cancel...")
    try:
        input()
    except KeyboardInterrupt:
        print("\nTest cancelled.")
        sys.exit(0)
    
    sys.exit(main())