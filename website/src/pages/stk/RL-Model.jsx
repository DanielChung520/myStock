import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Progress, Button, Tabs, Table, message, Spin, Modal, Tag, Space } from 'antd';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { PlayCircleOutlined, PauseCircleOutlined, ReloadOutlined, StopOutlined } from '@ant-design/icons';
import axios from 'axios';
import { io } from 'socket.io-client';
import RLEnv from './RL-Env';
import RLModelTxnTab from './RL-ModelTxnTab';
import RLModelEvalueTab from './RL-ModelEvalueTab';
import RLEnvConfig from './RL-EnvConfig';

const { TabPane } = Tabs;

// 定义API基础URL
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

// 定义常量
const HEADER_HEIGHT = 48; // header 高度
const PAGE_PADDING = 10; // 页面内边距
const CARD_GAP = 2; // 卡片之间的间距

// 自定义 Hook 用于获取窗口高度
const useWindowHeight = () => {
  const [windowHeight, setWindowHeight] = useState(window.innerHeight);

  useEffect(() => {
    const handleResize = () => {
      setWindowHeight(window.innerHeight);
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return windowHeight;
};

const RLModel = () => {
  const windowHeight = useWindowHeight();
  // 計算可用內容區域的高度（減去header高度、頁面padding和底部padding）
  const availableHeight = windowHeight - HEADER_HEIGHT - (PAGE_PADDING * 2) - 20; // 添加底部padding
  // 計算訓練控制卡片的高度（假設固定高度）
  const controlCardHeight = 140;
  // 計算訓練結果卡片的高度（減去控制卡片高度和間距）
  const resultCardHeight = availableHeight - controlCardHeight - CARD_GAP;
  // 計算圖表高度（為結果卡片內容區域的60%，且不小於300px）
  const chartHeight = Math.max(300, (resultCardHeight - 120) * 0.6); // 120px 為tabs和padding的估計高度

  const [loading, setLoading] = useState(false);
  const [taskId, setTaskId] = useState(null);
  const [envSettingsVisible, setEnvSettingsVisible] = useState(false);
  const [trainingStatus, setTrainingStatus] = useState({
    isTraining: false,
    currentEpisode: 0,
    totalEpisodes: 0,
    currentReward: 0,
    averageReward: 0,
    explorationRate: 0,
    progress: 0,
    message: '等待開始...',
    initialized: false,
    preparing_data: false,
    data_ready: false,
    model_initialized: false,
    episode_completed: false,
    stage: null
  });
  const [performanceMetrics, setPerformanceMetrics] = useState({
    totalReturn: 0,
    sharpeRatio: 0,
    maxDrawdown: 0,
    winRate: 0,
  });
  const [rewardData, setRewardData] = useState([]);
  const [equityData, setEquityData] = useState([]);
  const [trades, setTrades] = useState([]);
  const [socket, setSocket] = useState(null);
  const [txnTabKey, setTxnTabKey] = useState('1');

  // 添加交易记录刷新引用
  const txnTabRef = React.useRef(null);

  // 添加模型评估刷新引用
  const evalTabRef = React.useRef(null);

  // 刷新交易记录
  const handleRefreshTxn = (e) => {
    e.stopPropagation(); // 阻止事件冒泡
    if (txnTabRef.current?.fetchTradeHistory) {
      txnTabRef.current.fetchTradeHistory();
      message.success('刷新交易记录');
    }
  };

  // 刷新模型评估
  const handleRefreshEval = (e) => {
    e.stopPropagation(); // 阻止事件冒泡
    if (evalTabRef.current?.refresh) {
      evalTabRef.current.refresh();
      message.success('刷新模型评估数据');
    }
  };

  // 处理标签切换
  const handleTabChange = (activeKey) => {
    setTxnTabKey(activeKey);
    if (activeKey === '1' && txnTabRef.current?.fetchTradeHistory) {
      txnTabRef.current.fetchTradeHistory();
    } else if (activeKey === '2' && evalTabRef.current?.refresh) {
      evalTabRef.current.refresh();
    }
  };

  // 初始化 WebSocket 連接
  useEffect(() => {
    const initializeSocket = () => {
      try {
        console.log('初始化Socket连接, API_BASE_URL:', API_BASE_URL);
        const newSocket = io(API_BASE_URL, {
          transports: ['polling', 'websocket'],
          reconnection: true,
          reconnectionDelay: 2000,
          reconnectionAttempts: 5,
          timeout: 10000,
          forceNew: true
        });

        newSocket.on('connect', () => {
          console.log('Socket.IO 連接成功');
          if (taskId) {
            console.log('訂閱任務:', taskId);
            newSocket.emit('subscribe_task', { task_id: taskId });
          }
        });

        newSocket.on('connect_error', (error) => {
          console.error('Socket.IO 連接錯誤:', error);
          message.error('WebSocket連接錯誤，請檢查網絡');
        });

        // 監聽任務狀態更新
        newSocket.on('task_status_updated', (data) => {
          console.log('收到任務狀態更新:', data);
          handleTaskUpdate(data);
        });

        // 監聽 RL 訓練進度事件
        newSocket.on('rl_training_progress', (data) => {
          console.log('收到 RL 訓練進度:', data);
          if (data.task_id === taskId || data.id === taskId) {
            setTrainingStatus(prev => {
              const newState = {
                ...prev,
                isTraining: true,
                message: data.message || prev.message,
                progress: data.progress || prev.progress,
                currentEpisode: data.metadata?.episode || prev.currentEpisode,
                totalEpisodes: data.metadata?.total_episodes || prev.totalEpisodes,
                currentReward: data.metadata?.total_reward || prev.currentReward,
                explorationRate: data.metadata?.exploration_rate || prev.explorationRate
              };
              console.log('更新RL训练状态:', newState);
              return newState;
            });
          }
        });

        // 更新图表数据
        newSocket.on('rl_training_data', (data) => {
          console.log('收到訓練數據:', data);
          if (data.task_id === taskId || data.id === taskId) {
            if (data.reward_data) {
              setRewardData(prev => [...prev, ...data.reward_data]);
            }
            if (data.equity_data) {
              setEquityData(prev => [...prev, ...data.equity_data]);
            }
            if (data.trades) {
              setTrades(prev => [...prev, ...data.trades]);
            }
            if (data.performance_metrics) {
              setPerformanceMetrics(data.performance_metrics);
            }
          }
        });

        // 監聽 RL 訓練完成事件
        newSocket.on('rl_training_completed', (data) => {
          console.log('收到 RL 訓練完成:', data);
          if (data.task_id === taskId || data.id === taskId) {
            setTrainingStatus(prev => ({
              ...prev,
              isTraining: false,
              message: '訓練完成',
              progress: 100
            }));
            message.success('RL模型訓練已完成！');
          }
        });

        // 監聽 RL 訓練錯誤事件
        newSocket.on('rl_training_error', (data) => {
          console.log('收到 RL 訓練錯誤:', data);
          if (data.task_id === taskId || data.id === taskId) {
            setTrainingStatus(prev => ({
              ...prev,
              isTraining: false,
              message: data.message || '訓練出錯'
            }));
            message.error('RL模型訓練出錯: ' + (data.message || '未知錯誤'));
          }
        });

        // 監聽 RL 訓練停止事件
        newSocket.on('rl_training_stopped', (data) => {
          console.log('收到 RL 訓練停止:', data);
          if (data.task_id === taskId || data.id === taskId) {
            setTrainingStatus(prev => ({
              ...prev,
              isTraining: false,
              message: '訓練已停止',
              progress: 0,
              currentEpisode: 0,
              totalEpisodes: 0,
              currentReward: 0,
              explorationRate: 0
            }));
            message.info('RL模型訓練已停止');
            // 重置任務ID
            setTaskId(null);
          }
        });

        setSocket(newSocket);

        return () => {
          if (newSocket) {
            console.log('清理 Socket 連接');
            newSocket.removeAllListeners();
            newSocket.disconnect();
          }
        };
      } catch (error) {
        console.error('初始化 Socket.IO 時發生錯誤:', error);
        message.error('初始化WebSocket連接失敗: ' + error.message);
      }
    };

    if (taskId) {
      initializeSocket();
    }

    return () => {
      if (socket) {
        console.log('組件卸載，清理 Socket 連接');
        socket.removeAllListeners();
        socket.disconnect();
      }
    };
  }, [taskId]);

  // 開始訓練
  const startTraining = async () => {
    setLoading(true);
    try {
      console.log('開始創建訓練任務...');
      setTrainingStatus(prev => ({
        ...prev,
        message: '正在建立訓練環境...',
        progress: 5
      }));
      
      const response = await axios.post(`${API_BASE_URL}/api/rl_data/start_training`);

      console.log('創建任務響應:', response.data);

      if (response.data.status === 'success') {
        const taskId = response.data.task_id;
        console.log('設置任務ID:', taskId);
        setTaskId(taskId);
        
        // 更新 RL_EnvConfig.json 中的 task 值
        try {
          const configResponse = await axios.post(`${API_BASE_URL}/api/rl/update_config_task`, {
            task_id: taskId
          });
          
          if (configResponse.data.status === 'success') {
            console.log('成功更新 RL_EnvConfig.json 的 task 值');
          } else {
            console.warn('更新 RL_EnvConfig.json 的 task 值失敗:', configResponse.data.message);
          }
        } catch (error) {
          console.error('更新 RL_EnvConfig.json 時發生錯誤:', error);
        }
        
        setTrainingStatus(prev => ({
          ...prev,
          isTraining: true,
          message: '準備開始訓練...',
          progress: 10
        }));
        message.success('成功創建訓練任務');
      } else {
        throw new Error(response.data.message || '創建任務失敗');
      }
    } catch (error) {
      console.error('開始訓練失敗:', error);
      message.error('開始訓練失敗：' + (error.response?.data?.message || error.message));
      setTrainingStatus(prev => ({
        ...prev,
        isTraining: false,
        message: '訓練失敗：' + (error.response?.data?.message || error.message),
        progress: 0
      }));
    } finally {
      setLoading(false);
    }
  };

  // 停止訓練
  const stopTraining = async () => {
    if (!taskId) {
      message.warning('沒有正在執行的任務');
      return;
    }
    
    // 添加確認對話框
    Modal.confirm({
      title: '確認停止訓練',
      content: '確定要停止當前訓練任務嗎？停止後無法繼續進行。',
      okText: '確認停止',
      cancelText: '取消',
      okButtonProps: {
        danger: true
      },
      onOk: async () => {
        setLoading(true);
        try {
          setTrainingStatus(prev => ({
            ...prev,
            message: '正在停止訓練...',
          }));
          
          const response = await axios.post(`${API_BASE_URL}/api/tasks/stop`, {
            task_id: taskId
          });

          console.log('停止任務響應:', response.data);

          if (response.data.status === 'success') {
            message.success('已發送停止信號');
            setTrainingStatus(prev => ({
              ...prev,
              isTraining: false,
              message: '正在停止...'
            }));
          } else {
            throw new Error(response.data.message || '停止訓練失敗');
          }
        } catch (error) {
          console.error('停止訓練失敗:', error);
          message.error('停止訓練失敗：' + (error.response?.data?.message || error.message));
        } finally {
          setLoading(false);
        }
      }
    });
  };

  // 交易記錄表格列定義
  const tradeColumns = [
    {
      title: '日期',
      dataIndex: 'date',
      key: 'date',
    },
    {
      title: '類型',
      dataIndex: 'type',
      key: 'type',
      render: (type) => (
        <span style={{ color: type === 'buy' ? '#52c41a' : '#f5222d' }}>
          {type === 'buy' ? '買入' : '賣出'}
        </span>
      ),
    },
    {
      title: '價格',
      dataIndex: 'price',
      key: 'price',
    },
    {
      title: '數量',
      dataIndex: 'quantity',
      key: 'quantity',
    },
    {
      title: '金額',
      dataIndex: 'amount',
      key: 'amount',
    },
  ];

  const handleTaskUpdate = (data) => {
    if (data.id === taskId) {
      setTrainingStatus(prev => {
        const newState = {
          ...prev,
          isTraining: data.status === 'running',
          message: data.message || prev.message,
          progress: data.progress || prev.progress,
          currentEpisode: data.metadata?.episode || prev.currentEpisode,
          totalEpisodes: data.metadata?.total_episodes || prev.totalEpisodes,
          currentReward: data.metadata?.total_reward || prev.currentReward,
          explorationRate: data.metadata?.exploration_rate || prev.explorationRate,
          stage: data.metadata?.stage || prev.stage
        };
        
        // 处理特殊状态
        if (['stopped', 'error', 'completed'].includes(data.status)) {
          newState.isTraining = false;
          if (data.status === 'stopped') {
            resetTrainingState();
          }
        }
        
        // 更新指标
        if (data.metadata?.metrics) {
          setPerformanceMetrics(data.metadata.metrics);
        }
        
        // 更新图表数据
        if (data.metadata?.stage === 'episode_completed') {
          if (data.metadata.metrics) {
            const { portfolio_value, total_return } = data.metadata.metrics;
            setEquityData(prev => [...prev, {
              date: new Date(),
              value: portfolio_value
            }]);
            setRewardData(prev => [...prev, {
              episode: data.metadata.episode,
              reward: data.metadata.total_reward
            }]);
          }
        }
        
        return newState;
      });
    }
  };

  // 添加重置训练状态的函数
  const resetTrainingState = () => {
    setTrainingStatus({
      isTraining: false,
      message: '训练已停止',
      progress: 0,
      currentEpisode: 0,
      totalEpisodes: 0,
      currentReward: 0,
      explorationRate: 0,
      stage: null
    });
    setTaskId(null);
    setEquityData([]);
    setRewardData([]);
    setPerformanceMetrics(null);
  };

  // 修改训练状态显示组件
  const TrainingStatus = () => {
    const { isTraining, message, progress, currentEpisode, totalEpisodes, currentReward, explorationRate, stage } = trainingStatus;
    
    return (
      <Card title="训练状态" style={{ marginBottom: 16 }}>
        <Row gutter={16} align="middle">
          <Col span={16}>
            <Progress
              percent={Math.round(progress)}
              status={isTraining ? 'active' : 'normal'}
              strokeColor={{
                '0%': '#108ee9',
                '100%': '#87d068',
              }}
            />
            <div style={{ marginTop: 2, color: '#666' }}>
              {message}
              {stage && <Tag color="blue" style={{ marginLeft: 8 }}>{stage}</Tag>}
            </div>
            {isTraining && (
              <div style={{ marginTop: 10 }}>
                <Row gutter={16}>
                  <Col span={8}>
                    <Statistic
                      title="当前回合"
                      value={`${currentEpisode || 0} / ${totalEpisodes || 0}`}
                      valueStyle={{ fontSize: '14px' }}
                    />
                  </Col>
                  <Col span={8}>
                    <Statistic
                      title="当前奖励"
                      value={currentReward ? currentReward.toFixed(2) : '0.00'}
                      valueStyle={{ fontSize: '14px' }}
                    />
                  </Col>
                  <Col span={8}>
                    <Statistic
                      title="探索率"
                      value={explorationRate ? (explorationRate * 100).toFixed(2) : '0.00'}
                      suffix="%"
                      valueStyle={{ fontSize: '14px' }}
                    />
                  </Col>
                </Row>
              </div>
            )}
          </Col>
          <Col span={8}>
            <Space>
              {isTraining ? (
                <Button
                  type="primary"
                  danger
                  icon={<StopOutlined />}
                  onClick={stopTraining}
                >
                  停止训练
                </Button>
              ) : (
                <Button
                  type="primary"
                  icon={<PlayCircleOutlined />}
                  onClick={startTraining}
                  loading={loading}
                >
                  开始训练
                </Button>
              )}
            </Space>
          </Col>
        </Row>
      </Card>
    );
  };

  return (
    <div style={{ padding: '8px' }}>
      <Row gutter={16}>
        <Col span={24}>
          <Card title="訓練控制">
            <Row gutter={16} align="middle">
              <Col span={8}>
                <Row gutter={16}>
                  <Col>
                    <Button
                      type="default"
                      onClick={() => setEnvSettingsVisible(true)}
                    >
                      訓練環境設置
                    </Button>
                  </Col>
                  <Col>
                    {trainingStatus.isTraining ? (
                      <Button
                        type="primary"
                        danger
                        icon={<PauseCircleOutlined />}
                        onClick={stopTraining}
                        loading={loading}
                      >
                        停止訓練
                      </Button>
                    ) : (
                      <Button
                        type="primary"
                        icon={<PlayCircleOutlined />}
                        onClick={startTraining}
                        loading={loading}
                      >
                        開始訓練
                      </Button>
                    )}
                  </Col>
                </Row>
              </Col>
              <Col span={16}>
                <TrainingStatus />
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>

      <Card 
        title="訓練結果" 
        style={{ 
          marginTop: `${CARD_GAP}px`, 
          height: `${resultCardHeight}px`,
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column'
        }}
      >
        <Tabs 
          activeKey={txnTabKey}
          onChange={handleTabChange}
          style={{ 
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden'
          }}
        >
          <TabPane 
            tab={
              <span>
                交易記錄
                {txnTabKey === '1' && (
                  <ReloadOutlined
                    style={{ marginLeft: 8, fontSize: '14px' }}
                    onClick={handleRefreshTxn}
                    spin={loading}
                  />
                )}
              </span>
            }
            key="1"
          >
            <div style={{ height: '100%', padding: '8px', overflow: 'hidden' }}>
              <RLModelTxnTab ref={txnTabRef} />
            </div>
          </TabPane>
          <TabPane 
            tab={
              <span>
                模型評估
                {txnTabKey === '2' && (
                  <ReloadOutlined
                    style={{ marginLeft: 8, fontSize: '14px' }}
                    onClick={handleRefreshEval}
                    spin={loading}
                  />
                )}
              </span>
            }
            key="2"
          >
            <div style={{ height: '100%', padding: '8px', overflow: 'hidden' }}>
              <RLModelEvalueTab ref={evalTabRef} taskId={taskId} />
            </div>
          </TabPane>
          <TabPane tab="資產曲線" key="3">
            <div style={{ height: `${chartHeight}px`, width: '100%', padding: '8px' }}>
              <ResponsiveContainer>
                <LineChart data={equityData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="equity" stroke="#8884d8" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </TabPane>
          <TabPane tab="交易記錄1" key="4">
            <div style={{ height: `${resultCardHeight - 120}px`, padding: '8px', overflow: 'hidden' }}>
              <Table
                columns={tradeColumns}
                dataSource={trades}
                rowKey="id"
                pagination={{ 
                  pageSize: Math.floor((resultCardHeight - 200) / 54),  // 54px 是每行的估算高度
                  size: 'small'
                }}
                scroll={{ 
                  y: resultCardHeight - 200  // 減去表頭、分頁和padding的高度
                }}
                size="small"
              />
            </div>
          </TabPane>
        </Tabs>
      </Card>

      {/* 添加訓練環境設置浮動視窗 */}
      <Modal
        title="訓練環境設置"
        open={envSettingsVisible}
        onCancel={() => setEnvSettingsVisible(false)}
        width={1200}
        footer={null}
        destroyOnClose
      >
        <RLEnvConfig />
      </Modal>
    </div>
  );
};

export default RLModel;
