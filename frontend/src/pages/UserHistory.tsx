import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  CircularProgress,
} from '@mui/material';
import { analysisAPI, marketDataAPI, backtestAPI } from '../services/api';

const UserHistory: React.FC = () => {
  const [marketDataHistory, setMarketDataHistory] = useState([]);
  const [analysisHistory, setAnalysisHistory] = useState([]);
  const [backtestHistory, setBacktestHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchHistory = async () => {
      setLoading(true);
      setError('');
      try {
        const marketData = await marketDataAPI.getMarketDataHistory();
        const analysisData = await analysisAPI.getAnalysisHistory();
        const backtestData = await backtestAPI.getBacktestHistory();

        setMarketDataHistory(marketData);
        setAnalysisHistory(analysisData);
        setBacktestHistory(backtestData);
      } catch (err) {
        setError('Failed to fetch user history.');
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, []);

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" gutterBottom>
        User History
      </Typography>

      {loading && <CircularProgress />}
      {error && <Typography color="error">{error}</Typography>}

      {!loading && !error && (
        <>
          <Paper sx={{ mb: 4, p: 2 }}>
            <Typography variant="h6">Market Data History</Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Date</TableCell>
                    <TableCell>Symbol</TableCell>
                    <TableCell>Timeframe</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {marketDataHistory.map((data: any, index: number) => (
                    <TableRow key={index}>
                      <TableCell>{data.date}</TableCell>
                      <TableCell>{data.symbol}</TableCell>
                      <TableCell>{data.timeframe}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>

          <Paper sx={{ mb: 4, p: 2 }}>
            <Typography variant="h6">Analysis History</Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Date</TableCell>
                    <TableCell>Patterns Detected</TableCell>
                    <TableCell>Confidence</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {analysisHistory.map((data: any, index: number) => (
                    <TableRow key={index}>
                      <TableCell>{data.date}</TableCell>
                      <TableCell>{data.patterns}</TableCell>
                      <TableCell>{data.confidence}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>

          <Paper sx={{ mb: 4, p: 2 }}>
            <Typography variant="h6">Backtest History</Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Date</TableCell>
                    <TableCell>Strategy</TableCell>
                    <TableCell>Performance</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {backtestHistory.map((data: any, index: number) => (
                    <TableRow key={index}>
                      <TableCell>{data.date}</TableCell>
                      <TableCell>{data.strategy}</TableCell>
                      <TableCell>{data.performance}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </>
      )}
    </Container>
  );
};

export default UserHistory;