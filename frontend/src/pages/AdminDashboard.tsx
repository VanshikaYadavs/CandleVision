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
import { adminAPI } from '../services/api';

const AdminDashboard: React.FC = () => {
  const [users, setUsers] = useState([]);
  const [systemStats, setSystemStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchAdminData = async () => {
      setLoading(true);
      setError('');
      try {
        const usersData = await adminAPI.getAllUsers();
        const statsData = await adminAPI.getSystemStats();

        setUsers(usersData);
        setSystemStats(statsData);
      } catch (err) {
        setError('Failed to fetch admin data.');
      } finally {
        setLoading(false);
      }
    };

    fetchAdminData();
  }, []);

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" gutterBottom>
        Admin Dashboard
      </Typography>

      {loading && <CircularProgress />}
      {error && <Typography color="error">{error}</Typography>}

      {!loading && !error && (
        <>
          <Paper sx={{ mb: 4, p: 2 }}>
            <Typography variant="h6">System Statistics</Typography>
            <Typography>Total Users: {systemStats?.total_users}</Typography>
            <Typography>Active Users: {systemStats?.active_users}</Typography>
            <Typography>Server Uptime: {systemStats?.server_uptime}</Typography>
          </Paper>

          <Paper sx={{ mb: 4, p: 2 }}>
            <Typography variant="h6">User Management</Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>ID</TableCell>
                    <TableCell>Email</TableCell>
                    <TableCell>Role</TableCell>
                    <TableCell>Registration Date</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {users.map((user: any, index: number) => (
                    <TableRow key={index}>
                      <TableCell>{user.id}</TableCell>
                      <TableCell>{user.email}</TableCell>
                      <TableCell>{user.role}</TableCell>
                      <TableCell>{user.registration_date}</TableCell>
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

export default AdminDashboard;