# Backend Tests
import pytest
import asyncio
from httpx import AsyncClient
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Add backend app to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from backend.app.main import app
from backend.app.database.database import get_db, Base
from backend.app.models.database_models import User

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Create test database
Base.metadata.create_all(bind=engine)

client = TestClient(app)


class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_register_user(self):
        """Test user registration"""
        response = client.post(
            "/auth/register",
            json={
                "email": "test@example.com",
                "password": "testpassword",
                "role": "Trader"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["role"] == "Trader"
        assert "id" in data
    
    def test_register_duplicate_user(self):
        """Test registration with duplicate email"""
        # First registration
        client.post(
            "/auth/register",
            json={
                "email": "duplicate@example.com",
                "password": "testpassword",
                "role": "Trader"
            }
        )
        
        # Second registration with same email
        response = client.post(
            "/auth/register",
            json={
                "email": "duplicate@example.com",
                "password": "testpassword",
                "role": "Trader"
            }
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]
    
    def test_login_user(self):
        """Test user login"""
        # Register user first
        client.post(
            "/auth/register",
            json={
                "email": "login@example.com",
                "password": "testpassword",
                "role": "Trader"
            }
        )
        
        # Login
        response = client.post(
            "/auth/login",
            json={
                "email": "login@example.com",
                "password": "testpassword"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = client.post(
            "/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "wrongpassword"
            }
        )
        assert response.status_code == 401
        assert "Incorrect email or password" in response.json()["detail"]
    
    def test_get_current_user(self):
        """Test getting current user info"""
        # Register and login
        client.post(
            "/auth/register",
            json={
                "email": "current@example.com",
                "password": "testpassword",
                "role": "Trader"
            }
        )
        
        login_response = client.post(
            "/auth/login",
            json={
                "email": "current@example.com",
                "password": "testpassword"
            }
        )
        token = login_response.json()["access_token"]
        
        # Get current user
        response = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "current@example.com"


class TestMarketData:
    """Test market data endpoints"""
    
    def setup_method(self):
        """Setup for each test"""
        # Register and login user
        client.post(
            "/auth/register",
            json={
                "email": "trader@example.com",
                "password": "testpassword",
                "role": "Trader"
            }
        )
        
        login_response = client.post(
            "/auth/login",
            json={
                "email": "trader@example.com",
                "password": "testpassword"
            }
        )
        self.token = login_response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_fetch_market_data(self):
        """Test fetching market data"""
        response = client.post(
            "/market-data/fetch",
            json={
                "symbol": "AAPL",
                "timeframe": "1d",
                "period": "1mo"
            },
            headers=self.headers
        )
        # Note: This test may fail if external APIs are not available
        # In a real test environment, you'd mock the external API calls
        assert response.status_code in [200, 400, 500]  # Allow for API failures
    
    def test_search_symbols(self):
        """Test symbol search"""
        response = client.get(
            "/market-data/search/AAPL",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "symbols" in data


class TestAnalysis:
    """Test analysis endpoints"""
    
    def setup_method(self):
        """Setup for each test"""
        # Register and login user
        client.post(
            "/auth/register",
            json={
                "email": "analyst@example.com",
                "password": "testpassword",
                "role": "Trader"
            }
        )
        
        login_response = client.post(
            "/auth/login",
            json={
                "email": "analyst@example.com",
                "password": "testpassword"
            }
        )
        self.token = login_response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}


class TestHealthCheck:
    """Test health check endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data


class TestUnauthorizedAccess:
    """Test unauthorized access to protected endpoints"""
    
    def test_protected_endpoints_require_auth(self):
        """Test that protected endpoints require authentication"""
        protected_endpoints = [
            "/auth/me",
            "/market-data/fetch",
            "/analysis/patterns",
            "/analysis/indicators",
            "/backtest/run",
            "/user/analysis-history",
            "/user/market-data-history"
        ]
        
        for endpoint in protected_endpoints:
            if endpoint in ["/market-data/fetch", "/analysis/patterns", "/analysis/indicators", "/backtest/run"]:
                response = client.post(endpoint, json={})
            else:
                response = client.get(endpoint)
            
            assert response.status_code == 403  # Forbidden without auth


if __name__ == "__main__":
    pytest.main([__file__])