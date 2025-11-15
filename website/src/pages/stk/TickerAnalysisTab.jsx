import React, { useState, useEffect } from 'react';
import { 
  Box, 
  Typography,
  Button,
  Stack,
  Alert,
  LinearProgress,
  Modal,
  ModalDialog,
  ModalClose,
  Table,
  Sheet,
  FormControl,
  FormLabel,
  Autocomplete,
} from '@mui/joy';
import { io } from 'socket.io-client';
import axios from 'axios';
import RefreshRoundedIcon from '@mui/icons-material/RefreshRounded';

function TickerAnalysisTab({ selectedStock, dateRange }) {
  // 分析結果狀態
  const [analysisResults, setAnalysisResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // 任務狀態
  const [taskModalOpen, setTaskModalOpen] = useState(false);
  const [taskStatus, setTaskStatus] = useState(null);
  const [socket, setSocket] = useState(null);
  const [currentTaskId, setCurrentTaskId] = useState(null);
  const [progress, setProgress] = useState(0);
  const [message, setMessage] = useState('');

  // 添加MA/MV配置状态
  const [maConfigs, setMaConfigs] = useState([]);
  const [mvConfigs, setMvConfigs] = useState([]);

  // 获取MA/MV配置
  useEffect(() => {
    const fetchMAConfigs = async () => {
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
          setMaConfigs(initialMaConfigs);
          setMvConfigs(initialMvConfigs);
          
          // 存储到localStorage
          localStorage.setItem('maConfigs', JSON.stringify(initialMaConfigs));
          localStorage.setItem('mvConfigs', JSON.stringify(initialMvConfigs));
        }
      } catch (error) {
        console.error('获取均线配置失败:', error);
        // 如果API调用失败，尝试从localStorage获取
        const savedMaConfigs = localStorage.getItem('maConfigs');
        const savedMvConfigs = localStorage.getItem('mvConfigs');
        
        if (savedMaConfigs) {
          setMaConfigs(JSON.parse(savedMaConfigs));
        }
        if (savedMvConfigs) {
          setMvConfigs(JSON.parse(savedMvConfigs));
        }
      }
    };

    fetchMAConfigs();
  }, []);

  // WebSocket 初始化
  useEffect(() => {
    const newSocket = io('http://localhost:5505', {
      transports: ['polling'],
      reconnection: true,
      reconnectionAttempts: 5,
      reconnectionDelay: 1000,
      timeout: 5000,
      forceNew: true
    });

    newSocket.on('connect', () => {
      console.log('WebSocket 連接成功');
      setError(null);
    });

    newSocket.on('connect_error', (error) => {
      console.error('WebSocket 連接錯誤:', error);
      setError(`WebSocket 連接失敗: ${error.message}`);
    });

    newSocket.on('task_status_updated', (data) => {
      if (data.task_type === 'stock_analysis') {
        setTaskStatus(data);
        setProgress(data.progress || 0);
        setMessage(data.message || '');

        if (data.status === 'completed') {
          handleSearch();
        } else if (data.status === 'error') {
          setError(data.message);
        }
      }
    });

    setSocket(newSocket);

    return () => {
      if (newSocket) {
        newSocket.disconnect();
      }
    };
  }, []);

  // 查詢分析結果
  const handleSearch = async () => {
    try {
      if (!selectedStock) {
        setError('請先選擇股票');
        return;
      }

      setLoading(true);
      setError(null);

      const response = await axios.get('http://localhost:5505/api/analyze/results', {
        params: {
          ticker: selectedStock.ticker,
          start_date: dateRange.startDate,
          end_date: dateRange.endDate
        }
      });

      if (response.data.status === 'success') {
        setAnalysisResults(response.data.data);
      } else {
        throw new Error(response.data.message || '查詢失敗');
      }
    } catch (error) {
      console.error('查詢錯誤:', error);
      setError(error.message || '查詢過程中發生錯誤');
    } finally {
      setLoading(false);
    }
  };

  // 當選中的股票或日期範圍變更時，自動查詢
  useEffect(() => {
    if (selectedStock) {
      handleSearch();
    }
  }, [selectedStock, dateRange]);

  // 開始分析
  const handleStartAnalysis = async () => {
    try {
      if (!selectedStock) {
        setError('請先選擇股票');
        return;
      }

      setError(null);
      setProgress(0);
      setMessage('正在創建分析任務...');
      setTaskModalOpen(true);

      const response = await axios.post('http://localhost:5505/api/tasks/create', {
        task_type: 'stock_analysis',
        parameters: {
          ticker: selectedStock.ticker,
          start_date: dateRange.startDate
        }
      });

      if (response.data.status === 'success') {
        setCurrentTaskId(response.data.data.task_id);
        setMessage('分析任務已創建，正在執行...');
      } else {
        throw new Error(response.data.message || '創建任務失敗');
      }
    } catch (error) {
      console.error('啟動分析失敗:', error);
      setError(error.message || '啟動分析時發生錯誤');
    }
  };

  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* 已移除工具欄、錯誤提示、載入提示等上方信息行 */}

      {/* 直接顯示數據表格 */}
      {selectedStock ? (
        <Sheet 
          variant="outlined" 
          sx={{ 
            height: '78vh',
            minHeight: 400,
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden',
            borderRadius: 'sm',
          }}
        >
          <Box 
            sx={{
              flex: 1,
              overflow: 'auto',
              position: 'relative',
              scrollbarWidth: 'thin', // Firefox支持
              scrollbarColor: 'var(--joy-palette-neutral-400) var(--joy-palette-neutral-100)', // Firefox
              '&::-webkit-scrollbar': {
                width: '8px',
                height: '8px'
              },
              '&::-webkit-scrollbar-track': {
                background: 'var(--joy-palette-neutral-100)'
              },
              '&::-webkit-scrollbar-thumb': {
                backgroundColor: 'var(--joy-palette-neutral-400)',
                borderRadius: '4px'
              }
            }}
          >
            <Table 
              stickyHeader
              sx={{
                minWidth: 'max-content',
                '& tr > *:first-child': {
                  position: 'sticky',
                  left: 0,
                  zIndex: 3,
                  background: 'var(--TableCell-headBackground)',
                  boxShadow: '1px 0 0 0 var(--joy-palette-divider)',
                },
                '& thead tr > *:first-child': {
                  zIndex: 4,
                  top: 0,
                },
                '& tbody tr > *:first-child': {
                  zIndex: 2,
                },
                '& th:not(:first-child)': {
                  textAlign: 'right'
                },
                '& td:not(:first-child)': {
                  textAlign: 'right'
                }
              }}
            >
              <thead>
                <tr>
                  <th style={{ width: 100, left: 0, top: 0 }}>日期</th>
                  <th style={{ width: 100 }}>開盤價</th>
                  <th style={{ width: 100 }}>最高價</th>
                  <th style={{ width: 100 }}>最低價</th>
                  <th style={{ width: 100 }}>收盤價</th>
                  <th style={{ width: 120 }}>成交量-K</th>
                  
                  {/* 動態MA欄位 */}
                  {maConfigs.map(config => 
                    config.activate === 1 && (
                      <React.Fragment key={`ma${config.group_idx}`}>
                        <th style={{ width: 100 }}>MA{config.group_idx}</th>
                        <th style={{ width: 100 }}>MA{config.group_idx}斜率%</th>
                      </React.Fragment>
                    )
                  )}
                  
                  {/* 動態MV欄位 */}
                  {mvConfigs.map(config => 
                    config.activate === 1 && (
                      <React.Fragment key={`mv${config.group_idx}`}>
                        <th style={{ width: 100 }}>MV{config.group_idx}-張</th>
                        <th style={{ width: 100 }}>MV{config.group_idx}斜率%</th>
                      </React.Fragment>
                    )
                  )}
                  
                  <th style={{ width: 100 }}>RSI</th>
                  <th style={{ width: 100 }}>MACD</th>
                  <th style={{ width: 100 }}>MACD訊號</th>
                  <th style={{ width: 100 }}>MACD柱狀</th>
                  <th style={{ width: 100 }}>K值</th>
                  <th style={{ width: 100 }}>D值</th>
                  <th style={{ width: 100 }}>J值</th>
                  <th style={{ width: 100 }}>ATR</th>
                  <th style={{ width: 100 }}>ATR變化</th>
                  <th style={{ width: 100 }}>布林上軌</th>
                  <th style={{ width: 100 }}>布林中軌</th>
                  <th style={{ width: 100 }}>布林下軌</th>
                  <th style={{ width: 100 }}>布林寬度</th>
                  <th style={{ width: 100 }}>威廉指標</th>
                  <th style={{ width: 100 }}>CCI</th>
                  <th style={{ width: 100 }}>ROC</th>
                  <th style={{ width: 100 }}>PPO</th>
                  <th style={{ width: 100 }}>動量</th>
                  <th style={{ width: 100 }}>高低點比率</th>
                  <th style={{ width: 100 }}>跳空缺口</th>
                  <th style={{ width: 100 }}>缺口百分比</th>
                  <th style={{ width: 100 }}>量能集中度</th>
                  <th style={{ width: 100 }}>量能力度-K</th>
                  <th style={{ width: 100 }}>量能力度均線-K</th>
                  <th style={{ width: 100 }}>ADX</th>
                  <th style={{ width: 100 }}>趨勢強度</th>
                  <th style={{ width: 100 }}>均線偏離度</th>
                  <th style={{ width: 100 }}>5日RSI</th>
                  <th style={{ width: 100 }}>14日RSI</th>
                  <th style={{ width: 100 }}>RSI背離</th>
                  <th style={{ width: 100 }}>吞沒形態</th>
                  <th style={{ width: 100 }}>錘子線</th>
                  <th style={{ width: 100 }}>流星線</th>
                  <th style={{ width: 100 }}>K線實體長度</th>
                  <th style={{ width: 100 }}>上影線比例</th>
                  <th style={{ width: 100 }}>下影線比例</th>
                  <th style={{ width: 100 }}>三日突破模式</th>
                  <th style={{ width: 100 }}>頭頭高/低模式</th>
                  <th style={{ width: 100 }}>量價配合模式</th>
                  <th style={{ width: 100 }}>最近高點1</th>
                  <th style={{ width: 100 }}>最近高點2</th>
                  <th style={{ width: 100 }}>最近低點1</th>
                  <th style={{ width: 100 }}>最近低點2</th>
                  <th style={{ width: 100 }}>距離高低點週期</th>
                  <th style={{ width: 100 }}>OBV-K</th>
                  <th style={{ width: 100 }}>標準化OBV</th>
                </tr>
              </thead>
              <tbody>
                {analysisResults.map((result, index) => (
                  <tr key={index}>
                    <td>{new Date(result.date).toLocaleDateString()}</td>
                    <td>{result.open?.toFixed(2)}</td>
                    <td>{result.high?.toFixed(2)}</td>
                    <td>{result.low?.toFixed(2)}</td>
                    <td>{result.close?.toFixed(2)}</td>
                    <td>{Math.round((result.volume || 0) / 1000).toLocaleString()}</td>
                    
                    {/* 動態MA數據 */}
                    {maConfigs.map(config => 
                      config.activate === 1 && (
                        <React.Fragment key={`ma${config.group_idx}_data`}>
                          <td>{result[`ma${config.group_idx}`]?.toFixed(2)}</td>
                          <td>
                            <Typography 
                              sx={{ 
                                color: (result[`ma${config.group_idx}_slope`] || 0) < 0 ? 'danger.main' : 'inherit',
                                textAlign: 'right'
                              }}
                            >
                              {((result[`ma${config.group_idx}_slope`] || 0) * 100).toFixed(2)}%
                            </Typography>
                          </td>
                        </React.Fragment>
                      )
                    )}
                    
                    {/* 動態MV數據 */}
                    {mvConfigs.map(config => 
                      config.activate === 1 && (
                        <React.Fragment key={`mv${config.group_idx}_data`}>
                          <td>{Math.round((result[`mv${config.group_idx}`] || 0) / 1000).toLocaleString()}</td>
                          <td>
                            <Typography 
                              sx={{ 
                                color: (result[`mv${config.group_idx}_slope`] || 0) < 0 ? 'danger.main' : 'inherit',
                                textAlign: 'right'
                              }}
                            >
                              {((result[`mv${config.group_idx}_slope`] || 0) * 100).toFixed(2)}%
                            </Typography>
                          </td>
                        </React.Fragment>
                      )
                    )}
                    
                    <td>{result.rsi?.toFixed(2)}</td>
                    <td>{result.macd?.toFixed(2)}</td>
                    <td>{result.macd_signal?.toFixed(2)}</td>
                    <td>{result.macd_hist?.toFixed(2)}</td>
                    <td>{result.k?.toFixed(2)}</td>
                    <td>{result.d?.toFixed(2)}</td>
                    <td>{result.j?.toFixed(2)}</td>
                    <td>{result.atr?.toFixed(2)}</td>
                    <td>{result.atr_change?.toFixed(2)}</td>
                    <td>{result.bb_upper?.toFixed(2)}</td>
                    <td>{result.bb_middle?.toFixed(2)}</td>
                    <td>{result.bb_lower?.toFixed(2)}</td>
                    <td>{result.bb_width?.toFixed(2)}</td>
                    <td>{result.williams_r?.toFixed(2)}</td>
                    <td>{result.cci?.toFixed(2)}</td>
                    <td>{result.roc?.toFixed(2)}</td>
                    <td>{result.ppo?.toFixed(2)}</td>
                    <td>{result.momentum?.toFixed(2)}</td>
                    <td>{result.hl_ratio?.toFixed(2)}</td>
                    <td>{result.gap?.toFixed(2)}</td>
                    <td>{result.gap_percent?.toFixed(2)}</td>
                    <td>{result.volume_concentration?.toFixed(2)}</td>
                    <td>{Math.round((result.volume_force || 0) / 1000).toLocaleString()}</td>
                    <td>{Math.round((result.volume_force_ma || 0) / 1000).toLocaleString()}</td>
                    <td>{result.adx?.toFixed(2)}</td>
                    <td>{result.trend_strength?.toFixed(2)}</td>
                    <td>{result.ma_divergence?.toFixed(2)}</td>
                    <td>{result.rsi_5?.toFixed(2)}</td>
                    <td>{result.rsi_14?.toFixed(2)}</td>
                    <td>{result.rsi_divergence?.toFixed(2)}</td>
                    <td>{result.cdl_engulfing}</td>
                    <td>{result.cdl_hammer}</td>
                    <td>{result.cdl_shooting_star}</td>
                    <td>{result.k_length?.toFixed(2)}</td>
                    <td>{result.k_upper?.toFixed(2)}</td>
                    <td>{result.k_lower?.toFixed(2)}</td>
                    <td>{result.d3_pattern}</td>
                    <td>{result.td_pattern}</td>
                    <td>{result.vp_pattern}</td>
                    <td>{result.last_high1?.toFixed(2)}</td>
                    <td>{result.last_high2?.toFixed(2)}</td>
                    <td>{result.last_low1?.toFixed(2)}</td>
                    <td>{result.last_low2?.toFixed(2)}</td>
                    <td>{result.bar_qty}</td>
                    <td>{Math.round((result.obv || 0) / 1000).toLocaleString()}</td>
                    <td>{result.obv_norm?.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </Box>
        </Sheet>
      ) : (
        <Box 
          sx={{ 
            flex: 1, 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'center',
            bgcolor: 'background.surface',
            borderRadius: 'sm',
            border: '1px solid',
            borderColor: 'divider',
          }}
        >
          <Typography level="body1" color="neutral">
            請在上方選擇股票以查看分析結果
          </Typography>
        </Box>
      )}

      {/* 任務狀態彈窗 */}
      <Modal
        open={taskModalOpen}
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
            p: 2,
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
          </Stack>
        </ModalDialog>
      </Modal>
    </Box>
  );
}

export default TickerAnalysisTab; 