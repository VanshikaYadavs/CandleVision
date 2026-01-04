import React from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  LinearProgress,
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  Assessment,
  Timeline,
} from '@mui/icons-material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

// Mock data for charts
const mockPriceData = [
  { time: '09:00', price: 150.25 },
  { time: '10:00', price: 152.30 },
  { time: '11:00', price: 148.90 },
  { time: '12:00', price: 155.75 },
  { time: '13:00', price: 153.20 },
  { time: '14:00', price: 157.80 },
  { time: '15:00', price: 160.45 },
  { time: '16:00', price: 158.90 },
];

const Dashboard: React.FC = () => {
  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      {/* Header */}
      <Typography variant="h4" gutterBottom sx={{ color: '#00ff88', fontWeight: 'bold' }}>
        Dashboard
      </Typography>
      
      {/* Statistics Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
            <CardContent>
              <Box display="flex" alignItems="center">
                <TrendingUp sx={{ mr: 2, fontSize: 40 }} />
                <div>
                  <Typography variant="h6">Portfolio Value</Typography>
                  <Typography variant="h4">$52,840</Typography>
                  <Typography variant="body2" color="lightgreen">+2.5%</Typography>
                </div>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' }}>
            <CardContent>
              <Box display="flex" alignItems="center">
                <Assessment sx={{ mr: 2, fontSize: 40 }} />
                <div>
                  <Typography variant="h6">Active Positions</Typography>
                  <Typography variant="h4">12</Typography>
                  <Typography variant="body2" color="lightblue">3 new today</Typography>
                </div>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' }}>
            <CardContent>
              <Box display="flex" alignItems="center">
                <TrendingDown sx={{ mr: 2, fontSize: 40 }} />
                <div>
                  <Typography variant="h6">Today's P&L</Typography>
                  <Typography variant="h4">+$1,247</Typography>
                  <Typography variant="body2" color="lightgreen">+4.2%</Typography>
                </div>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)' }}>
            <CardContent>
              <Box display="flex" alignItems="center">
                <Timeline sx={{ mr: 2, fontSize: 40 }} />
                <div>
                  <Typography variant="h6">Win Rate</Typography>
                  <Typography variant="h4">68%</Typography>
                  <Typography variant="body2" color="lightyellow">Last 30 trades</Typography>
                </div>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        {/* Price Chart */}
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              AAPL - Apple Inc.
            </Typography>
            <ResponsiveContainer width="100%" height={400}>
              <LineChart data={mockPriceData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                <XAxis dataKey="time" stroke="#666" />
                <YAxis stroke="#666" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#2a2d4a', 
                    border: '1px solid #00ff88',
                    borderRadius: '8px'
                  }} 
                />
                <Line 
                  type="monotone" 
                  dataKey="price" 
                  stroke="#00ff88" 
                  strokeWidth={2}
                  dot={{ fill: '#00ff88', strokeWidth: 2, r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Market Summary */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              Market Summary
            </Typography>
            
            {[
              { symbol: 'AAPL', price: 158.90, change: +2.5 },
              { symbol: 'GOOGL', price: 2435.50, change: -0.8 },
              { symbol: 'TSLA', price: 245.30, change: +5.2 },
              { symbol: 'MSFT', price: 334.75, change: +1.1 },
              { symbol: 'AMZN', price: 127.80, change: -1.3 },
            ].map((stock) => (
              <Box key={stock.symbol} sx={{ mb: 2, p: 2, border: '1px solid #333', borderRadius: 1 }}>
                <Box display="flex" justifyContent="space-between" alignItems="center">
                  <Typography variant="h6">{stock.symbol}</Typography>
                  <Box textAlign="right">
                    <Typography variant="body1">${stock.price}</Typography>
                    <Typography 
                      variant="body2" 
                      color={stock.change > 0 ? 'lightgreen' : 'lightcoral'}
                    >
                      {stock.change > 0 ? '+' : ''}{stock.change}%
                    </Typography>
                  </Box>
                </Box>
                <LinearProgress 
                  variant="determinate" 
                  value={Math.abs(stock.change) * 10} 
                  sx={{ 
                    mt: 1,
                    '& .MuiLinearProgress-bar': {
                      backgroundColor: stock.change > 0 ? '#00ff88' : '#ff4081'
                    }
                  }}
                />
              </Box>
            ))}
          </Paper>
        </Grid>

        {/* Recent Activity */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              Recent Activity
            </Typography>
            <Box>
              {[
                { action: 'Buy', symbol: 'AAPL', quantity: 50, price: 158.90, time: '2 minutes ago' },
                { action: 'Sell', symbol: 'GOOGL', quantity: 10, price: 2435.50, time: '15 minutes ago' },
                { action: 'Buy', symbol: 'TSLA', quantity: 25, price: 245.30, time: '1 hour ago' },
                { action: 'Alert', symbol: 'MSFT', message: 'RSI oversold signal', time: '2 hours ago' },
              ].map((activity, index) => (
                <Box key={index} sx={{ p: 2, mb: 1, border: '1px solid #333', borderRadius: 1 }}>
                  <Box display="flex" justifyContent="space-between" alignItems="center">
                    <Box>
                      <Typography variant="body1">
                        <strong>{activity.action}</strong> {activity.symbol}
                        {activity.quantity && ` - ${activity.quantity} shares @ $${activity.price}`}
                        {activity.message && ` - ${activity.message}`}
                      </Typography>
                    </Box>
                    <Typography variant="body2" color="textSecondary">
                      {activity.time}
                    </Typography>
                  </Box>
                </Box>
              ))}
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default Dashboard;