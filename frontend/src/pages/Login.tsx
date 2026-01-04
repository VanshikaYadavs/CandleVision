import React, { useState } from 'react';
import {
  Container,
  Paper,
  Typography,
  TextField,
  Button,
  Box,
  Card,
  CardContent,
  Link,
  Alert,
} from '@mui/material';
import { Login as LoginIcon, Person, Lock } from '@mui/icons-material';

const Login: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const handleLogin = () => {
    // Mock login validation
    if (!email || !password) {
      setError('Please enter both email and password');
      return;
    }
    
    if (email === 'demo@candlevision.com' && password === 'demo123') {
      setError('');
      alert('Login successful! (This is a demo)');
      // In a real app, this would redirect to dashboard
    } else {
      setError('Invalid credentials. Try demo@candlevision.com / demo123');
    }
  };

  return (
    <Container maxWidth="sm" sx={{ mt: 8, mb: 4 }}>
      <Paper 
        sx={{ 
          p: 4, 
          background: 'linear-gradient(135deg, #1a1d3a 0%, #2d3561 100%)',
          border: '1px solid #00ff88',
          borderRadius: 2
        }}
      >
        {/* Header */}
        <Box textAlign="center" mb={4}>
          <Typography variant="h3" sx={{ color: '#00ff88', fontWeight: 'bold', mb: 1 }}>
            🕯️ CandleVision
          </Typography>
          <Typography variant="h5" color="textSecondary">
            AI-Driven Technical Analysis
          </Typography>
          <Typography variant="body2" color="textSecondary" sx={{ mt: 2 }}>
            Sign in to access advanced trading insights
          </Typography>
        </Box>

        {/* Demo Alert */}
        <Alert severity="info" sx={{ mb: 3 }}>
          <strong>Demo Credentials:</strong><br />
          Email: demo@candlevision.com<br />
          Password: demo123
        </Alert>

        {/* Error Alert */}
        {error && (
          <Alert severity="error" sx={{ mb: 3 }}>
            {error}
          </Alert>
        )}

        {/* Login Form */}
        <Box component="form" onSubmit={(e) => { e.preventDefault(); handleLogin(); }}>
          <TextField
            fullWidth
            label="Email Address"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            InputProps={{
              startAdornment: <Person sx={{ mr: 1, color: 'action.active' }} />
            }}
            sx={{ mb: 3 }}
          />
          
          <TextField
            fullWidth
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            InputProps={{
              startAdornment: <Lock sx={{ mr: 1, color: 'action.active' }} />
            }}
            sx={{ mb: 3 }}
          />

          <Button
            fullWidth
            variant="contained"
            onClick={handleLogin}
            startIcon={<LoginIcon />}
            sx={{ 
              py: 1.5,
              background: 'linear-gradient(45deg, #00ff88 30%, #00cc6a 90%)',
              color: 'black',
              fontWeight: 'bold',
              fontSize: '1.1rem',
              mb: 3
            }}
          >
            Sign In
          </Button>
        </Box>

        {/* Additional Links */}
        <Box textAlign="center">
          <Link href="#" color="primary" sx={{ mr: 2 }}>
            Forgot Password?
          </Link>
          <Link href="#" color="primary">
            Create Account
          </Link>
        </Box>
      </Paper>

      {/* Features Overview */}
      <Box mt={4}>
        <Typography variant="h6" textAlign="center" gutterBottom>
          Why Choose CandleVision?
        </Typography>
        
        <Box display="flex" gap={2} mt={3}>
          <Card sx={{ flex: 1, background: '#1a1d3a' }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography variant="h6" color="primary" gutterBottom>
                🤖 AI-Powered
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Advanced CNN & LSTM models for pattern recognition
              </Typography>
            </CardContent>
          </Card>
          
          <Card sx={{ flex: 1, background: '#1a1d3a' }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography variant="h6" color="primary" gutterBottom>
                📊 Real-time Data
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Live market data and technical indicators
              </Typography>
            </CardContent>
          </Card>
          
          <Card sx={{ flex: 1, background: '#1a1d3a' }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography variant="h6" color="primary" gutterBottom>
                🎯 Backtesting
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Comprehensive strategy testing and optimization
              </Typography>
            </CardContent>
          </Card>
        </Box>
      </Box>
    </Container>
  );
};

export default Login;