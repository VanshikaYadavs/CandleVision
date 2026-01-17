import React from 'react';
import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  IconButton,
  Box,
} from '@mui/material';
import {
  Timeline,
  Analytics,
  Assessment,
  Login,
  Menu as MenuIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';

const Navbar: React.FC = () => {
  const navigate = useNavigate();

  return (
    <AppBar position="static" sx={{ background: 'linear-gradient(45deg, #1a1d3a 30%, #2d3561 90%)' }}>
      <Toolbar>
        <IconButton
          edge="start"
          color="inherit"
          aria-label="menu"
          sx={{ mr: 2 }}
        >
          <MenuIcon />
        </IconButton>
        <Typography variant="h6" component="div" sx={{ flexGrow: 1, fontWeight: 'bold' }}>
          🕯️ CandleVision
        </Typography>
        
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Button
            color="inherit"
            startIcon={<Timeline />}
            onClick={() => navigate('/')}
          >
            Dashboard
          </Button>
          <Button
            color="inherit"
            startIcon={<Analytics />}
            onClick={() => navigate('/analysis')}
          >
            Analysis
          </Button>
          <Button
            color="inherit"
            startIcon={<Assessment />}
            onClick={() => navigate('/backtesting')}
          >
            Backtesting
          </Button>
          <Button
            color="inherit"
            startIcon={<Login />}
            onClick={() => navigate('/login')}
          >
            Login
          </Button>
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Navbar;