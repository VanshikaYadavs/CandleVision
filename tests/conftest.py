# Test configuration for pytest
import pytest
import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(project_root, '..'))

# Test markers
pytest_plugins = []

def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "external_api: mark test as requiring external API access"
    )

# Fixtures for common test data
@pytest.fixture
def sample_ohlcv_data():
    """Fixture for sample OHLCV data"""
    import pandas as pd
    import numpy as np
    
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    np.random.seed(42)
    
    base_price = 100
    returns = np.random.normal(0.001, 0.02, 100)
    prices = [base_price]
    
    for ret in returns[1:]:
        prices.append(prices[-1] * (1 + ret))
    
    return pd.DataFrame({
        'open': [p * 0.995 for p in prices],
        'high': [p * 1.01 for p in prices],
        'low': [p * 0.99 for p in prices],
        'close': prices,
        'volume': np.random.randint(1000000, 5000000, 100)
    }, index=dates)

@pytest.fixture
def test_user_data():
    """Fixture for test user data"""
    return {
        "email": "test@example.com",
        "password": "testpassword",
        "role": "Trader"
    }

@pytest.fixture
def authenticated_headers(test_user_data):
    """Fixture for authenticated request headers"""
    from fastapi.testclient import TestClient
    import sys
    import os
    
    # Import the FastAPI app
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
    from backend.app.main import app
    
    client = TestClient(app)
    
    # Register user
    client.post("/auth/register", json=test_user_data)
    
    # Login and get token
    login_response = client.post(
        "/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
    )
    token = login_response.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}

# Test database cleanup
@pytest.fixture(autouse=True)
def cleanup_test_db():
    """Clean up test database after each test"""
    yield
    
    # Cleanup logic here if needed
    test_db_path = "test.db"
    if os.path.exists(test_db_path):
        os.remove(test_db_path)