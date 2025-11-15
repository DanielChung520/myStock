import React, { useState } from 'react';
import { 
  Box, 
  TextField, 
  Button, 
  Grid, 
  Paper,
  Typography,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Slider,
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

function BacktestTab() {
  const [ticker, setTicker] = useState('');
  const [startDate, setStartDate] = useState(null);
  const [endDate, setEndDate] = useState(null);
  const [modelType, setModelType] = useState('xgboost');
  const [initialCapital, setInitialCapital] = useState(1000000);
  const [positionSize, setPositionSize] = useState(50);
  const [loading, setLoading] = useState(false);
  const [backtestResult, setBacktestResult] = useState(null);

  const handleBacktest = async () => {
    if (!ticker) {
      alert('請輸入股票代碼');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('/api/backtest', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ticker,
          start_date: startDate ? startDate.toISOString().split('T')[0] : null,
          end_date: endDate ? endDate.toISOString().split('T')[0] : null,
          model_type: modelType,
          initial_capital: initialCapital,
          position_size: positionSize
        }),
      });

      const data = await response.json();
      if (data.status === 'success') {
        setBacktestResult(data.data);
      } else {
        alert(data.message);
      }
    } catch (error) {
      console.error('回測錯誤:', error);
      alert('回測過程中發生錯誤');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box>
      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={3}>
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
            <LocalizationProvider dateAdapter={AdapterDateFns} adapterLocale={zhLocale}>
              <DatePicker
                label="結束日期"
                value={endDate}
                onChange={setEndDate}
                renderInput={(params) => <TextField {...params} fullWidth />}
              />
            </LocalizationProvider>
          </Grid>
          
          <Grid item xs={12} sm={6}>
            <FormControl fullWidth>
              <InputLabel>模型類型</InputLabel>
              <Select
                value={modelType}
                label="模型類型"
                onChange={(e) => setModelType(e.target.value)}
              >
                <MenuItem value="xgboost">XGBoost</MenuItem>
                <MenuItem value="random_forest">隨機森林</MenuItem>
                <MenuItem value="svm">SVM</MenuItem>
                <MenuItem value="lstm">LSTM</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="初始資金"
              type="number"
              value={initialCapital}
              onChange={(e) => setInitialCapital(Number(e.target.value))}
            />
          </Grid>
          
          <Grid item xs={12}>
            <Typography gutterBottom>倉位大小 (%)</Typography>
            <Slider
              value={positionSize}
              onChange={(e, newValue) => setPositionSize(newValue)}
              valueLabelDisplay="auto"
              min={10}
              max={100}
            />
          </Grid>
          
          <Grid item xs={12}>
            <Button
              fullWidth
              variant="contained"
              onClick={handleBacktest}
              disabled={loading}
            >
              {loading ? <CircularProgress size={24} /> : '開始回測'}
            </Button>
          </Grid>
        </Grid>
      </Paper>

      {backtestResult && (
        <Paper sx={{ p: 3 }}>
          <Typography variant="h6" gutterBottom>
            回測結果
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6}>
              <Typography>總收益率: {backtestResult.total_return}%</Typography>
              <Typography>年化收益率: {backtestResult.annualized_return}%</Typography>
              <Typography>最大回撤: {backtestResult.max_drawdown}%</Typography>
              <Typography>夏普比率: {backtestResult.sharpe_ratio}</Typography>
            </Grid>
            <Grid item xs={12} sm={6}>
              <Typography>勝率: {backtestResult.win_rate}%</Typography>
              <Typography>平均獲利: {backtestResult.avg_profit}%</Typography>
              <Typography>平均虧損: {backtestResult.avg_loss}%</Typography>
              <Typography>交易次數: {backtestResult.trade_count}</Typography>
            </Grid>
          </Grid>
          
          <Typography variant="h6" sx={{ mt: 3, mb: 2 }}>
            交易記錄
          </Typography>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>日期</TableCell>
                  <TableCell>類型</TableCell>
                  <TableCell>價格</TableCell>
                  <TableCell>數量</TableCell>
                  <TableCell>收益</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {backtestResult.trades.map((trade, index) => (
                  <TableRow key={index}>
                    <TableCell>{trade.date}</TableCell>
                    <TableCell>{trade.type}</TableCell>
                    <TableCell>{trade.price}</TableCell>
                    <TableCell>{trade.quantity}</TableCell>
                    <TableCell>{trade.profit}</TableCell>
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

export default BacktestTab; 