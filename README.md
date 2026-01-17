# CandleVision - AI-Driven Technical Analysis

CandleVision is an advanced AI-powered web application for technical analysis of financial market data, focusing on candlestick pattern recognition and signal generation. It provides traders with sophisticated analysis tools powered by deep learning models including CNN for pattern detection and LSTM/GRU for sequential analysis.

## 🚀 Features

### Core Functionality
- **AI Pattern Recognition**: CNN-based candlestick pattern detection with confidence scores
- **Sequential Analysis**: LSTM/GRU models for trend and momentum analysis
- **Technical Indicators**: Comprehensive set including RSI, MACD, Bollinger Bands, and more
- **Market Data Integration**: Real-time data from Yahoo Finance and Alpha Vantage APIs
- **Backtesting Engine**: Strategy simulation with performance metrics
- **Interactive Charts**: TradingView integration for professional charting

### User Features
- **User Management**: Registration, authentication, and role-based access
- **Dashboard**: Real-time market overview and analysis tools
- **Analysis Panel**: AI-powered pattern detection and technical analysis
- **Backtesting Panel**: Strategy testing with historical data
- **Results Export**: Download analysis results and reports
- **History Tracking**: Complete audit trail of analyses and trades

### AI Models
- **CNN Pattern Detection**: Identifies 13+ candlestick patterns
- **LSTM Sequence Analysis**: Trend direction and momentum prediction
- **Technical Indicators**: 20+ indicators with TA-Lib integration
- **Confidence Scoring**: Reliability metrics for all predictions

## 🏗️ Architecture

### System Components
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │   AI Models     │
│   (React.js)    │◄──►│   (FastAPI)     │◄──►│ (CNN/LSTM/GRU)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │    Database     │              │
         └──────────────►│  (SQLAlchemy)   │◄─────────────┘
                        └─────────────────┘
                                │
                      ┌─────────────────┐
                      │ External APIs   │
                      │ (Yahoo Finance, │
                      │ Alpha Vantage)  │
                      └─────────────────┘
```

### Technology Stack
- **Frontend**: React.js, TypeScript, Material-UI, TradingView Charts
- **Backend**: FastAPI, Python, SQLAlchemy, Pydantic
- **AI/ML**: TensorFlow, PyTorch, TA-Lib, NumPy, Pandas
- **Database**: SQLite (development), PostgreSQL (production)
- **Authentication**: JWT tokens with bcrypt hashing
- **Testing**: pytest, React Testing Library

## 📋 Requirements

### System Requirements
- Python 3.9+
- Node.js 16+
- 8GB RAM minimum (16GB recommended)
- 10GB storage space

### External Dependencies
- Alpha Vantage API key (optional)
- Yahoo Finance access
- Internet connection for market data

## 🛠️ Installation

### 1. Clone Repository
```bash
git clone https://github.com/your-username/candlevision.git
cd candlevision
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r ../requirements.txt

# Setup environment variables
cp ../.env.example .env
# Edit .env with your API keys and configuration

# Initialize database
python -c "from app.database.database import engine; from app.models.database_models import Base; Base.metadata.create_all(bind=engine)"

# Start backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 4. Access Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Database
DATABASE_URL=sqlite:///./database/candlevision.db

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# External APIs
ALPHA_VANTAGE_API_KEY=your-api-key
YAHOO_FINANCE_API_KEY=your-api-key

# AI Models
CNN_MODEL_PATH=./ai_models/cnn_pattern_detection.h5
LSTM_MODEL_PATH=./ai_models/lstm_price_prediction.h5
GRU_MODEL_PATH=./ai_models/gru_sequence_analysis.h5

# Application
DEBUG=True
CORS_ORIGINS=["http://localhost:3000"]
MAX_REQUESTS_PER_MINUTE=100
```

### Database Configuration

For production, use PostgreSQL:
```env
DATABASE_URL=postgresql://user:password@localhost/candlevision
```

## 🔄 Migration to Supabase

The backend has been updated to use Supabase for database management and API integration. This change simplifies the architecture and improves scalability.

### Changes:
- **Database**: Migrated from SQLite to Supabase's inbuilt database.
- **Services**: Refactored to use Supabase APIs for data acquisition and storage.
- **Configuration**: Added Supabase credentials (`SUPABASE_URL` and `SUPABASE_KEY`) to the environment variables.

### Setup Instructions:
1. **Supabase Configuration**:
   - Create a Supabase project.
   - Add the required tables and schemas.
2. **Environment Variables**:
   - Set `SUPABASE_URL` and `SUPABASE_KEY` in the `.env` file.
3. **Install Dependencies**:
   - Run `pip install -r requirements.txt` to install the Supabase Python client.
4. **Run the Application**:
   - Start the backend server using `uvicorn main:app --reload`.

### Benefits:
- Simplified database management.
- Scalable and secure backend.
- Reduced reliance on multiple external APIs.

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

### AI Model Tests
```bash
cd backend
pytest tests/test_ai_models.py -v
```

### Integration Tests
```bash
pytest tests/test_backend.py::TestMarketData -v
```

## 📊 Usage Examples

### 1. Basic Pattern Analysis
```python
from services.ai_pattern_engine import PatternRecognitionEngine
import pandas as pd

# Initialize engine
engine = PatternRecognitionEngine()

# Load OHLCV data
data = pd.read_csv('market_data.csv')

# Run analysis
results = engine.analyze_patterns(
    data, 
    use_cnn=True, 
    use_lstm=True, 
    confidence_threshold=0.7
)

print(f"Detected {len(results['detected_patterns'])} patterns")
```

### 2. Technical Indicators
```python
from services.technical_indicators import TechnicalIndicators

indicators = TechnicalIndicators()
all_indicators = indicators.calculate_all_indicators(ohlcv_data)

print(f"RSI: {all_indicators['rsi'].iloc[-1]:.2f}")
print(f"MACD: {all_indicators['macd'].iloc[-1]:.4f}")
```

### 3. Backtesting
```python
from services.backtesting import BacktestingEngine

engine = BacktestingEngine()

results = engine.run_backtest(
    data=historical_data,
    strategy_config={
        "type": "simple_ma_crossover",
        "short_window": 10,
        "long_window": 30
    },
    initial_capital=10000
)

print(f"Total Return: {results['total_return']:.2%}")
print(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
```

## 🎯 API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user

### Market Data
- `POST /market-data/fetch` - Fetch OHLCV data
- `GET /market-data/search/{query}` - Search symbols
- `GET /market-data/info/{symbol}` - Symbol information

### Analysis
- `POST /analysis/patterns` - AI pattern detection
- `POST /analysis/indicators` - Technical indicators
- `GET /user/analysis-history` - Analysis history

### Backtesting
- `POST /backtest/run` - Run backtest
- `GET /backtest/history` - Backtest history

## 🔒 Security

### Authentication
- JWT token-based authentication
- Bcrypt password hashing
- Role-based access control (Trader/Admin)

### API Security
- Rate limiting
- CORS protection
- Input validation with Pydantic
- SQL injection prevention

### Data Protection
- Sensitive data encryption
- Secure API key storage
- User data isolation

## 🚀 Deployment

### Docker Deployment
```bash
# Build containers
docker-compose build

# Start services
docker-compose up -d
```

### Production Deployment
1. Set production environment variables
2. Use PostgreSQL database
3. Configure reverse proxy (nginx)
4. Enable HTTPS with SSL certificates
5. Set up monitoring and logging

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create feature branch
3. Install development dependencies
4. Run tests before committing
5. Submit pull request

### Code Standards
- Follow PEP 8 for Python
- Use TypeScript for frontend
- Write comprehensive tests
- Document all functions
- Use conventional commits

## 📈 Performance

### Benchmarks
- API response time: <200ms average
- Pattern detection: <5s for 1 year data
- Database queries: <100ms
- Frontend load time: <3s

### Optimization
- Efficient data structures
- Caching strategies
- Database indexing
- Lazy loading
- Code splitting

## 🐛 Troubleshooting

### Common Issues

**Connection Errors**
```bash
# Check backend status
curl http://localhost:8000/health

# Verify database connection
python -c "from backend.app.database.database import engine; print(engine.connect())"
```

**AI Model Issues**
```bash
# Check model files
ls -la ai_models/

# Verify dependencies
pip list | grep -E "(tensorflow|torch|talib)"
```

**Frontend Issues**
```bash
# Clear cache
npm cache clean --force

# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

- Documentation: [docs/](docs/)
- Issues: [GitHub Issues](https://github.com/your-username/candlevision/issues)
- Email: support@candlevision.com

## 🙏 Acknowledgments

- [TA-Lib](https://ta-lib.org/) for technical analysis functions
- [TradingView](https://www.tradingview.com/) for charting capabilities
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent web framework
- [React](https://reactjs.org/) for the frontend framework

## 📊 Roadmap

### Version 2.0
- [ ] Real-time streaming data
- [ ] Advanced ML models (Transformers)
- [ ] Portfolio optimization
- [ ] Social trading features
- [ ] Mobile application

### Version 2.1
- [ ] Cryptocurrency support
- [ ] Options trading analysis
- [ ] Risk management tools
- [ ] API marketplace

---

**Disclaimer**: CandleVision is for educational and research purposes. It does not provide financial advice. Always consult with financial professionals before making investment decisions.