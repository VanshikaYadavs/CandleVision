import React, { useState } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  TextField,
  Button,
  Box,
  Card,
  CardContent,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
} from '@mui/material';
import { PlayArrow, Stop, Assessment } from '@mui/icons-material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from 'recharts';

// Mock backtest results data
const mockEquityCurve = [
  { date: 'Jan', value: 10000 },
  { date: 'Feb', value: 10500 },
  { date: 'Mar', value: 9800 },
  { date: 'Apr', value: 11200 },
  { date: 'May', value: 12100 },
  { date: 'Jun', value: 11800 },
  { date: 'Jul', value: 13400 },
  { date: 'Aug', value: 12900 },
  { date: 'Sep', value: 14200 },
];

const mockTrades = [
  { id: 1, symbol: 'AAPL', type: 'Buy', entry: 150.25, exit: 158.90, pnl: 865, date: '2025-09-15' },
  { id: 2, symbol: 'GOOGL', type: 'Sell', entry: 2450.00, exit: 2425.50, pnl: -245, date: '2025-09-14' },
  { id: 3, symbol: 'TSLA', type: 'Buy', entry: 240.30, exit: 255.75, pnl: 1545, date: '2025-09-13' },
  { id: 4, symbol: 'MSFT', type: 'Buy', entry: 330.80, exit: 334.75, pnl: 395, date: '2025-09-12' },
  { id: 5, symbol: 'AMZN', type: 'Sell', entry: 130.20, exit: 127.80, pnl: 240, date: '2025-09-11' },
];

const Backtesting: React.FC = () => {
  const [strategy, setStrategy] = useState('SMA Crossover');
  const [symbol, setSymbol] = useState('AAPL');
  const [startDate, setStartDate] = useState('2025-01-01');
  const [endDate, setEndDate] = useState('2025-09-21');
  const [initialCapital, setInitialCapital] = useState('10000');
  const [isRunning, setIsRunning] = useState(false);

  const handleStartBacktest = () => {
    setIsRunning(true);
    // Mock backtest execution
    setTimeout(() => {
      setIsRunning(false);
    }, 3000);
  };

  const handleStopBacktest = () => {
    setIsRunning(false);
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      {/* Header */}
      <Typography variant="h4" gutterBottom sx={{ color: '#00ff88', fontWeight: 'bold' }}>
        Strategy Backtesting
      </Typography>

      {/* Configuration Panel */}
      <Paper sx={{ p: 3, mb: 4, background: '#1a1d3a' }}>
        <Typography variant="h6" gutterBottom>
          Backtest Configuration
        </Typography>
        
        <Grid container spacing={3}>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth>
              <InputLabel>Strategy</InputLabel>
              <Select
                value={strategy}
                label="Strategy"
                onChange={(e) => setStrategy(e.target.value)}
              >
                <MenuItem value="SMA Crossover">SMA Crossover</MenuItem>
                <MenuItem value="RSI Mean Reversion">RSI Mean Reversion</MenuItem>
                <MenuItem value="MACD Signals">MACD Signals</MenuItem>
                <MenuItem value="Bollinger Bands">Bollinger Bands</MenuItem>
                <MenuItem value="AI Pattern Recognition">AI Pattern Recognition</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          
          <Grid item xs={12} md={2}>
            <TextField
              fullWidth
              label="Symbol"
              value={symbol}
              onChange={(e) => setSymbol(e.target.value)}
            />
          </Grid>
          
          <Grid item xs={12} md={2}>
            <TextField
              fullWidth
              label="Start Date"
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          
          <Grid item xs={12} md={2}>
            <TextField
              fullWidth
              label="End Date"
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          
          <Grid item xs={12} md={2}>
            <TextField
              fullWidth
              label="Initial Capital"
              value={initialCapital}
              onChange={(e) => setInitialCapital(e.target.value)}
              InputProps={{ startAdornment: '$' }}
            />
          </Grid>
          
          <Grid item xs={12} md={1}>
            {!isRunning ? (
              <Button
                fullWidth
                variant="contained"
                onClick={handleStartBacktest}
                startIcon={<PlayArrow />}
                sx={{ 
                  background: 'linear-gradient(45deg, #00ff88 30%, #00cc6a 90%)',
                  color: 'black',
                  fontWeight: 'bold',
                  height: '56px'
                }}
              >
                Run
              </Button>
            ) : (
              <Button
                fullWidth
                variant="contained"
                onClick={handleStopBacktest}
                startIcon={<Stop />}
                sx={{ 
                  background: 'linear-gradient(45deg, #ff4081 30%, #e91e63 90%)',
                  height: '56px'
                }}
              >
                Stop
              </Button>
            )}
          </Grid>
        </Grid>
      </Paper>

      {/* Results Section */}
      <Grid container spacing={3}>
        {/* Performance Metrics */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              Performance Metrics
            </Typography>
            
            {[
              { label: 'Total Return', value: '42.00%', color: '#00ff88' },
              { label: 'Annual Return', value: '15.67%', color: '#00ff88' },
              { label: 'Max Drawdown', value: '-8.20%', color: '#ff4081' },
              { label: 'Sharpe Ratio', value: '1.85', color: '#4facfe' },
              { label: 'Win Rate', value: '68.5%', color: '#ffd700' },
              { label: 'Profit Factor', value: '2.34', color: '#00ff88' },
              { label: 'Total Trades', value: '147', color: '#fff' },
              { label: 'Avg Trade', value: '$287', color: '#00ff88' },
            ].map((metric, index) => (
              <Box key={index} sx={{ mb: 2, p: 2, border: '1px solid #333', borderRadius: 1 }}>
                <Box display="flex" justifyContent="space-between" alignItems="center">
                  <Typography variant="body1">{metric.label}</Typography>
                  <Typography variant="h6" sx={{ color: metric.color }}>
                    {metric.value}
                  </Typography>
                </Box>
              </Box>
            ))}
          </Paper>
        </Grid>

        {/* Equity Curve */}
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              Equity Curve
            </Typography>
            <ResponsiveContainer width="100%" height={400}>
              <AreaChart data={mockEquityCurve}>
                <defs>
                  <linearGradient id="colorEquity" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00ff88" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#00ff88" stopOpacity={0.1}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                <XAxis dataKey="date" stroke="#666" />
                <YAxis stroke="#666" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#2a2d4a', 
                    border: '1px solid #00ff88',
                    borderRadius: '8px'
                  }} 
                />
                <Area 
                  type="monotone" 
                  dataKey="value" 
                  stroke="#00ff88" 
                  fillOpacity={1} 
                  fill="url(#colorEquity)"
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Trade History */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              Trade History
            </Typography>
            
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Date</TableCell>
                    <TableCell>Symbol</TableCell>
                    <TableCell>Type</TableCell>
                    <TableCell>Entry Price</TableCell>
                    <TableCell>Exit Price</TableCell>
                    <TableCell>P&L</TableCell>
                    <TableCell>Status</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {mockTrades.map((trade) => (
                    <TableRow key={trade.id}>
                      <TableCell>{trade.date}</TableCell>
                      <TableCell>
                        <Chip 
                          label={trade.symbol} 
                          size="small" 
                          color="primary"
                        />
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={trade.type} 
                          size="small" 
                          color={trade.type === 'Buy' ? 'success' : 'error'}
                        />
                      </TableCell>
                      <TableCell>${trade.entry}</TableCell>
                      <TableCell>${trade.exit}</TableCell>
                      <TableCell sx={{ color: trade.pnl > 0 ? '#00ff88' : '#ff4081' }}>
                        ${trade.pnl > 0 ? '+' : ''}{trade.pnl}
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={trade.pnl > 0 ? 'Profit' : 'Loss'} 
                          size="small" 
                          color={trade.pnl > 0 ? 'success' : 'error'}
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Grid>

        {/* Strategy Details */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              Strategy Details
            </Typography>
            
            <Card sx={{ mb: 2, background: '#2a2d4a' }}>
              <CardContent>
                <Typography variant="h6" color="primary">
                  SMA Crossover Strategy
                </Typography>
                <Typography variant="body2" color="textSecondary" paragraph>
                  This strategy uses two Simple Moving Averages (SMA) to generate buy and sell signals.
                </Typography>
                
                <Box>
                  <Typography variant="body2"><strong>Parameters:</strong></Typography>
                  <Typography variant="body2">• Fast SMA: 20 periods</Typography>
                  <Typography variant="body2">• Slow SMA: 50 periods</Typography>
                  <Typography variant="body2">• Stop Loss: 2%</Typography>
                  <Typography variant="body2">• Take Profit: 5%</Typography>
                </Box>
              </CardContent>
            </Card>
            
            <Card sx={{ background: '#2a2d4a' }}>
              <CardContent>
                <Typography variant="h6" color="secondary">
                  Risk Management
                </Typography>
                <Typography variant="body2" color="textSecondary" paragraph>
                  Position sizing and risk controls applied during backtesting.
                </Typography>
                
                <Box>
                  <Typography variant="body2"><strong>Rules:</strong></Typography>
                  <Typography variant="body2">• Max position size: 10% of capital</Typography>
                  <Typography variant="body2">• Max daily loss: 5%</Typography>
                  <Typography variant="body2">• Max concurrent positions: 5</Typography>
                  <Typography variant="body2">• Commission: $0.01 per share</Typography>
                </Box>
              </CardContent>
            </Card>
          </Paper>
        </Grid>

        {/* Monthly Returns */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              Monthly Returns
            </Typography>
            
            <Grid container spacing={1}>
              {[
                'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
              ].map((month, index) => {
                const returns = [5.0, -2.0, 6.5, 2.1, 8.0, -2.4, 13.5, -3.8, 10.1, 0, 0, 0];
                const value = returns[index];
                return (
                  <Grid item xs={3} key={month}>
                    <Box
                      sx={{
                        p: 2,
                        textAlign: 'center',
                        border: '1px solid #333',
                        borderRadius: 1,
                        background: value > 0 ? 'rgba(0, 255, 136, 0.1)' : 
                                   value < 0 ? 'rgba(255, 64, 129, 0.1)' : 'transparent'
                      }}
                    >
                      <Typography variant="body2" color="textSecondary">
                        {month}
                      </Typography>
                      <Typography 
                        variant="body1" 
                        sx={{ 
                          color: value > 0 ? '#00ff88' : 
                                 value < 0 ? '#ff4081' : '#666',
                          fontWeight: 'bold'
                        }}
                      >
                        {value !== 0 ? `${value > 0 ? '+' : ''}${value.toFixed(1)}%` : '-'}
                      </Typography>
                    </Box>
                  </Grid>
                );
              })}
            </Grid>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default Backtesting;