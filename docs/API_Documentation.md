# API Documentation for CandleVision

## Overview

CandleVision provides a comprehensive REST API for AI-driven technical analysis of financial markets. The API is built with FastAPI and follows OpenAPI specifications.

Base URL: `http://localhost:8000` (development)

## Authentication

All protected endpoints require JWT authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

### Get Authentication Token

**POST** `/auth/login`

```json
{
  "email": "user@example.com",
  "password": "password"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

## Endpoints

### Authentication Endpoints

#### Register User
**POST** `/auth/register`

Create a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword",
  "role": "Trader"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "role": "Trader",
  "registration_date": "2023-01-01T00:00:00Z"
}
```

#### Login User
**POST** `/auth/login`

Authenticate user and receive JWT token.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Get Current User
**GET** `/auth/me`

Get current authenticated user information.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "role": "Trader",
  "registration_date": "2023-01-01T00:00:00Z"
}
```

### Market Data Endpoints

#### Fetch Market Data
**POST** `/market-data/fetch`

Fetch OHLCV data for a specific symbol.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "symbol": "AAPL",
  "timeframe": "1d",
  "period": "1y"
}
```

**Response:**
```json
{
  "symbol": "AAPL",
  "timeframe": "1d",
  "data": [
    {
      "datetime": "2023-01-01T00:00:00Z",
      "open": 150.0,
      "high": 155.0,
      "low": 148.0,
      "close": 153.0,
      "volume": 1000000
    }
  ],
  "request_id": 123
}
```

#### Search Symbols
**GET** `/market-data/search/{query}`

Search for financial symbols.

**Headers:** `Authorization: Bearer <token>`

**Parameters:**
- `query` (path): Search term
- `limit` (query): Maximum results (default: 10)

**Response:**
```json
{
  "symbols": [
    {
      "symbol": "AAPL",
      "name": "Apple Inc.",
      "exchange": "NASDAQ"
    }
  ]
}
```

#### Get Symbol Information
**GET** `/market-data/info/{symbol}`

Get detailed information about a symbol.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "success": true,
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "currency": "USD",
  "exchange": "NASDAQ",
  "market_cap": 2800000000000,
  "sector": "Technology",
  "industry": "Consumer Electronics"
}
```

### Analysis Endpoints

#### Analyze Patterns
**POST** `/analysis/patterns`

Run AI pattern analysis on market data.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "market_data_id": 123,
  "use_cnn": true,
  "use_lstm": true,
  "confidence_threshold": 0.7
}
```

**Response:**
```json
{
  "id": 456,
  "detected_patterns": [
    {
      "pattern_type": "hammer",
      "confidence": 0.85,
      "start_index": 10,
      "end_index": 12,
      "bounding_box": {
        "x_min": 10,
        "x_max": 12,
        "y_min": 148.0,
        "y_max": 155.0
      }
    }
  ],
  "confidence_scores": {
    "overall_confidence": 0.75,
    "trend_direction": 0.8,
    "momentum": 0.7
  },
  "created_at": "2023-01-01T12:00:00Z"
}
```

#### Calculate Technical Indicators
**POST** `/analysis/indicators`

Calculate technical indicators for market data.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "market_data_id": 123,
  "indicators": ["RSI", "MACD"],
  "rsi_period": 14,
  "macd_fast": 12,
  "macd_slow": 26,
  "macd_signal": 9
}
```

**Response:**
```json
{
  "rsi_value": 65.5,
  "macd_value": 0.23,
  "macd_signal": 0.19,
  "macd_histogram": 0.04,
  "other_indicators": {
    "sma_20": 152.5,
    "ema_20": 153.1,
    "bollinger_upper": 160.0,
    "bollinger_lower": 145.0
  }
}
```

### Backtesting Endpoints

#### Run Backtest
**POST** `/backtest/run`

Execute a backtesting simulation.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "symbol": "AAPL",
  "start_date": "2022-01-01T00:00:00Z",
  "end_date": "2023-01-01T00:00:00Z",
  "initial_capital": 10000.0,
  "strategy_config": {
    "type": "simple_ma_crossover",
    "short_window": 10,
    "long_window": 30
  },
  "commission": 0.001
}
```

**Response:**
```json
{
  "id": 789,
  "performance_metrics": {
    "total_return": 0.15,
    "win_rate": 0.62,
    "profit_factor": 1.8,
    "max_drawdown": 0.08,
    "sharpe_ratio": 1.2,
    "num_trades": 25,
    "avg_trade_duration": 5.5
  },
  "created_at": "2023-01-01T12:00:00Z"
}
```

#### Get Backtest History
**GET** `/backtest/history`

Retrieve user's backtesting history.

**Headers:** `Authorization: Bearer <token>`

**Parameters:**
- `skip` (query): Number of records to skip (default: 0)
- `limit` (query): Maximum records to return (default: 100)

**Response:**
```json
{
  "reports": [
    {
      "id": 789,
      "config_json": "{\"symbol\": \"AAPL\", ...}",
      "performance_metrics": "{\"total_return\": 0.15, ...}",
      "created_at": "2023-01-01T12:00:00Z"
    }
  ]
}
```

### User Data Endpoints

#### Get Analysis History
**GET** `/user/analysis-history`

Retrieve user's analysis history.

**Headers:** `Authorization: Bearer <token>`

**Parameters:**
- `skip` (query): Number of records to skip (default: 0)
- `limit` (query): Maximum records to return (default: 100)

**Response:**
```json
{
  "analyses": [
    {
      "id": 456,
      "detected_patterns": "[{\"pattern_type\": \"hammer\", ...}]",
      "confidence_scores": "{\"overall_confidence\": 0.75}",
      "created_at": "2023-01-01T12:00:00Z"
    }
  ]
}
```

#### Get Market Data History
**GET** `/user/market-data-history`

Retrieve user's market data fetch history.

**Headers:** `Authorization: Bearer <token>`

**Parameters:**
- `skip` (query): Number of records to skip (default: 0)
- `limit` (query): Maximum records to return (default: 100)

**Response:**
```json
{
  "data_logs": [
    {
      "id": 123,
      "symbol": "AAPL",
      "time_range": "1d_1y",
      "created_at": "2023-01-01T10:00:00Z"
    }
  ]
}
```

### Admin Endpoints

#### Get All Users (Admin Only)
**GET** `/admin/users`

Retrieve all users (requires Admin role).

**Headers:** `Authorization: Bearer <admin-token>`

**Parameters:**
- `skip` (query): Number of records to skip (default: 0)
- `limit` (query): Maximum records to return (default: 100)

**Response:**
```json
{
  "users": [
    {
      "id": 1,
      "email": "user@example.com",
      "role": "Trader",
      "registration_date": "2023-01-01T00:00:00Z"
    }
  ]
}
```

#### Get System Statistics (Admin Only)
**GET** `/admin/system-stats`

Get system usage statistics (requires Admin role).

**Headers:** `Authorization: Bearer <admin-token>`

**Response:**
```json
{
  "total_users": 150,
  "total_analyses": 1250,
  "total_data_fetches": 5000,
  "timestamp": "2023-01-01T12:00:00Z"
}
```

### Health Check Endpoints

#### Root Endpoint
**GET** `/`

Basic API information.

**Response:**
```json
{
  "message": "Welcome to CandleVision API",
  "version": "1.0.0",
  "documentation": "/docs"
}
```

#### Health Check
**GET** `/health`

API health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2023-01-01T12:00:00Z",
  "version": "1.0.0"
}
```

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "detail": "Invalid request data"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "Not enough permissions"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

API endpoints are rate-limited to prevent abuse:
- 100 requests per minute per user
- 500 requests per minute for market data endpoints
- 10 requests per minute for backtesting endpoints

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
```

## Data Models

### Market Data Point
```json
{
  "datetime": "2023-01-01T00:00:00Z",
  "open": 150.0,
  "high": 155.0,
  "low": 148.0,
  "close": 153.0,
  "volume": 1000000
}
```

### Detected Pattern
```json
{
  "pattern_type": "hammer",
  "confidence": 0.85,
  "start_index": 10,
  "end_index": 12,
  "bounding_box": {
    "x_min": 10,
    "x_max": 12,
    "y_min": 148.0,
    "y_max": 155.0
  }
}
```

### Backtest Metrics
```json
{
  "total_return": 0.15,
  "win_rate": 0.62,
  "profit_factor": 1.8,
  "max_drawdown": 0.08,
  "sharpe_ratio": 1.2,
  "num_trades": 25,
  "avg_trade_duration": 5.5
}
```

## SDKs and Libraries

### Python SDK
```python
import candlevision

client = candlevision.Client(api_key="your-api-key")
data = client.fetch_market_data("AAPL", "1d", "1y")
patterns = client.analyze_patterns(data.request_id)
```

### JavaScript SDK
```javascript
import CandleVision from 'candlevision-js';

const client = new CandleVision({ apiKey: 'your-api-key' });
const data = await client.fetchMarketData('AAPL', '1d', '1y');
const patterns = await client.analyzePatterns(data.request_id);
```

## Interactive Documentation

Visit `http://localhost:8000/docs` for interactive API documentation powered by Swagger UI.

## Support

For API support and questions:
- Email: api-support@candlevision.com
- Documentation: https://docs.candlevision.com
- GitHub Issues: https://github.com/candlevision/api/issues