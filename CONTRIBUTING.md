# Contributing to CandleVision

Thank you for your interest in contributing to CandleVision! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Setup](#development-setup)
4. [Contribution Guidelines](#contribution-guidelines)
5. [Pull Request Process](#pull-request-process)
6. [Testing Guidelines](#testing-guidelines)
7. [Code Style](#code-style)
8. [Documentation](#documentation)
9. [Issue Reporting](#issue-reporting)
10. [Security](#security)

## Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, gender identity and expression, level of experience, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

Examples of behavior that contributes to creating a positive environment include:

- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

### Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be reported by contacting the project team at conduct@candlevision.com.

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Git
- PostgreSQL (for production)
- Redis (optional)

### Fork and Clone

1. Fork the repository on GitHub
2. Clone your fork locally:

```bash
git clone https://github.com/yourusername/candlevision.git
cd candlevision
```

3. Add the upstream repository:

```bash
git remote add upstream https://github.com/originalowner/candlevision.git
```

## Development Setup

### Backend Setup

1. Create a virtual environment:

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

3. Set up environment variables:

```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Run database migrations:

```bash
python -m alembic upgrade head
```

5. Start the development server:

```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

1. Navigate to frontend directory:

```bash
cd frontend
```

2. Install dependencies:

```bash
npm install
```

3. Start the development server:

```bash
npm run dev
```

### Development Database

For development, you can use SQLite (default) or PostgreSQL:

#### SQLite (Default)
```env
DATABASE_URL=sqlite:///./database/candlevision.db
```

#### PostgreSQL
```env
DATABASE_URL=postgresql://user:password@localhost:5432/candlevision_dev
```

## Contribution Guidelines

### Types of Contributions

We welcome several types of contributions:

- **Bug fixes**: Fix identified issues
- **Feature development**: Implement new features
- **Documentation**: Improve documentation
- **Testing**: Add or improve tests
- **Performance**: Optimize existing code
- **Security**: Address security concerns

### Before You Start

1. Check existing issues to avoid duplication
2. For major features, create an issue first to discuss the approach
3. Ensure your development environment is set up correctly
4. Read through the codebase to understand the architecture

### Branch Naming

Use descriptive branch names:

- `feature/add-new-indicator`
- `fix/portfolio-calculation-bug`
- `docs/api-documentation-update`
- `test/backtesting-engine-coverage`

### Commit Messages

Follow conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

Examples:
```
feat(ai): add LSTM model for price prediction
fix(api): resolve authentication token expiry issue
docs(readme): update installation instructions
test(backtesting): add unit tests for portfolio class
```

## Pull Request Process

### Before Submitting

1. Ensure all tests pass:

```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests
cd frontend
npm test
```

2. Check code quality:

```bash
# Python linting
flake8 app/
black app/ --check
mypy app/

# TypeScript linting
npm run lint
npm run type-check
```

3. Update documentation if needed
4. Add tests for new functionality

### Pull Request Template

When creating a pull request, use this template:

```markdown
## Description
Brief description of the changes made.

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Test improvement
- [ ] Performance optimization
- [ ] Refactoring

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] No breaking changes (or documented)

## Screenshots (if applicable)
Add screenshots for UI changes.

## Related Issues
Fixes #123
```

### Review Process

1. Automated checks must pass (CI/CD)
2. At least one code review from a maintainer
3. All discussions resolved
4. Documentation updated if needed
5. Tests covering new functionality

## Testing Guidelines

### Backend Testing

#### Unit Tests

```python
# tests/test_technical_indicators.py
import pytest
from app.services.technical_indicators import TechnicalIndicators

def test_calculate_rsi():
    """Test RSI calculation."""
    data = [44, 44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.85, 46.08, 45.89]
    ti = TechnicalIndicators()
    rsi = ti.calculate_rsi(data, period=14)
    
    assert isinstance(rsi, list)
    assert len(rsi) > 0
    assert all(0 <= value <= 100 for value in rsi if value is not None)

def test_calculate_macd():
    """Test MACD calculation."""
    data = list(range(50, 100))  # Sample price data
    ti = TechnicalIndicators()
    result = ti.calculate_macd(data)
    
    assert "macd" in result
    assert "signal" in result
    assert "histogram" in result
```

#### Integration Tests

```python
# tests/test_api_integration.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_market_data_endpoint():
    """Test market data API endpoint."""
    response = client.get("/api/market-data/AAPL?timeframe=1d&limit=100")
    
    assert response.status_code == 200
    data = response.json()
    assert "symbol" in data
    assert "data" in data
    assert len(data["data"]) <= 100

def test_analysis_endpoint_requires_auth():
    """Test that analysis endpoint requires authentication."""
    response = client.post("/api/analysis/technical", json={
        "symbol": "AAPL",
        "indicators": ["rsi", "macd"]
    })
    
    assert response.status_code == 401
```

### Frontend Testing

#### Component Tests

```typescript
// src/components/__tests__/Dashboard.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import Dashboard from '../Dashboard';

describe('Dashboard Component', () => {
  test('renders dashboard title', () => {
    render(<Dashboard />);
    expect(screen.getByText('CandleVision Dashboard')).toBeInTheDocument();
  });

  test('displays market data when loaded', async () => {
    render(<Dashboard />);
    
    // Mock API response
    const mockData = { symbol: 'AAPL', price: 150.00 };
    // ... test implementation
  });
});
```

#### Integration Tests

```typescript
// src/tests/integration/auth.test.tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import App from '../App';

describe('Authentication Flow', () => {
  test('user can login and access dashboard', async () => {
    render(<App />);
    
    // Navigate to login
    fireEvent.click(screen.getByText('Login'));
    
    // Fill login form
    fireEvent.change(screen.getByLabelText('Email'), {
      target: { value: 'test@example.com' }
    });
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'password123' }
    });
    
    // Submit form
    fireEvent.click(screen.getByText('Sign In'));
    
    // Verify dashboard loads
    await waitFor(() => {
      expect(screen.getByText('Dashboard')).toBeInTheDocument();
    });
  });
});
```

### Test Coverage

Maintain minimum test coverage:
- Backend: 85%
- Frontend: 80%

Check coverage:

```bash
# Backend
pytest --cov=app tests/ --cov-report=html

# Frontend
npm run test:coverage
```

## Code Style

### Python (Backend)

We use Black, flake8, and isort for Python code formatting:

```bash
# Format code
black app/
isort app/

# Check linting
flake8 app/
mypy app/
```

#### Configuration

`.flake8`:
```ini
[flake8]
max-line-length = 88
exclude = venv,migrations,__pycache__
ignore = E203,W503
```

`pyproject.toml`:
```toml
[tool.black]
line-length = 88
target-version = ['py311']

[tool.isort]
profile = "black"
multi_line_output = 3
```

### TypeScript (Frontend)

We use ESLint and Prettier for TypeScript code formatting:

```bash
# Format code
npm run format

# Check linting
npm run lint
npm run type-check
```

#### Configuration

`.eslintrc.js`:
```javascript
module.exports = {
  extends: [
    '@typescript-eslint/recommended',
    'plugin:react/recommended',
    'plugin:react-hooks/recommended',
    'prettier'
  ],
  rules: {
    'react/react-in-jsx-scope': 'off',
    '@typescript-eslint/explicit-function-return-type': 'warn',
    '@typescript-eslint/no-unused-vars': 'error'
  }
};
```

### Documentation Style

- Use clear, concise language
- Include code examples
- Keep documentation up to date
- Use proper Markdown formatting

## Documentation

### API Documentation

API documentation is auto-generated from FastAPI. To update:

1. Add proper docstrings to endpoint functions:

```python
@router.post("/analysis/technical")
async def analyze_technical_indicators(
    request: TechnicalAnalysisRequest,
    current_user: User = Depends(get_current_user)
) -> TechnicalAnalysisResponse:
    """
    Analyze technical indicators for a given symbol.
    
    Args:
        request: Technical analysis request parameters
        current_user: Authenticated user
        
    Returns:
        Technical analysis results including indicators and signals
        
    Raises:
        HTTPException: If symbol is invalid or data unavailable
    """
```

2. Use proper type hints and Pydantic models
3. Update `docs/API_Documentation.md` if needed

### Code Documentation

```python
class BacktestingEngine:
    """
    Backtesting engine for trading strategy evaluation.
    
    This class provides functionality to simulate trading strategies
    against historical data and calculate performance metrics.
    
    Attributes:
        initial_capital: Starting capital for backtesting
        commission: Commission rate per trade
        
    Example:
        >>> engine = BacktestingEngine(initial_capital=10000)
        >>> results = engine.run_backtest(strategy, data)
        >>> print(f"Total return: {results.total_return:.2%}")
    """
    
    def run_backtest(
        self, 
        strategy: Strategy, 
        data: pd.DataFrame
    ) -> BacktestResults:
        """
        Execute backtest for given strategy and data.
        
        Args:
            strategy: Trading strategy to test
            data: Historical market data
            
        Returns:
            Backtest results with performance metrics
            
        Raises:
            ValueError: If data is insufficient for strategy requirements
        """
```

## Issue Reporting

### Bug Reports

Use the bug report template:

```markdown
**Describe the bug**
A clear description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected behavior**
What you expected to happen.

**Screenshots**
If applicable, add screenshots.

**Environment:**
- OS: [e.g. Windows 10]
- Browser: [e.g. Chrome 94]
- Python version: [e.g. 3.11.0]
- Node.js version: [e.g. 18.15.0]

**Additional context**
Any other context about the problem.
```

### Feature Requests

Use the feature request template:

```markdown
**Is your feature request related to a problem?**
A clear description of what the problem is.

**Describe the solution you'd like**
A clear description of what you want to happen.

**Describe alternatives you've considered**
Alternative solutions or features you've considered.

**Additional context**
Any other context or screenshots about the feature request.
```

### Labels

Use appropriate labels:
- `bug`: Something isn't working
- `enhancement`: New feature or request
- `documentation`: Improvements or additions to documentation
- `good first issue`: Good for newcomers
- `help wanted`: Extra attention is needed
- `priority:high`: High priority issue
- `component:backend`: Backend-related issue
- `component:frontend`: Frontend-related issue
- `component:ai`: AI/ML-related issue

## Security

### Reporting Security Vulnerabilities

**Do not report security vulnerabilities through public GitHub issues.**

Instead, please report them to security@candlevision.com.

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

### Security Guidelines

1. **Authentication**: Always use proper authentication for protected endpoints
2. **Input Validation**: Validate all user inputs
3. **SQL Injection**: Use parameterized queries
4. **XSS Prevention**: Sanitize user content
5. **HTTPS**: Use HTTPS in production
6. **Secrets**: Never commit secrets to the repository

### Code Review Security Checklist

- [ ] No hardcoded secrets or API keys
- [ ] Proper input validation
- [ ] Authentication/authorization checks
- [ ] No SQL injection vulnerabilities
- [ ] XSS prevention measures
- [ ] Error messages don't leak sensitive information
- [ ] Proper logging (no sensitive data in logs)

## Development Workflow

### Typical Workflow

1. **Create Issue**: For bugs or feature requests
2. **Create Branch**: From the main branch
3. **Develop**: Implement changes with tests
4. **Test**: Run all tests locally
5. **Commit**: Use conventional commit messages
6. **Push**: Push to your fork
7. **Pull Request**: Create PR with description
8. **Review**: Address feedback
9. **Merge**: Maintainer merges after approval

### Git Workflow

```bash
# Stay up to date
git checkout main
git pull upstream main

# Create feature branch
git checkout -b feature/new-feature

# Make changes and commit
git add .
git commit -m "feat: add new feature"

# Push to your fork
git push origin feature/new-feature

# Create pull request on GitHub
```

### Release Process

1. **Version Bump**: Update version numbers
2. **Changelog**: Update CHANGELOG.md
3. **Tag**: Create git tag
4. **Release**: Create GitHub release
5. **Deploy**: Deploy to production

## Resources

### Useful Links

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://reactjs.org/docs/)
- [TypeScript Documentation](https://www.typescriptlang.org/docs/)
- [Material-UI Documentation](https://mui.com/)
- [TensorFlow Documentation](https://www.tensorflow.org/)
- [TA-Lib Documentation](https://mrjbq7.github.io/ta-lib/)

### Development Tools

- **IDE**: VS Code with Python and TypeScript extensions
- **API Testing**: Postman or Insomnia
- **Database GUI**: pgAdmin or DBeaver
- **Git GUI**: GitKraken or SourceTree

### Learning Resources

- [Python Best Practices](https://docs.python-guide.org/)
- [React Best Practices](https://reactjs.org/docs/thinking-in-react.html)
- [API Design Guidelines](https://restfulapi.net/)
- [Testing Best Practices](https://docs.pytest.org/en/stable/goodpractices.html)

## Getting Help

### Community

- **Discussions**: GitHub Discussions for questions
- **Slack**: #candlevision-dev channel
- **Email**: dev@candlevision.com

### Mentorship

New contributors can request mentorship:
- Email: mentorship@candlevision.com
- Include: Experience level, areas of interest, availability

## Recognition

Contributors are recognized in:
- README.md contributors section
- Release notes
- Annual contributor report
- Contributor wall of fame

## License

By contributing to CandleVision, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to CandleVision! Your contributions help make this project better for everyone.