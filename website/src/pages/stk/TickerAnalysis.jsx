import React, { useState, useEffect, useCallback } from 'react';
import { 
  Box, 
  Typography,
  Tabs,
  TabList,
  Tab,
  TabPanel,
  Stack,
  FormControl,
  FormLabel,
  Input,
  IconButton,
  Autocomplete,
  Button,
  Divider,
  Alert,
  Modal,
  ModalDialog,
  ModalClose,
  LinearProgress,
  Tooltip,
  Checkbox,
  Select,
  Option,
  Grid,
  Card
} from '@mui/joy';
import SearchRoundedIcon from '@mui/icons-material/SearchRounded';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';
import MinimizeRoundedIcon from '@mui/icons-material/MinimizeRounded';
import TaskAltIcon from '@mui/icons-material/TaskAlt';
import SettingsIcon from '@mui/icons-material/Settings';
import HelpOutlineIcon from '@mui/icons-material/HelpOutline';
import TickerAnalysisTab from './TickerAnalysisTab';
import FeatureAnalysisTab from './FeatureAnalysisTab';
import ModelTrainingTab from './ModelTrainingTab';
import BacktestTab from './BacktestTab';
import StockPredictionTab from './StockPredictionTab';
import axios from 'axios';
import { io } from 'socket.io-client';

function TickerAnalysis() {
  const [tabValue, setTabValue] = useState(0);

  // 共用的查詢條件狀態
  const [dateRange, setDateRange] = useState({
    startDate: new Date(new Date().setMonth(new Date().getMonth() - 3)).toISOString().split('T')[0],
    endDate: new Date().toISOString().split('T')[0]
  });

  // 股票搜索狀態
  const [searchTicker, setSearchTicker] = useState('');
  const [selectedStock, setSelectedStock] = useState(null);
  const [stockSearchResults, setStockSearchResults] = useState([]);
  const [stockSearchError, setStockSearchError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // 任務狀態
  const [taskModalOpen, setTaskModalOpen] = useState(false);
  const [taskStatus, setTaskStatus] = useState({ status: null, message: '' });
  const [socket, setSocket] = useState(null);
  const [currentTaskId, setCurrentTaskId] = useState(null);
  const [progress, setProgress] = useState(0);
  const [message, setMessage] = useState('');

  // 添加最小化状态
  const [isMinimized, setIsMinimized] = useState(false);

  // 修改均值设置相关状态的初始值
  const [maSettingsOpen, setMaSettingsOpen] = useState(false);
  const [priceMA, setPriceMA] = useState([]);
  const [volumeMA, setVolumeMA] = useState([]);
  const [analysisData, setAnalysisData] = useState(null);

  // 均线类型常量
  const maTypes = [
    { value: 0, label: 'SMA' },
    { value: 1, label: 'EMA' },
    { value: 2, label: 'WMA' },
    { value: 3, label: 'DEMA' },
    { value: 4, label: 'TEMA' },
    { value: 5, label: 'TRIMA' },
    { value: 6, label: 'KAMA' },
    { value: 7, label: 'MAMA' },
    { value: 8, label: 'T3' }
  ];

  // 颜色配置
  const MA_COLORS = [
    '#f5a623', '#4a90e2', '#7ed321', '#9013fe', '#d0021b',
    '#50e3c2', '#f8e71c', '#b8e986', '#bd10e0', '#9b9b9b'
  ];

  const MV_COLORS = [
    '#f5a623', '#4a90e2', '#7ed321', '#9013fe', '#d0021b'
  ];

  // WebSocket 初始化
  useEffect(() => {
    let retryCount = 0;
    const maxRetries = 3;
    const retryDelay = 2000; // 2秒

    const initializeSocket = () => {
      try {
        const SOCKET_URL = process.env.NODE_ENV === 'production' 
          ? 'https://stk.ai-daniel.org'  // 生產環境
          : 'http://localhost:5505';     // 開發環境

        const newSocket = io(SOCKET_URL, {
          path: '/socket.io/',
          transports: ['websocket', 'polling'],
          secure: true,
          rejectUnauthorized: false,
          reconnection: true,
          reconnectionAttempts: 5,
          reconnectionDelay: 2000,
          timeout: 10000,
          withCredentials: true,
          extraHeaders: {
            "Access-Control-Allow-Origin": "https://stk.ai-daniel.org"
          }
        });

        newSocket.on('connect', () => {
          console.log('Socket.IO 連接成功');
          setError(null);
        });

        newSocket.on('connect_error', (error) => {
          console.error('Socket.IO 連接錯誤:', error);
          setError(`連接服務器失敗: ${error.message}`);
          
          retryCount++;
          if (retryCount >= maxRetries) {
            console.log('達到最大重試次數，停止重試');
            setError('無法連接到服務器，請檢查服務器是否運行');
            newSocket.close();
          }
        });

        newSocket.on('task_status_updated', (data) => {
          if (!data) return;
          
          console.log('收到任務狀態更新:', data);
          if (data.task_type === 'stock_analysis') {
            setTaskStatus(prev => ({
              ...prev,
              status: data.status,
              message: data.message || '',
              metadata: data.metadata
            }));
            setProgress(data.progress || 0);
            setMessage(data.message || '');
          }
        });

        setSocket(newSocket);

        return () => {
          if (newSocket) {
            console.log('清理 Socket.IO 連接');
            newSocket.removeAllListeners();
            newSocket.close();
          }
        };
      } catch (error) {
        console.error('初始化 Socket.IO 時發生錯誤:', error);
        setError(`初始化連接失敗: ${error.message}`);
      }
    };

    initializeSocket();
  }, []);

  // 監控任務狀態變化
  useEffect(() => {
    console.log('任務狀態變化:', { currentTaskId, taskStatus });
  }, [currentTaskId, taskStatus]);

  // 搜索股票
  const handleStockSearch = async (value) => {
    try {
      setSearchTicker(value);
      
      if (!value) {
        setStockSearchResults([]);
        setSelectedStock(null);
        setStockSearchError(null);
        return;
      }

      setStockSearchError(null);
      setLoading(true);

      const response = await axios.get(`http://localhost:5505/api/stock/search`, {
        params: { keyword: value }
      });

      if (response.data && response.data.data) {
        const stocks = response.data.data;

        if (Array.isArray(stocks)) {
          setStockSearchResults(stocks);

          if (stocks.length === 0) {
            setStockSearchError('找不到符合的股票');
          } else {
            setStockSearchError(null);
            if (stocks.length === 1) {
              setSelectedStock(stocks[0]);
            }
          }
        } else {
          setStockSearchError('返回的數據格式不正確');
        }
      } else {
        setStockSearchError('無效的響應格式');
      }
    } catch (error) {
      console.error('股票搜索錯誤:', error);
      setStockSearchError('搜索過程中發生錯誤');
      setStockSearchResults([]);
      setSelectedStock(null);
    } finally {
      setLoading(false);
    }
  };

  // 使用防抖處理搜索
  const debounce = (func, wait) => {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  };

  const debouncedSearch = React.useCallback(
    debounce((value) => handleStockSearch(value), 300),
    []
  );

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  // 获取MA/MV配置
  const fetchMAConfigs = useCallback(async () => {
    try {
      const response = await axios.get('http://localhost:5505/api/analyze/moving-avg-config');
      if (response.data.status === 'success') {
        const configs = response.data.data;
        
        // 初始化所有MA配置（10组）
        const initialMaConfigs = Array.from({ length: 10 }, (_, i) => ({
          group_idx: i + 1,
          period: 0,
          activate: 0
        }));
        
        // 初始化所有MV配置（5组）
        const initialMvConfigs = Array.from({ length: 5 }, (_, i) => ({
          group_idx: i + 1,
          period: 0,
          activate: 0
        }));
        
        // 更新MA配置
        configs
          .filter(config => config.mav_type === 'MA')
          .forEach(config => {
            const index = config.group_idx - 1;
            if (index >= 0 && index < 10) {
              initialMaConfigs[index] = {
                group_idx: config.group_idx,
                period: config.period,
                activate: config.activate
              };
            }
          });
          
        // 更新MV配置
        configs
          .filter(config => config.mav_type === 'MV')
          .forEach(config => {
            const index = config.group_idx - 1;
            if (index >= 0 && index < 5) {
              initialMvConfigs[index] = {
                group_idx: config.group_idx,
                period: config.period,
                activate: config.activate
              };
            }
          });
          
        // 更新状态
        setPriceMA(initialMaConfigs);
        setVolumeMA(initialMvConfigs);
      }
    } catch (error) {
      console.error('获取均线配置失败:', error);
    }
  }, []);

  // 只在组件初始化时获取配置
  useEffect(() => {
    fetchMAConfigs();
  }, [fetchMAConfigs]);

  // 处理查询
  const handleQuery = async () => {
    try {
      setLoading(true);
      setError(null);

      if (!selectedStock) {
        setError('请先选择股票');
        return;
      }

      // 获取分析数据
      const response = await axios.get('http://localhost:5505/api/analyze/results', {
        params: {
          ticker: selectedStock.ticker,
          start_date: dateRange.startDate,
          end_date: dateRange.endDate
        }
      });

      if (response.data.status === 'success') {
        setAnalysisData(response.data.data);
      }
      
    } catch (error) {
      console.error('查询错误:', error);
      setError(error.message || '查询过程中发生错误');
    } finally {
      setLoading(false);
    }
  };

  // 處理開始分析
  const handleStartAnalysis = async () => {
    try {
      if (!socket?.connected) {
        setError('未連接到服務器，請稍後再試');
        return;
      }

      setError(null);
      setProgress(0);
      setTaskStatus({ 
        status: 'initializing',
        message: '正在創建分析任務...'
      });
      setMessage('正在創建分析任務...');
      setTaskModalOpen(true);

      const response = await axios.post('http://localhost:5505/api/tasks/create', {
        task_type: 'stock_analysis',
        parameters: {}
      });

      if (response.data.status === 'success') {
        const taskId = response.data.data.id;  // 使用返回的任務ID
        console.log('任務創建成功，ID:', taskId);
        setCurrentTaskId(taskId);
        setTaskStatus({ 
          status: 'running', 
          message: '分析任務已創建，正在執行...'
        });

        // 訂閱任務狀態更新
        socket.emit('subscribe_task', { task_id: taskId });
      } else {
        throw new Error(response.data.message || '創建任務失敗');
      }
    } catch (error) {
      console.error('啟動分析失敗:', error);
      setError(error.message || '啟動分析時發生錯誤');
      setTaskStatus({ status: 'error', message: error.message });
      setTaskModalOpen(false);
    }
  };

  // 中止分析
  const handleStopTask = async () => {
    try {
      console.log('當前任務狀態:', { currentTaskId, taskStatus });
      
      if (!currentTaskId) {
        setError('請先啟動分析任務');
        return;
      }

      setTaskStatus({ status: 'stopping', message: '正在中止分析任務...' });
      setMessage('正在中止分析任務...');

      // 通过WebSocket發送中止信號
      if (socket?.connected) {
        console.log('發送WebSocket中止信號');
        socket.emit('stop_task', { task_id: currentTaskId });
      }

      const response = await axios.post('http://localhost:5505/api/tasks/stop', {
        task_id: currentTaskId
      });

      console.log('中止請求響應:', response.data);

      if (response.data.status === 'success') {
        setTaskStatus({ status: 'stopped', message: '任務已中止' });
        setMessage('分析任務已中止');
      } else {
        throw new Error(response.data.message || '中止任務失敗');
      }
    } catch (error) {
      console.error('中止分析失敗:', error);
      console.error('錯誤詳情:', error.response?.data || error.message);
      setError(error.response?.data?.message || error.message || '中止分析時發生錯誤');
      setTaskStatus(prev => ({ 
        ...prev, 
        status: 'error', 
        message: error.response?.data?.message || error.message 
      }));
    }
  };

  // 处理最小化和恢复
  const handleMinimize = () => {
    setIsMinimized(true);
  };

  const handleRestore = () => {
    setIsMinimized(false);
  };

  // 处理保存设置
  const handleSaveMASettings = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      // 构建更新请求
      const updateRequests = [
        ...priceMA.map(ma => ({
          url: `http://localhost:5505/api/analyze/moving-avg-config/${ma.group_idx}`,
          data: {
            mav_type: 'MA',
            group_idx: ma.group_idx,
            period: ma.period,
            matype: ma.maType,
            activate: ma.activate ? 1 : 0
          }
        })),
        ...volumeMA.map(mv => ({
          url: `http://localhost:5505/api/analyze/moving-avg-config/${mv.group_idx + 10}`,
          data: {
            mav_type: 'MV',
            group_idx: mv.group_idx,
            period: mv.period,
            matype: mv.maType,
            activate: mv.activate ? 1 : 0
          }
        }))
      ];

      // 执行所有更新请求
      await Promise.all(
        updateRequests.map(req => axios.put(req.url, req.data))
      );

      setMaSettingsOpen(false);
      // 保存后重新获取配置
      await fetchMAConfigs();
    } catch (error) {
      console.error('保存均线配置失败:', error);
      setError('保存均线配置失败: ' + (error.response?.data?.message || error.message));
    } finally {
      setLoading(false);
    }
  }, [priceMA, volumeMA, fetchMAConfigs]);

  // 处理MA设置更改
  const handleMAChange = useCallback((index, field, value, type = 'price') => {
    const setter = type === 'price' ? setPriceMA : setVolumeMA;
    setter(prev => prev.map((item, i) => 
      i === index ? { ...item, [field]: value } : item
    ));
  }, []);

  // 处理打开设置窗口
  const handleMASettingsOpen = () => {
    setMaSettingsOpen(true);
  };

  // 渲染MA数据
  const renderMAData = () => {
    if (!analysisData) return null;

    return (
      <Box>
        <Typography level="h6" sx={{ mb: 1 }}>價格均線</Typography>
        <Grid container spacing={1}>
          {priceMA
            .filter(ma => ma.activate)
            .map(ma => {
              const maKey = `MA${ma.period}`;
              const maSlopeKey = `MA${ma.period}s`;
              return (
                <Grid key={ma.group_idx} xs={6}>
                  <Card variant="outlined" sx={{ p: 1 }}>
                    <Stack direction="row" spacing={1} alignItems="center">
                      <Typography level="body2" sx={{ minWidth: 20 }}>
                        {ma.group_idx}
                      </Typography>
                      <Typography level="body2" sx={{ minWidth: 40 }}>
                        MA{ma.period}:
                      </Typography>
                      <Typography level="body2">
                        {analysisData[maKey]?.toFixed(2) || '-'}
                      </Typography>
                      <Typography level="body2" sx={{ minWidth: 40 }}>
                        斜率:
                      </Typography>
                      <Typography level="body2">
                        {analysisData[maSlopeKey]?.toFixed(4) || '-'}
                      </Typography>
                    </Stack>
                  </Card>
                </Grid>
              );
            })}
        </Grid>
      </Box>
    );
  };

  // 渲染MV数据
  const renderMVData = () => {
    if (!analysisData) return null;

    return (
      <Box>
        <Typography level="h6" sx={{ mb: 1 }}>成交量均線</Typography>
        <Grid container spacing={1}>
          {volumeMA
            .filter(mv => mv.activate)
            .map(mv => {
              const mvKey = `MV${mv.period}`;
              const mvSlopeKey = `MV${mv.period}s`;
              return (
                <Grid key={mv.group_idx} xs={6}>
                  <Card variant="outlined" sx={{ p: 1 }}>
                    <Stack direction="row" spacing={1} alignItems="center">
                      <Typography level="body2" sx={{ minWidth: 20 }}>
                        {mv.group_idx}
                      </Typography>
                      <Typography level="body2" sx={{ minWidth: 40 }}>
                        MV{mv.period}:
                      </Typography>
                      <Typography level="body2">
                        {analysisData[mvKey]?.toFixed(0) || '-'}
                      </Typography>
                      <Typography level="body2" sx={{ minWidth: 40 }}>
                        斜率:
                      </Typography>
                      <Typography level="body2">
                        {analysisData[mvSlopeKey]?.toFixed(4) || '-'}
                      </Typography>
                    </Stack>
                  </Card>
                </Grid>
              );
            })}
        </Grid>
      </Box>
    );
  };

  return (
    <Box 
      sx={{ 
        width: '100%',
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        p: 2
      }}
    >
      {/* 查詢條件區域 */}
      <Stack 
        direction="row" 
        spacing={2} 
        sx={{ mb: 1 }}
        alignItems="flex-end"
      >
        <FormControl sx={{ minWidth: 200 }}>
          <FormLabel>股票代號/名稱</FormLabel>
          <Autocomplete
            placeholder="輸入股票代號或名稱"
            value={selectedStock}
            onChange={(event, newValue) => {
              setSelectedStock(newValue);
              if (newValue) {
                setStockSearchError(null);
                setError(null);
              }
            }}
            options={stockSearchResults}
            getOptionLabel={(option) => {
              if (typeof option === 'string') return option;
              if (option?.ticker && option?.name) {
                return `${option.ticker} - ${option.name}`;
              }
              return '';
            }}
            isOptionEqualToValue={(option, value) => {
              if (!option || !value) return false;
              return option.ticker === value.ticker;
            }}
            renderOption={(props, option) => (
              <li {...props}>
                {option.ticker} - {option.name}
              </li>
            )}
            onInputChange={(event, value) => {
              debouncedSearch(value);
            }}
            loading={loading}
            freeSolo
            sx={{ width: 300 }}
          />
        </FormControl>

        {stockSearchError && !selectedStock && (
          <Alert 
            color="warning" 
            size="sm"
            sx={{ 
              minWidth: 200,
              maxWidth: 300,
              ml: 2
            }}
          >
            {stockSearchError}
          </Alert>
        )}

        <FormControl>
          <FormLabel>開始日期</FormLabel>
          <Input
            type="date"
            value={dateRange.startDate}
            onChange={(e) => setDateRange(prev => ({ ...prev, startDate: e.target.value }))}
          />
        </FormControl>

        <FormControl>
          <FormLabel>結束日期</FormLabel>
          <Input
            type="date"
            value={dateRange.endDate}
            onChange={(e) => setDateRange(prev => ({ ...prev, endDate: e.target.value }))}
          />
        </FormControl>

        <Button
          variant="solid"
          color="primary"
          startDecorator={<SearchRoundedIcon />}
          onClick={handleQuery}
          loading={loading}
          disabled={!selectedStock}
        >
          查詢
        </Button>

        <Button
          variant="solid"
          color="success"
          startDecorator={<RefreshRoundedIcon />}
          onClick={handleStartAnalysis}
        >
          開始分析
        </Button>

        <Button
          variant="outlined"
          color="neutral"
          startDecorator={<SettingsIcon />}
          onClick={handleMASettingsOpen}
        >
          均線設置
        </Button>
      </Stack>

      {/* 錯誤提示 */}
      {error && (
        <Alert color="danger" sx={{ mb: 0 }}>
          {error}
        </Alert>
      )}

      <Divider sx={{ my: 0 }} />
      
      {/* Tabs 區域 */}
      <Box sx={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        <Tabs 
          value={tabValue} 
          onChange={handleTabChange}
          variant="soft"
          sx={{ 
            '--Tabs-gap': '0.5rem',
          }}
        >
          <TabList>
            <Tab>Ticker分析</Tab>
            <Tab>特征值分析</Tab>
            <Tab>模型訓練</Tab>
            <Tab>資料回測</Tab>
            <Tab>股票預測</Tab>
          </TabList>
          
          <Box sx={{ flex: 1, mt: 0 }}>
            <TabPanel value={0}>
              <TickerAnalysisTab 
                selectedStock={selectedStock}
                dateRange={dateRange}
                analysisData={analysisData}
                renderMAData={renderMAData}
                renderMVData={renderMVData}
              />
            </TabPanel>
            
            <TabPanel value={1}>
              <Typography>這是特征值分析頁面</Typography>
            </TabPanel>
            
            <TabPanel value={2}>
              <Typography>這是模型訓練頁面</Typography>
            </TabPanel>
            
            <TabPanel value={3}>
              <Typography>這是資料回測頁面</Typography>
            </TabPanel>
            
            <TabPanel value={4}>
              <Typography>這是股票預測頁面</Typography>
            </TabPanel>
          </Box>
        </Tabs>
      </Box>

      {/* 任務狀態視窗 */}
      <Modal
        open={taskModalOpen && !isMinimized}
        onClose={() => {
          if (taskStatus?.status === 'completed' || taskStatus?.status === 'error') {
            setTaskModalOpen(false);
          }
        }}
      >
        <ModalDialog
          variant="outlined"
          sx={{
            minWidth: 400,
            maxWidth: 500,
            borderRadius: 'md',
            p: 3,
            boxShadow: 'lg',
          }}
        >
          <ModalClose 
            disabled={taskStatus?.status !== 'completed' && taskStatus?.status !== 'error'}
          />
          <Typography level="h5" sx={{ mb: 2 }}>分析任務狀態</Typography>
          
          <Stack spacing={2}>
            <Typography level="body1">{message}</Typography>
            
            <LinearProgress 
              determinate 
              value={progress} 
              sx={{ my: 1 }}
            />
            
            {taskStatus?.metadata && (
              <Stack spacing={1}>
                <Typography level="body2">
                  處理進度: {taskStatus.metadata.processed_stocks} / {taskStatus.metadata.total_stocks} 支股票
                </Typography>
                {taskStatus.metadata.current_stock && (
                  <Typography level="body2">
                    當前處理: {taskStatus.metadata.current_stock}
                  </Typography>
                )}
                {taskStatus.metadata.error_count > 0 && (
                  <Typography level="body2" color="danger">
                    錯誤數量: {taskStatus.metadata.error_count}
                  </Typography>
                )}
              </Stack>
            )}

            {/* 任務控制按鈕 */}
            <Stack direction="row" spacing={2} sx={{ mt: 2 }}>
              <Button 
                color="danger" 
                variant="soft" 
                onClick={handleStopTask}
                disabled={!currentTaskId || taskStatus?.status !== 'running'}
                sx={{
                  '&.Mui-disabled': {
                    opacity: 0.6,
                    pointerEvents: 'none',
                  }
                }}
              >
                {taskStatus?.status === 'stopping' ? '正在中止...' : 
                 taskStatus?.status === 'stopped' ? '已中止' : '中止任務'}
              </Button>
              
              {/* 背景執行按鈕 */}
              <Button
                color="neutral"
                variant="soft"
                startDecorator={<MinimizeRoundedIcon />}
                onClick={handleMinimize}
                sx={{
                  ml: 'auto'
                }}
              >
                背景執行
              </Button>

            </Stack>
          </Stack>
        </ModalDialog>
      </Modal>
      
      {/* 浮動任务图标 */}
      {isMinimized && taskModalOpen && (
        <Box
          sx={{
            position: 'fixed',
            right: '20px',
            bottom: '20px',
            zIndex: 9999,
          }}
        >
          <Tooltip title="點擊恢復任務視窗" placement="left">
            <IconButton
              onClick={handleRestore}
              size="lg"
              variant="solid"
              color={
                taskStatus?.status === 'error' ? 'danger' :
                taskStatus?.status === 'completed' ? 'success' :
                taskStatus?.status === 'stopped' ? 'warning' : 'primary'
              }
              sx={{
                borderRadius: '50%',
                width: '60px',
                height: '60px',
                boxShadow: 'md',
                animation: taskStatus?.status === 'running' ? 'pulse 1.5s infinite' : 'none',
                '@keyframes pulse': {
                  '0%': { boxShadow: '0 0 0 0 rgba(0, 0, 255, 0.4)' },
                  '70%': { boxShadow: '0 0 0 10px rgba(0, 0, 255, 0)' },
                  '100%': { boxShadow: '0 0 0 0 rgba(0, 0, 255, 0)' }
                }
              }}
            >
              <TaskAltIcon />
            </IconButton>
          </Tooltip>
          <Typography
            level="body4"
            sx={{
              position: 'absolute',
              bottom: '-20px',
              left: '50%',
              transform: 'translateX(-50%)',
              whiteSpace: 'nowrap',
              bgcolor: 'background.surface',
              px: 1,
              borderRadius: 'sm',
              boxShadow: 'sm'
            }}
          >
            {progress.toFixed(0)}% {taskStatus?.status === 'running' ? '運行中' : 
              taskStatus?.status === 'completed' ? '已完成' : 
              taskStatus?.status === 'error' ? '錯誤' : 
              taskStatus?.status === 'stopped' ? '已停止' : '處理中'}
          </Typography>
        </Box>
      )}

      {/* 均值设置Modal */}
      <Modal
        open={maSettingsOpen}
        onClose={() => !loading && setMaSettingsOpen(false)}
      >
        <ModalDialog
          variant="outlined"
          sx={{
            minWidth: 400,
            maxWidth: 800,
            borderRadius: 'lg',
            p: 3,
            boxShadow: 'lg'
          }}
        >
          <ModalClose disabled={loading} />
          <Typography level="h4" sx={{ mb: 2 }}>均線設置</Typography>
          
          {error && (
            <Alert 
              color="danger" 
              sx={{ mb: 2 }}
              endDecorator={
                <Button size="sm" variant="soft" color="danger" onClick={() => setError(null)}>
                  關閉
                </Button>
              }
            >
              {error}
            </Alert>
          )}
          
          <Stack spacing={3}>
            {/* 价格均线设置 */}
            <Box>
              <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between" sx={{ mb: 1 }}>
                <Typography level="h6">價格均線</Typography>
                <Tooltip 
                  title={
                    <Box sx={{ p: 1 }}>
                      <Typography level="body2" sx={{ mb: 1 }}>移動平均類型：</Typography>
                      <Stack spacing={0.5}>
                        <Typography level="body3">1. SMA (Simple Moving Average) - 简单移动平均线</Typography>
                        <Typography level="body3">2. EMA (Exponential Moving Average) - 指数移动平均线</Typography>
                        <Typography level="body3">3. WMA (Weighted Moving Average) - 加权移动平均线</Typography>
                        <Typography level="body3">4. DEMA (Double Exponential Moving Average) - 双指数移动平均线</Typography>
                        <Typography level="body3">5. TEMA (Triple Exponential Moving Average) - 三指数移动平均线</Typography>
                        <Typography level="body3">6. TRIMA (Triangular Moving Average) - 三角移动平均线</Typography>
                        <Typography level="body3">7. KAMA (Kaufman Adaptive Moving Average) - 考夫曼自适应移动平均线</Typography>
                        <Typography level="body3">8. MAMA (MESA Adaptive Moving Average) - MESA自适应移动平均线</Typography>
                        <Typography level="body3">9. T3 (Triple Exponential Moving Average T3) - T3三重指数移动平均线</Typography>
                      </Stack>
                    </Box>
                  }
                  placement="right"
                  arrow
                >
                  <IconButton size="sm" variant="plain" color="neutral">
                    <HelpOutlineIcon />
                  </IconButton>
                </Tooltip>
              </Stack>
              <Grid container spacing={1}>
                {priceMA.map((ma, index) => (
                  <Grid key={index} xs={6}>
                    <Card variant="outlined" sx={{ p: 1 }}>
                      <Stack direction="row" spacing={1} alignItems="center">
                        {/* 编号 */}
                        <Typography level="body2" sx={{ minWidth: 20 }}>
                          {ma.group_idx}
                        </Typography>
                        
                        {/* 启用状态 */}
                        <Checkbox
                          checked={ma.activate}
                          onChange={(e) => handleMAChange(index, 'activate', e.target.checked, 'price')}
                          disabled={loading}
                          size="sm"
                        />
                        
                        {/* 颜色 */}
                        <Box
                          sx={{
                            width: 16,
                            height: 16,
                            bgcolor: MA_COLORS[index],
                            borderRadius: '4px'
                          }}
                        />
                        
                        {/* 周期设置 */}
                        <Typography level="body2" sx={{ minWidth: 30 }}>週期:</Typography>
                        <Input
                          value={ma.period}
                          onChange={(e) => handleMAChange(index, 'period', parseInt(e.target.value) || 0, 'price')}
                          size="sm"
                          sx={{ width: 50 }}
                          disabled={loading}
                        />
                        
                        {/* 均线类型 */}
                        <Typography level="body2" sx={{ minWidth: 30 }}>類型:</Typography>
                        <Select
                          value={ma.maType}
                          onChange={(e, newValue) => handleMAChange(index, 'maType', newValue, 'price')}
                          size="sm"
                          disabled={loading}
                          sx={{ width: 100 }}
                        >
                          {maTypes.map((type) => (
                            <Option key={type.value} value={type.value}>
                              {type.label}
                            </Option>
                          ))}
                        </Select>
                      </Stack>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Box>

            <Divider />

            {/* 成交量均线设置 */}
            <Box>
              <Typography level="h6" sx={{ mb: 1 }}>成交量均線</Typography>
              <Grid container spacing={1}>
                {volumeMA.map((mv, index) => (
                  <Grid key={index} xs={6}>
                    <Card variant="outlined" sx={{ p: 1 }}>
                      <Stack direction="row" spacing={1} alignItems="center">
                        {/* 编号 */}
                        <Typography level="body2" sx={{ minWidth: 20 }}>
                          {mv.group_idx}
                        </Typography>
                        
                        {/* 启用状态 */}
                        <Checkbox
                          checked={mv.activate}
                          onChange={(e) => handleMAChange(index, 'activate', e.target.checked, 'volume')}
                          disabled={loading}
                          size="sm"
                        />
                        
                        {/* 颜色 */}
                        <Box
                          sx={{
                            width: 16,
                            height: 16,
                            bgcolor: MV_COLORS[index],
                            borderRadius: '4px'
                          }}
                        />
                        
                        {/* 周期设置 */}
                        <Typography level="body2" sx={{ minWidth: 30 }}>週期:</Typography>
                        <Input
                          value={mv.period}
                          onChange={(e) => handleMAChange(index, 'period', parseInt(e.target.value) || 0, 'volume')}
                          size="sm"
                          sx={{ width: 50 }}
                          disabled={loading}
                        />
                        
                        {/* 均线类型 */}
                        <Typography level="body2" sx={{ minWidth: 30 }}>類型:</Typography>
                        <Select
                          value={mv.maType}
                          onChange={(e, newValue) => handleMAChange(index, 'maType', newValue, 'volume')}
                          size="sm"
                          disabled={loading}
                          sx={{ width: 100 }}
                        >
                          {maTypes.map((type) => (
                            <Option key={type.value} value={type.value}>
                              {type.label}
                            </Option>
                          ))}
                        </Select>
                      </Stack>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Box>

            <Stack direction="row" spacing={2} justifyContent="flex-end" sx={{ mt: 2 }}>
              <Button
                variant="soft"
                color="neutral"
                onClick={() => setMaSettingsOpen(false)}
                disabled={loading}
              >
                取消
              </Button>
              <Button
                variant="solid"
                color="primary"
                onClick={handleSaveMASettings}
                loading={loading}
              >
                確定
              </Button>
            </Stack>
          </Stack>
        </ModalDialog>
      </Modal>
    </Box>
  );
}

export default TickerAnalysis;