import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Progress, Button, Tabs, message, Spin, Modal, Select, Statistic, Alert } from 'antd';
import { PlayCircleOutlined, PauseCircleOutlined, ReloadOutlined } from '@ant-design/icons';
import axios from 'axios';
import { io } from 'socket.io-client';
import FinRLTxnTab from './FinRL-TxnTab';
import FinRLEvalueTab from './FinRL-EvalueTab';
import FinRLModelChartTab from './FinRL-ModelChartTab';

const { TabPane } = Tabs;

// 定義 API 基礎 URL
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

// 自定義 Hook 用於獲取窗口高度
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

const FinRLModel = () => {
  const windowHeight = useWindowHeight();
  const availableHeight = windowHeight - 48 - 20; // 減去 header 高度和 padding
  const controlCardHeight = 140; // 控制卡片高度
  const resultCardHeight = availableHeight - controlCardHeight - 2; // 結果卡片高度

  const [loading, setLoading] = useState(false);
  const [taskId, setTaskId] = useState(null);
  const [trainingStatus, setTrainingStatus] = useState({
    isTraining: false,
    currentEpisode: 0,
    totalEpisodes: 0,
    currentReward: 0,
    averageReward: 0,
    explorationRate: 0,
    progress: 0,
    message: '等待開始...',
  });
  const [socket, setSocket] = useState(null);
  const [activeTabKey, setActiveTabKey] = useState('1');
  const [selectedModel, setSelectedModel] = useState(null);
  const [modelOptions, setModelOptions] = useState([]); // 新增：用於存儲從 API 獲取的模型列表
  const [modelInfo, setModelInfo] = useState(null); // 新增：用於存儲模型信息
  const [industryOptions, setIndustryOptions] = useState([]);
  const [selectedIndustry, setSelectedIndustry] = useState(null);

  // 從 API 獲取模型列表
  useEffect(() => {
    const fetchModelList = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/rl_data/trade_list`);
        console.log("response.data", response.data);
        if (response.data && response.data.model_ids) {
          // 反排序 model_ids
          const models = response.data.model_ids
            .sort((a, b) => b.localeCompare(a))  // 使用 localeCompare 進行字符串比較並反排序
            .map((id) => ({
              value: id,
            }));
          setModelOptions(models);
        } else {
          throw new Error('API 返回的數據格式不正確');
        }
      } catch (error) {
        console.error('獲取模型列表失敗:', error);
        message.error('獲取模型列表失敗：' + error.message);
      }
    };

    fetchModelList();
  }, []);

  // 從 API 獲取產業清單
  useEffect(() => {
    const fetchIndustryList = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/rl_data/portfolio_list`);
        if (response.data.status === 'success' && Array.isArray(response.data.data)) {
          setIndustryOptions(response.data.data.map(name => ({ value: name, label: name })));
        }
      } catch (error) {
        message.error('獲取產業清單失敗: ' + error.message);
      }
    };
    fetchIndustryList();
  }, []);

  // 初始化 WebSocket 連接
  useEffect(() => {
    const initializeSocket = () => {
      try {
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
          message.success('WebSocket 連接成功');
        });

        newSocket.on('connect_error', (error) => {
          console.error('Socket.IO 連接錯誤:', error);
          message.error('WebSocket連接錯誤，請檢查網絡');
        });

        // 監聽訓練進度
        newSocket.on('rl_training_progress', (data) => {
          console.log('收到訓練進度:', data);
          setTrainingStatus(prev => ({
            ...prev,
            isTraining: true,
            currentEpisode: data.metadata?.episode || prev.currentEpisode,
            totalEpisodes: data.metadata?.total_episodes || prev.totalEpisodes,
            currentReward: data.metadata?.total_reward || prev.currentReward,
            explorationRate: data.metadata?.exploration_rate || prev.explorationRate,
            progress: data.progress || prev.progress,
            message: data.message || prev.message
          }));
        });

        // 監聽訓練完成
        newSocket.on('rl_training_completed', (data) => {
          console.log('訓練完成:', data);
          setTrainingStatus(prev => ({
            ...prev,
            isTraining: false,
            progress: 100,
            message: '訓練完成'
          }));
          message.success('訓練完成！');
          // 刷新交易記錄和評估記錄
          if (txnTabRef.current?.fetchTrades) {
            txnTabRef.current.fetchTrades();
          }
          if (evalueTabRef.current?.fetchEvalue) {
            evalueTabRef.current.fetchEvalue();
          }
        });

        // 監聽訓練錯誤
        newSocket.on('rl_training_error', (data) => {
          console.error('訓練錯誤:', data);
          setTrainingStatus(prev => ({
            ...prev,
            isTraining: false,
            message: data.message || '訓練出錯'
          }));
          message.error('訓練出錯: ' + (data.message || '未知錯誤'));
        });

        setSocket(newSocket);

        return () => {
          if (newSocket) {
            newSocket.disconnect();
          }
        };
      } catch (error) {
        console.error('初始化 Socket.IO 時發生錯誤:', error);
        message.error('WebSocket連接失敗: ' + error.message);
      }
    };

    initializeSocket();
  }, []);

  // 檢查訓練狀態
  const checkTrainingStatus = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/rl_data/check_training`);
      if (response.data.status === 'success') {
        const { data } = response.data;
        setTrainingStatus(prev => ({
          ...prev,
          isTraining: data.is_training,
          currentEpisode: data.episode,
          totalEpisodes: data.total_episodes,
          currentReward: data.current_reward,
          explorationRate: data.exploration_rate,
          progress: data.progress,
          message: data.message
        }));
      }
    } catch (error) {
      console.error('檢查訓練狀態失敗:', error);
      message.error('檢查訓練狀態失敗：' + error.message);
    }
  };

  // 組件掛載時檢查訓練狀態
  useEffect(() => {
    checkTrainingStatus();
  }, []);

  // 定期檢查訓練狀態（作為 WebSocket 的備用機制）
  useEffect(() => {
    let statusInterval;
    if (trainingStatus.isTraining) {
      statusInterval = setInterval(checkTrainingStatus, 10000);
    }
    return () => {
      if (statusInterval) {
        clearInterval(statusInterval);
      }
    };
  }, [trainingStatus.isTraining]);

  // 修改開始訓練函數
  const startTraining = async () => {
    if (!selectedIndustry) {
      message.warning('請先選擇產業！');
      return;
    }
    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/api/rl_data/start_training`, {
        portfolio_name: selectedIndustry
      });
      if (response.data.status === 'success') {
        message.success('成功啟動訓練任務');
        setTrainingStatus(prev => ({
          ...prev,
          isTraining: true,
          message: '準備開始訓練...',
          progress: 0
        }));
      } else {
        throw new Error(response.data.message || '啟動訓練失敗');
      }
    } catch (error) {
      console.error('啟動訓練失敗:', error);
      message.error('啟動訓練失敗：' + (error.response?.data?.message || error.message));
    } finally {
      setLoading(false);
    }
  };

  // 停止訓練函數
  const stopTraining = async () => {
    try {
      const response = await axios.post(`${API_BASE_URL}/api/rl_data/stop_training`);
      if (response.data.status === 'success') {
        message.success('成功停止訓練');
        setTrainingStatus(prev => ({
          ...prev,
          isTraining: false,
          message: '訓練已停止',
          progress: 0
        }));
      } else {
        throw new Error(response.data.message || '停止訓練失敗');
      }
    } catch (error) {
      console.error('停止訓練失敗:', error);
      message.error('停止訓練失敗：' + (error.response?.data?.message || error.message));
    }
  };

  // 渲染訓練控制按鈕
  const renderTrainingButton = () => {
    const buttonProps = trainingStatus.isTraining
      ? {
          type: "primary",
          danger: true,
          icon: <PauseCircleOutlined />,
          onClick: stopTraining,
          children: "停止訓練",
          disabled: false
        }
      : {
          type: "primary",
          icon: <PlayCircleOutlined />,
          onClick: startTraining,
          children: "開始訓練",
          disabled: !selectedIndustry // 未選產業時禁用
        };

    return (
      <Button
        {...buttonProps}
        loading={loading}
      />
    );
  };

  // 刷新交易記錄
  const handleRefreshTxn = (e) => {
    e.stopPropagation(); // 阻止事件冒泡
    if (txnTabRef.current?.fetchTrades) {
      txnTabRef.current.fetchTrades();
      message.success('刷新交易記錄');
    }
  };

  // 添加交易记录刷新引用
  const txnTabRef = React.useRef(null);

  // 添加評估記錄刷新引用
  const evalueTabRef = React.useRef(null);

  const fetchModelInfo = async (modelId) => {
    if (!modelId) return;
    try {
      const response = await axios.get(`${API_BASE_URL}/api/rl_data/show_model/${modelId}`);
      if (response.data.status === 'success') {
        setModelInfo(response.data);
      } else {
        setModelInfo(null);
        message.error(response.data.message || '查詢模型結構失敗');
      }
    } catch (error) {
      setModelInfo(null);
      message.error('查詢模型結構失敗: ' + error.message);
    }
  };

  // Select onChange 時查詢
  const handleModelChange = (value) => {
    setSelectedModel(value);
    // 若已在模型圖表分頁，立即查詢
    if (activeTabKey === '3') {
      fetchModelInfo(value);
    }
  };

  // 切換分頁時
  const handleTabChange = (key) => {
    setActiveTabKey(key);
    // 切到模型圖表分頁時查詢
    if (key === '3' && selectedModel) {
      fetchModelInfo(selectedModel);
    }
  };

  return (
    <div style={{ padding: '4px', height: availableHeight, overflow: 'hidden' }}>
      <Row gutter={10}>
        <Col span={24}>
          <Card
            title={
              <Row align="middle" style={{ marginBottom: 0 }}>
                <Col>
                  <Select
                    style={{ width: 180, marginRight: 16 }}
                    placeholder="選擇產業"
                    options={industryOptions}
                    value={selectedIndustry}
                    onChange={setSelectedIndustry}
                    allowClear
                  />
                </Col>
                <Col>
                  {renderTrainingButton()}
                </Col>
                <Col style={{ marginLeft: 30 }}>
                  <Select
                    style={{ width: 300 }}
                    placeholder="選擇模型"
                    options={modelOptions}
                    value={selectedModel}
                    onChange={setSelectedModel}
                    optionFilterProp="value"
                    optionLabelProp="value"
                  />
                  <Button
                    type="text"
                    icon={<ReloadOutlined />}
                    onClick={async () => {
                      try {
                        const response = await axios.get(`${API_BASE_URL}/api/rl_data/trade_list`);
                        if (response.data && response.data.model_ids) {
                          const models = response.data.model_ids
                            .sort((a, b) => b.localeCompare(a))
                            .map((id) => ({
                              value: id,
                            }));
                          setModelOptions(models);
                          message.success('模型列表已更新');
                        } else {
                          throw new Error('API 返回的數據格式不正確');
                        }
                      } catch (error) {
                        console.error('更新模型列表失敗:', error);
                        message.error('更新模型列表失敗：' + error.message);
                      }
                    }}
                    style={{ marginLeft: 8 }}
                  />
                </Col>
                <Col style={{ marginLeft: 30, flex: 1 }}>
                  <Row align="middle" gutter={8}>
                    <Col style={{ width: '600px' }}>
                      <Progress 
                        percent={Math.round(trainingStatus.progress || 0)} 
                        status={trainingStatus.isTraining ? "active" : "normal"}
                        size="small"
                        format={(percent) => {
                          const status = trainingStatus.isTraining ? '訓練中' : '待機中';
                          const episode = trainingStatus.currentEpisode ? `回合: ${trainingStatus.currentEpisode}/${trainingStatus.totalEpisodes}` : '';
                          const reward = trainingStatus.currentReward ? `獎勵: ${trainingStatus.currentReward.toFixed(4)}` : '';
                          const explore = trainingStatus.explorationRate ? `探索率: ${trainingStatus.explorationRate.toFixed(2)}%` : '';
                          const message = trainingStatus.message ? ` | ${trainingStatus.message}` : '';
                          return (
                            <span style={{ fontSize: '12px' }}>
                              {percent}% | {status} {episode} {reward} {explore} {message}
                            </span>
                          );
                        }}
                      />
                    </Col>
                  </Row>
                </Col>
              </Row>
            }
            bodyStyle={{ padding: '4px 12px' }}
          >
          </Card>
        </Col>
      </Row>

      <Row gutter={16} style={{ marginTop: '2px', height: resultCardHeight }}>
        <Col span={24} style={{ height: '100%' }}>
          <Card bodyStyle={{ padding: '8px 16px', height: '100%' }}>
            <Tabs
              activeKey={activeTabKey}
              onChange={handleTabChange}
              size="small"
              tabBarStyle={{ marginBottom: '8px' }}
              style={{ height: '100%' }}
              tabBarExtraContent={
                activeTabKey === '1' ? (
                  <Button
                    type="text"
                    icon={<ReloadOutlined />}
                    onClick={handleRefreshTxn}
                  />
                ) : activeTabKey === '2' ? (
                  <Button
                    type="text"
                    icon={<ReloadOutlined />}
                    onClick={() => {
                      if (evalueTabRef.current?.fetchEvalue) {
                        evalueTabRef.current.fetchEvalue();
                        message.success('刷新評估記錄');
                      }
                    }}
                  />
                ) : null
              }
            >
              <TabPane 
                tab={
                  <span>
                    交易記錄
                    {activeTabKey === '1' && (
                      <ReloadOutlined
                        style={{ marginLeft: 8, fontSize: '14px' }}
                        onClick={handleRefreshTxn}
                      />
                    )}
                  </span>
                }
                key="1"
              >
                <div style={{ height: resultCardHeight, overflow: 'auto' }}>
                  <FinRLTxnTab ref={txnTabRef} modelId={selectedModel} apiBaseUrl={API_BASE_URL} />
                </div>
              </TabPane>
              <TabPane 
                tab={
                  <span>
                    模型評估
                    {activeTabKey === '2' && (
                      <ReloadOutlined
                        style={{ marginLeft: 8, fontSize: '14px' }}
                        onClick={() => {
                          if (evalueTabRef.current?.fetchEvalue) {
                            evalueTabRef.current.fetchEvalue();
                            message.success('刷新評估記錄');
                          }
                        }}
                      />
                    )}
                  </span>
                }
                key="2"
              >
                <div style={{ height: resultCardHeight, overflow: 'auto' }}>
                  <FinRLEvalueTab ref={evalueTabRef} modelId={selectedModel} apiBaseUrl={API_BASE_URL} />
                </div>
              </TabPane>
              <TabPane
                tab="模型圖表"
                key="3"
              >
                <FinRLModelChartTab selectedModel={selectedModel} />
              </TabPane>
            </Tabs>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default FinRLModel;
