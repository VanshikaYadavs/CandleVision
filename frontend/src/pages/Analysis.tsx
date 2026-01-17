import React, { useState, useEffect } from 'react';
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
  Chip,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import { Analytics, TrendingUp, Warning } from '@mui/icons-material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { marketDataAPI, analysisAPI } from '../services/api';
import { connectWebSocket, disconnectWebSocket } from '../services/websocket';
import { MarketDataPoint } from '../types';

// Mock data for technical indicators
const mockRSIData = [
  { time: '9:00', rsi: 65.2 },
  { time: '10:00', rsi: 72.1 },
  { time: '11:00', rsi: 58.9 },
  { time: '12:00', rsi: 81.3 },
  { time: '13:00', rsi: 45.7 },
  { time: '14:00', rsi: 38.2 },
  { time: '15:00', rsi: 52.8 },
];

const mockMACDData = [
  { time: '9:00', macd: 1.2, signal: 0.8, histogram: 0.4 },
  { time: '10:00', macd: 1.5, signal: 1.1, histogram: 0.4 },
  { time: '11:00', macd: 0.9, signal: 1.2, histogram: -0.3 },
  { time: '12:00', macd: 2.1, signal: 1.5, histogram: 0.6 },
  { time: '13:00', macd: 0.5, signal: 1.8, histogram: -1.3 },
  { time: '14:00', macd: -0.2, signal: 1.1, histogram: -1.3 },
  { time: '15:00', macd: 0.8, signal: 0.6, histogram: 0.2 },
];

const Analysis: React.FC = () => {
  const [symbol, setSymbol] = useState('AAPL');
  const [timeframe, setTimeframe] = useState('1d');
  const [indicators, setIndicators] = useState(['RSI', 'MACD', 'Bollinger Bands']);
  const [marketData, setMarketData] = useState<MarketDataPoint[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchMarketData = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await marketDataAPI.fetchMarketData({ symbol, timeframe });
      setMarketData(response.data);
    } catch (err) {
      setError('Failed to fetch market data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMarketData();
  }, [symbol, timeframe]);

  useEffect(() => {
    connectWebSocket();
    return () => disconnectWebSocket();
  }, []);

  const handleAnalyze = async () => {
    setLoading(true);
    setError('');
    try {
      // Call analyzePatterns API with required fields
      const patternAnalysisResult = await analysisAPI.analyzePatterns({ 
        symbol, 
        timeframe, 
        use_cnn: true, 
        use_lstm: true, 
        confidence_threshold: 0.8 
      });
      console.log('Pattern Analysis Result:', patternAnalysisResult);

      // Call calculateIndicators API with required fields
      const indicatorsResult = await analysisAPI.calculateIndicators({ 
        symbol, 
        timeframe, 
        indicators: ['RSI', 'MACD'] 
      });
      console.log('Indicators Result:', indicatorsResult);

      // Update state or display results as needed
      setIndicators(Object.keys(indicatorsResult.other_indicators));
    } catch (err) {
      setError('Failed to analyze patterns or calculate indicators.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      {loading && <Typography>Loading market data...</Typography>}
      {error && <Typography color="error">{error}</Typography>}
      {!loading && !error && (
        <Paper sx={{ p: 3, background: '#1a1d3a' }}>
          <Typography variant="h6" gutterBottom>
            Market Data for {symbol}
          </Typography>
          <ul>
            {marketData.map((point) => (
              <li key={point.datetime}>
                {point.datetime}: Open {point.open}, High {point.high}, Low {point.low}, Close {point.close}, Volume {point.volume}
              </li>
            ))}
          </ul>
        </Paper>
      )}

      {/* Header */}
      <Typography variant="h4" gutterBottom sx={{ color: '#00ff88', fontWeight: 'bold' }}>
        Technical Analysis
      </Typography>

      {/* Controls */}
      <Paper sx={{ p: 3, mb: 4, background: '#1a1d3a' }}>
        <Grid container spacing={3} alignItems="center">
          <Grid item xs={12} md={3}>
            <TextField
              fullWidth
              label="Symbol"
              value={symbol}
              onChange={(e) => setSymbol(e.target.value)}
              variant="outlined"
            />
          </Grid>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth>
              <InputLabel>Timeframe</InputLabel>
              <Select
                value={timeframe}
                label="Timeframe"
                onChange={(e) => setTimeframe(e.target.value)}
              >
                <MenuItem value="1m">1 Minute</MenuItem>
                <MenuItem value="5m">5 Minutes</MenuItem>
                <MenuItem value="15m">15 Minutes</MenuItem>
                <MenuItem value="1h">1 Hour</MenuItem>
                <MenuItem value="1d">1 Day</MenuItem>
                <MenuItem value="1w">1 Week</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <Box>
              <Typography variant="body2" gutterBottom>Selected Indicators:</Typography>
              <Box display="flex" gap={1} flexWrap="wrap">
                {indicators.map((indicator) => (
                  <Chip
                    key={indicator}
                    label={indicator}
                    color="primary"
                    onDelete={() => setIndicators(indicators.filter(i => i !== indicator))}
                  />
                ))}
              </Box>
            </Box>
          </Grid>
          <Grid item xs={12} md={2}>
            <Button
              fullWidth
              variant="contained"
              onClick={handleAnalyze}
              startIcon={<Analytics />}
              sx={{ 
                background: 'linear-gradient(45deg, #00ff88 30%, #00cc6a 90%)',
                color: 'black',
                fontWeight: 'bold'
              }}
            >
              Analyze
            </Button>
          </Grid>
        </Grid>
      </Paper>

      <Grid container spacing={3}>
        {/* RSI Chart */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              RSI (Relative Strength Index)
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={mockRSIData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                <XAxis dataKey="time" stroke="#666" />
                <YAxis domain={[0, 100]} stroke="#666" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#2a2d4a', 
                    border: '1px solid #00ff88',
                    borderRadius: '8px'
                  }} 
                />
                <Line 
                  type="monotone" 
                  dataKey="rsi" 
                  stroke="#ff4081" 
                  strokeWidth={2}
                  dot={{ fill: '#ff4081', strokeWidth: 2, r: 4 }}
                />
                {/* Overbought/Oversold lines */}
                <Line type="monotone" dataKey={() => 70} stroke="#ff6b6b" strokeDasharray="5 5" />
                <Line type="monotone" dataKey={() => 30} stroke="#4ecdc4" strokeDasharray="5 5" />
              </LineChart>
            </ResponsiveContainer>
            <Box mt={2}>
              <Typography variant="body2" color="textSecondary">
                Current RSI: <strong style={{ color: '#ff4081' }}>52.8</strong> (Neutral)
              </Typography>
            </Box>
          </Paper>
        </Grid>

        {/* MACD Chart */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              MACD (Moving Average Convergence Divergence)
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={mockMACDData}>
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
                <Bar dataKey="histogram" fill="#00ff88" />
                <Line type="monotone" dataKey="macd" stroke="#ff4081" strokeWidth={2} />
                <Line type="monotone" dataKey="signal" stroke="#4facfe" strokeWidth={2} />
              </BarChart>
            </ResponsiveContainer>
            <Box mt={2}>
              <Typography variant="body2" color="textSecondary">
                MACD: <strong style={{ color: '#ff4081' }}>0.8</strong> | 
                Signal: <strong style={{ color: '#4facfe' }}>0.6</strong> | 
                Histogram: <strong style={{ color: '#00ff88' }}>0.2</strong>
              </Typography>
            </Box>
          </Paper>
        </Grid>

        {/* Trading Signals */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              AI Trading Signals
            </Typography>
            
            {[
              { 
                type: 'BUY', 
                strength: 'Strong', 
                pattern: 'Bullish Engulfing',
                confidence: 87,
                color: '#00ff88'
              },
              { 
                type: 'HOLD', 
                strength: 'Moderate', 
                pattern: 'Doji Formation',
                confidence: 62,
                color: '#ffd700'
              },
              { 
                type: 'SELL', 
                strength: 'Weak', 
                pattern: 'Bearish Divergence',
                confidence: 34,
                color: '#ff4081'
              },
            ].map((signal, index) => (
              <Card key={index} sx={{ mb: 2, border: `2px solid ${signal.color}` }}>
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between">
                    <Box>
                      <Typography variant="h6" sx={{ color: signal.color }}>
                        {signal.type}
                      </Typography>
                      <Typography variant="body2">
                        {signal.pattern}
                      </Typography>
                      <Typography variant="body2" color="textSecondary">
                        Strength: {signal.strength}
                      </Typography>
                    </Box>
                    <Box textAlign="center">
                      <TrendingUp sx={{ color: signal.color, fontSize: 30 }} />
                      <Typography variant="body2">
                        {signal.confidence}%
                      </Typography>
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            ))}
          </Paper>
        </Grid>

        {/* Pattern Recognition */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              Detected Patterns
            </Typography>
            
            {[
              { name: 'Hammer', probability: 0.89, bullish: true },
              { name: 'Evening Star', probability: 0.76, bullish: false },
              { name: 'Double Bottom', probability: 0.67, bullish: true },
              { name: 'Head & Shoulders', probability: 0.54, bullish: false },
            ].map((pattern, index) => (
              <Box key={index} sx={{ mb: 2, p: 2, border: '1px solid #333', borderRadius: 1 }}>
                <Box display="flex" justifyContent="space-between" alignItems="center">
                  <Box>
                    <Typography variant="body1">{pattern.name}</Typography>
                    <Typography 
                      variant="body2" 
                      color={pattern.bullish ? 'lightgreen' : 'lightcoral'}
                    >
                      {pattern.bullish ? 'Bullish' : 'Bearish'}
                    </Typography>
                  </Box>
                  <Box textAlign="right">
                    <Typography variant="h6">
                      {(pattern.probability * 100).toFixed(0)}%
                    </Typography>
                    {pattern.probability > 0.8 && (
                      <Warning sx={{ color: '#ffd700', fontSize: 20 }} />
                    )}
                  </Box>
                </Box>
              </Box>
            ))}
          </Paper>
        </Grid>

        {/* Market Sentiment */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, background: '#1a1d3a' }}>
            <Typography variant="h6" gutterBottom>
              Market Sentiment
            </Typography>
            
            <Box textAlign="center" mb={3}>
              <Typography variant="h2" sx={{ color: '#00ff88' }}>
                72%
              </Typography>
              <Typography variant="h6" color="textSecondary">
                Bullish Sentiment
              </Typography>
            </Box>

            {[
              { metric: 'Volume', value: 'High', color: '#00ff88' },
              { metric: 'Volatility', value: 'Medium', color: '#ffd700' },
              { metric: 'Trend Strength', value: 'Strong', color: '#00ff88' },
              { metric: 'Support Level', value: '$155.20', color: '#4facfe' },
              { metric: 'Resistance Level', value: '$162.80', color: '#ff4081' },
            ].map((item, index) => (
              <Box key={index} sx={{ mb: 1, p: 1, border: '1px solid #333', borderRadius: 1 }}>
                <Box display="flex" justifyContent="space-between">
                  <Typography variant="body2">{item.metric}</Typography>
                  <Typography variant="body2" sx={{ color: item.color }}>
                    {item.value}
                  </Typography>
                </Box>
              </Box>
            ))}
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default Analysis;