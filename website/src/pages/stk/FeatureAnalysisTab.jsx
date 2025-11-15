import React, { useState } from 'react';
import { 
  Box, 
  TextField, 
  Button, 
  Grid, 
  Paper,
  Typography,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow
} from '@mui/material';
import { DatePicker } from '@mui/x-date-pickers/DatePicker';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';
import zhLocale from 'date-fns/locale/zh-TW';

function FeatureAnalysisTab() {
  const [ticker, setTicker] = useState('');
  const [startDate, setStartDate] = useState(null);
  const [endDate, setEndDate] = useState(null);
  const [loading, setLoading] = useState(false);
  const [featureData, setFeatureData] = useState(null);

  const handleAnalyze = async () => {
    if (!ticker) {
      alert('請輸入股票代碼');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`http://localhost:5505/api/analysis/${ticker}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      if (data.status === 'success') {
        setFeatureData(data.data);
      } else {
        alert(data.message || '分析失敗');
      }
    } catch (error) {
      console.error('分析錯誤:', error);
      alert('分析過程中發生錯誤: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box>
      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={3} alignItems="center">
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth
              label="股票代碼"
              value={ticker}
              onChange={(e) => setTicker(e.target.value)}
            />
          </Grid>
          <Grid item xs={12} sm={4}>
            <LocalizationProvider dateAdapter={AdapterDateFns} adapterLocale={zhLocale}>
              <DatePicker
                label="開始日期"
                value={startDate}
                onChange={setStartDate}
                renderInput={(params) => <TextField {...params} fullWidth />}
              />
            </LocalizationProvider>
          </Grid>
          <Grid item xs={12} sm={4}>
            <Button
              fullWidth
              variant="contained"
              onClick={handleAnalyze}
              disabled={loading}
            >
              {loading ? <CircularProgress size={24} /> : '分析特征值'}
            </Button>
          </Grid>
        </Grid>
      </Paper>

      {featureData && (
        <Paper sx={{ p: 3 }}>
          <Typography variant="h6" gutterBottom>
            特征值分析結果
          </Typography>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>日期</TableCell>
                  <TableCell>開盤價</TableCell>
                  <TableCell>最高價</TableCell>
                  <TableCell>最低價</TableCell>
                  <TableCell>收盤價</TableCell>
                  <TableCell>成交量</TableCell>
                  <TableCell>MA1</TableCell>
                  <TableCell>MA1斜率</TableCell>
                  <TableCell>RSI</TableCell>
                  <TableCell>MACD</TableCell>
                  <TableCell>量價模式</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {featureData.map((row, index) => (
                  <TableRow key={index}>
                    <TableCell>{row.date}</TableCell>
                    <TableCell>{row.open}</TableCell>
                    <TableCell>{row.high}</TableCell>
                    <TableCell>{row.low}</TableCell>
                    <TableCell>{row.close}</TableCell>
                    <TableCell>{row.volume}</TableCell>
                    <TableCell>{row.ma1}</TableCell>
                    <TableCell>{row.ma1_slope}</TableCell>
                    <TableCell>{row.rsi}</TableCell>
                    <TableCell>{row.macd}</TableCell>
                    <TableCell>{row.vp_pattern}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Paper>
      )}
    </Box>
  );
}

export default FeatureAnalysisTab; 