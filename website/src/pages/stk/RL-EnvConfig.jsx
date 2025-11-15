import React, { useState, useEffect } from 'react';
import { Layout, Menu, Card, Form, Input, Select, Slider, InputNumber, Button, Row, Col, Divider, Radio, message, Switch, List, Tabs, Space, Modal, Tag } from 'antd';
import { SaveOutlined, PlusOutlined, DeleteOutlined, CopyOutlined, CheckCircleOutlined, CheckCircleFilled } from '@ant-design/icons';
import axios from 'axios';

const { Sider, Content } = Layout;
const { Option } = Select;
const { TabPane } = Tabs;

// 定义API基础URL
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

// 配置项分类
const configSections = [
  {
    key: 'data_settings',
    title: '基本配置',
    icon: '📊'
  },
  {
    key: 'initial_capital',
    title: '初始資金',
    icon: '💰'
  },
  {
    key: 'stop_settings',
    title: '停損停利',
    icon: '🛑'
  },
  {
    key: 'margin_trading',
    title: '融資融券',
    icon: '🏦'
  },
  {
    key: 'action_space',
    title: '動作空間',
    icon: '🎮'
  },
  {
    key: 'reward_settings',
    title: '獎勵設置',
    icon: '🎯'
  },
  {
    key: 'training_parameters',
    title: '訓練參數',
    icon: '⚙️'
  }
];

// 在文件頂部添加 chunk 輔助函數
function chunk(array, size) {
  const chunked = [];
  for (let i = 0; i < array.length; i += size) {
    chunked.push(array.slice(i, i + size));
  }
  return chunked;
}

const RLEnvConfig = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [selectedConfig, setSelectedConfig] = useState(null);
  const [configList, setConfigList] = useState([]);
  const [activeTab, setActiveTab] = useState('data_settings');

  // 获取配置列表
  useEffect(() => {
    const fetchConfigList = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/rl/configs`, {
          withCredentials: true
        });
        console.log('Config list response:', response.data);
        if (response.data.success) {
          setConfigList(response.data.data);
        } else {
          message.error('獲取配置列表失敗：' + (response.data.message || '未知錯誤'));
        }
      } catch (error) {
        console.error('Fetch config list error:', error.response || error);
        message.error(
          '獲取配置列表失敗：' + 
          (error.response?.data?.message || error.message || '未知錯誤')
        );
      }
    };

    fetchConfigList();
  }, []);

  // 获取选中的配置详情
  useEffect(() => {
    const fetchConfigDetail = async () => {
      if (!selectedConfig) return;

      try {
        const response = await axios.get(`${API_BASE_URL}/api/rl/config/${selectedConfig}`, {
          withCredentials: true
        });
        console.log('Config detail response:', response.data);
        if (response.data.success) {
          const configData = response.data.data;
          form.setFieldsValue({
            version: configData.version,
            name: configData.name,
            description: configData.description,
            created_at: configData.created_at,
            active: configData.active,
            task: configData.task,
            ...configData.parameters
          });
        } else {
          message.error('獲取配置詳情失敗：' + (response.data.message || '未知錯誤'));
        }
      } catch (error) {
        console.error('Fetch config detail error:', error.response || error);
        message.error(
          '獲取配置詳情失敗：' + 
          (error.response?.data?.message || error.message || '未知錯誤')
        );
      }
    };

    fetchConfigDetail();
  }, [selectedConfig, form]);

  const handleSave = async (values) => {
    setLoading(true);
    try {
      console.log('Form values to save:', values);

      // 分離基本信息和參數
      const { version, name, description, created_at, active, task, ...parameters } = values;
      
      // 構建完整的更新數據結構
      const updateData = {
        version,
        name,
        description,
        active,
        task: task || '',
        parameters: {
          data_settings: {
            data_frequency: parameters.data_settings.data_frequency,
            backtest_ratio: parameters.data_settings.backtest_ratio,
            training_days: parameters.data_settings.training_days,
            stock_selection: parameters.data_settings.stock_selection || {
              mode: "single",
              stock_symbol: "",
              industry_code: ""
            },
            portfolio: {
              stocks: parameters.data_settings.portfolio.stocks.map(stock => ({
                symbol: stock.symbol,
                weight: parseInt(stock.weight)
              }))
            }
          },
          initial_capital: parameters.initial_capital || {
            initial_cash: 1000000,
            commission_rate: 0.001425,
            slippage: 0.0001,
            min_trade_unit: 1000,
            max_position_ratio: 0.5,
            stop_settings: {
              stop_loss: { enabled: true, threshold: 0.05 },
              take_profit: { enabled: true, threshold: 0.30 },
              trailing_stop: { enabled: false, threshold: 0.03 }
            }
          },
          action_space: parameters.action_space || {
            action_type: "discrete",
            action_levels: 5
          },
          reward_settings: parameters.reward_settings || {
            reward_type: "risk_adjusted",
            risk_adjustment: 0.001,
            trade_penalty: 0.001,
            max_drawdown_penalty: 0.03
          },
          training_parameters: parameters.training_parameters || {
            algorithm: "DQN",
            episodes: 1000,
            learning_rate: 0.0003,
            discount_factor: 0.99,
            batch_size: 64,
            memory_size: 100000,
            target_update: 1000,
            exploration_rate: 1.0,
            min_exploration_rate: 0.1
          }
        }
      };

      console.log('Sending update data:', JSON.stringify(updateData, null, 2));

      const response = await axios.put(
        `${API_BASE_URL}/api/rl/config/${selectedConfig}`,
        updateData,
        { withCredentials: true }
      );

      console.log('Update response:', response.data);

      if (response.data.success) {
        message.success('配置保存成功');
        
        // 重新獲取配置詳情
        console.log('Fetching updated config...');
        const detailResponse = await axios.get(
          `${API_BASE_URL}/api/rl/config/${selectedConfig}`,
          { withCredentials: true }
        );
        
        console.log('Updated config response:', detailResponse.data);
        
        if (detailResponse.data.success) {
          const configData = detailResponse.data.data;
          console.log('Setting form with updated data:', configData);
          
          // 更新表單數據
          form.setFieldsValue({
            version: configData.version,
            name: configData.name,
            description: configData.description,
            created_at: configData.created_at,
            active: configData.active,
            task: configData.task,
            ...configData.parameters
          });

          // 更新配置列表
          setConfigList(prevList => 
            prevList.map(item => 
              item.version === selectedConfig 
                ? { ...item, name, description, active }
                : item
            )
          );
        }
      } else {
        message.error('保存失敗：' + (response.data.message || '未知錯誤'));
      }
    } catch (error) {
      console.error('Save error:', error);
      console.error('Error details:', {
        response: error.response,
        message: error.message,
        stack: error.stack
      });
      message.error(
        '保存失敗：' + 
        (error.response?.data?.message || error.message || '未知錯誤')
      );
    } finally {
      setLoading(false);
    }
  };

  const handleCreateConfig = async () => {
    try {
      const response = await axios.post(
        `${API_BASE_URL}/api/rl/config`,
        { name: '新配置' },
        { withCredentials: true }
      );
      if (response.data.status === 'success') {
        message.success('創建成功');
        setConfigList([...configList, response.data.data]);
      }
    } catch (error) {
      message.error('創建失敗：' + (error.response?.data?.message || error.message));
    }
  };

  const handleDeleteConfig = async (version) => {
    try {
      const response = await axios.delete(
        `${API_BASE_URL}/api/rl/config/${version}`,
        { withCredentials: true }
      );
      if (response.data.status === 'success') {
        message.success('刪除成功');
        setConfigList(configList.filter(config => config.version !== version));
        if (selectedConfig === version) {
          setSelectedConfig(null);
        }
      }
    } catch (error) {
      message.error('刪除失敗：' + (error.response?.data?.message || error.message));
    }
  };

  const handleDuplicateConfig = async (version) => {
    try {
      const response = await axios.post(
        `${API_BASE_URL}/api/rl/config/${version}/duplicate`,
        {},
        { withCredentials: true }
      );
      if (response.data.status === 'success') {
        message.success('複製成功');
        setConfigList([...configList, response.data.data]);
      }
    } catch (error) {
      message.error('複製失敗：' + (error.response?.data?.message || error.message));
    }
  };

  // 添加股票代號檢查函數
  const handleStockSymbolBlur = async (e, fieldName) => {
    const value = e.target.value?.trim();
    if (!value) return;

    // 只處理4位數字的輸入
    if (/^\d{4}$/.test(value)) {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/stock/search`, {
          params: { keyword: value },
          withCredentials: true
        });

        console.log('API Response:', response.data);

        if (response.data.success && Array.isArray(response.data.data)) {
          // 查找完全匹配的股票
          const stock = response.data.data.find(item => item.stk_no === value);
          console.log('Matched stock:', stock);
          
          if (stock) {
            // 確保更新表單值
            const newValue = stock.ticker;
            console.log('Setting new value:', newValue);
            form.setFieldsValue({
              data_settings: {
                portfolio: {
                  stocks: form.getFieldValue(['data_settings', 'portfolio', 'stocks']).map((item, index) => {
                    if (index === parseInt(fieldName[1])) {
                      return { ...item, symbol: newValue };
                    }
                    return item;
                  })
                }
              }
            });
            message.success(`已自動補全為 ${newValue} (${stock.name})`);
          } else {
            message.error('找不到對應的股票');
          }
        }
      } catch (error) {
        console.error('檢查股票代號失敗:', error);
        message.error('檢查股票代號失敗: ' + (error.response?.data?.message || error.message));
      }
    }
  };

  // 渲染表单内容
  const renderFormContent = () => {
    const inputStyle = { width: '100%', maxWidth: '400px' };
    const numberInputStyle = { width: '100%', maxWidth: '200px' };
    const sliderStyle = { width: '100%', maxWidth: '400px' };

    switch (activeTab) {
      case 'data_settings':
        return (
          <>
            <div style={{ 
              marginBottom: '10px',
              padding: '16px',
              background: '#f5f5f5',
              borderRadius: '8px'
            }}>
              <Row gutter={16}>
                <Col span={16}>
                  <Form.Item
                    name="name"
                    label="配置名稱"
                    rules={[{ required: true, message: '請輸入配置名稱' }]}
                  >
                    <Input style={inputStyle} placeholder="請輸入配置名稱" />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item
                    name="version"
                    label="版本號"
                  >
                    <Input style={{ ...inputStyle, width: '100%' }} disabled />
                  </Form.Item>
                </Col>
              </Row>

              <Row gutter={16}>
                <Col span={16}>
                  <Form.Item
                    name="description"
                    label="配置描述"
                  >
                    <Input.TextArea 
                      style={inputStyle} 
                      placeholder="請輸入配置描述"
                      autoSize={{ minRows: 2, maxRows: 4 }}
                    />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item
                    name="created_at"
                    label="創建時間"
                  >
                    <Input style={{ ...inputStyle, width: '100%' }} disabled />
                  </Form.Item>
                </Col>
              </Row>

              <Row gutter={16}>
                <Col span={16}>
                  <Form.Item
                    name="task"
                    label="任務ID"
                  >
                    <Input style={inputStyle} placeholder="請輸入任務ID" />
                  </Form.Item>
                </Col>
                <Col span={8}>
                  <Form.Item
                    name="active"
                    label="是否應用於本次訓練"
                    valuePropName="checked"
                    tooltip="選擇此版本將自動取消其他版本的應用狀態"
                  >
                    <Switch style={{ width: '40px' }} />
                  </Form.Item>
                </Col>
              </Row>
            </div>

            <Divider orientation="left">數據設置</Divider>

            <Row gutter={16}>
              <Col span={6}>
                <Form.Item
                  name={['data_settings', 'data_frequency']}
                  label="資料頻率"
                  rules={[{ required: true }]}
                >
                  <Select style={{ width: '60%' }}>
                    <Option value="daily">日線</Option>
                    <Option value="hourly">時線</Option>
                    <Option value="15min">15分線</Option>
                    <Option value="5min">5分線</Option>
                    <Option value="1min">1分線</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name={['data_settings', 'training_days']}
                  label="訓練數據天數"
                  rules={[{ required: true }]}
                >
                  <InputNumber style={{ width: '60%' }} min={100} max={2000} step={100} />
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name={['data_settings', 'backtest_ratio']}
                  label="回測數據比例"
                  rules={[{ required: true }]}
                >
                  <Slider
                    style={{ width: '100%' }}
                    min={0}
                    max={1}
                    step={0.1}
                    marks={{
                      0: '0%',
                      0.2: '20%',
                      0.4: '40%',
                      0.6: '60%',
                      0.8: '80%',
                      1: '100%'
                    }}
                  />
                </Form.Item>
              </Col>

            </Row>

            <div>
              <Form.Item
                name={['data_settings', 'portfolio']}
                label={
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
                    <span>股票投資組合</span>
                    <Button
                      type="primary"
                      icon={<PlusOutlined />}
                      onClick={() => {
                        const currentStocks = form.getFieldValue(['data_settings', 'portfolio', 'stocks']) || [];
                        const newLength = currentStocks.length + 1;
                        // 計算每支股票的新權重
                        const newWeight = Math.floor(100 / newLength);
                        const remainder = 100 - (newWeight * newLength);
                        
                        // 更新所有股票的權重
                        const updatedStocks = currentStocks.map(stock => ({
                          ...stock,
                          weight: newWeight
                        }));
                        
                        // 添加新的股票，如果有餘數，加到新股票上
                        updatedStocks.push({
                          weight: newWeight + remainder
                        });
                        
                        // 更新表單數據
                        form.setFieldsValue({
                          data_settings: {
                            portfolio: {
                              stocks: updatedStocks
                            }
                          }
                        });
                      }}
                      style={{ marginLeft: '18px' }}
                    >
                      添加股票
                    </Button>
                  </div>
                }
                tooltip="請輸入股票代號和對應權重，權重總和需為100%"
              >
                <Form.List
                  name={['data_settings', 'portfolio', 'stocks']}
                  initialValue={[{ weight: 100 }]} // 初始化第一支股票權重為 100%
                  rules={[
                    {
                      validator: async (_, value) => {
                        if (!value || value.length === 0) {
                          throw new Error('請至少輸入一支股票');
                        }
                        if (value.length > 20) {
                          throw new Error('投資組合最多支援20支股票');
                        }
                        
                        // 檢查所有欄位是否都已填寫
                        const hasEmptyFields = value.some(stock => !stock || !stock.symbol || !stock.weight);
                        if (hasEmptyFields) {
                          throw new Error('請填寫所有股票的代號和權重');
                        }
                        
                        // 檢查權重總和
                        const totalWeight = value.reduce((sum, stock) => sum + (stock.weight || 0), 0);
                        if (Math.abs(totalWeight - 100) > 0.01) {
                          throw new Error(`權重總和需為100%，目前為${totalWeight}%`);
                        }
                      }
                    }
                  ]}
                >
                  {(fields, { add, remove }) => (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1px' }}>
                      {chunk(fields, 4).map((rowFields, rowIndex) => (
                        <Row key={rowIndex} gutter={26}>
                          {rowFields.map(({ key, name, ...restField }, colIndex) => (
                            <Col key={key} span={6}>
                              <Space style={{ display: 'flex', marginBottom: 1 }} align="baseline">
                                <Form.Item
                                  {...restField}
                                  name={[name, 'symbol']}
                                  rules={[
                                    { required: true, message: '請輸入股票代號' },
                                    {
                                      validator: async (_, value) => {
                                        if (!value) return Promise.resolve();
                                        
                                        // 檢查格式：允許4位數字或完整的股票代碼格式
                                        if (!/^\d{4}(\.(TW|TWO))?$/.test(value)) {
                                          return Promise.reject(new Error('請輸入正確的股票代號格式，例如: 2330 或 2330.TW'));
                                        }

                                        try {
                                          const response = await axios.get(`${API_BASE_URL}/api/stock/search`, {
                                            params: { keyword: value },
                                            withCredentials: true
                                          });

                                          console.log('Validation API Response:', response.data);

                                          if (response.data.success && Array.isArray(response.data.data)) {
                                            const searchData = response.data.data;
                                            console.log('Search data:', searchData);
                                            
                                            // 如果是純數字格式，查找 stk_no
                                            if (/^\d{4}$/.test(value)) {
                                              const stock = searchData.find(item => item.stk_no === value);
                                              console.log('Found stock:', stock);
                                              if (!stock) {
                                                return Promise.reject(new Error('找不到對應的股票'));
                                              }
                                              // 自動設置為完整的 ticker 格式
                                              const newValue = stock.ticker;
                                              console.log('Setting new value in validator:', newValue);
                                              setTimeout(() => {
                                                form.setFieldsValue({
                                                  data_settings: {
                                                    portfolio: {
                                                      stocks: form.getFieldValue(['data_settings', 'portfolio', 'stocks']).map((item, index) => {
                                                        if (index === parseInt(name)) {
                                                          return { ...item, symbol: newValue };
                                                        }
                                                        return item;
                                                      })
                                                    }
                                                  }
                                                });
                                              }, 0);
                                              return Promise.resolve();
                                            } 
                                            // 如果是完整格式，查找 ticker
                                            else {
                                              const exists = searchData.some(item => item.ticker === value);
                                              if (!exists) {
                                                return Promise.reject(new Error('找不到對應的股票'));
                                              }
                                              return Promise.resolve();
                                            }
                                          }
                                          return Promise.reject(new Error('找不到對應的股票'));
                                        } catch (error) {
                                          console.error('Validation error:', error);
                                          return Promise.reject(new Error('檢查股票代號失敗: ' + (error.response?.data?.message || error.message)));
                                        }
                                      }
                                    }
                                  ]}
                                >
                                  <Input 
                                    placeholder="請輸入股票代號，例如: 2330" 
                                    style={{ width: '100px' }}
                                    onBlur={(e) => handleStockSymbolBlur(e, [name, 'symbol'])}
                                  />
                                </Form.Item>
                                <Form.Item
                                  {...restField}
                                  name={[name, 'weight']}
                                  rules={[
                                    { required: true, message: '請輸入權重' },
                                    {
                                      validator: async (_, value) => {
                                        if (value < 0 || value > 100) {
                                          throw new Error('權重需在0-100之間');
                                        }
                                      }
                                    }
                                  ]}
                                >
                                  <InputNumber
                                    placeholder="權重"
                                    min={0}
                                    max={100}
                                    formatter={value => `${value}%`}
                                    parser={value => value.replace('%', '')}
                                    style={{ width: '50px' }}
                                  />
                                </Form.Item>
                                <DeleteOutlined 
                                  onClick={() => {
                                    remove(name);
                                    // 重新计算权重
                                    const currentStocks = form.getFieldValue(['data_settings', 'portfolio', 'stocks']) || [];
                                    const newLength = currentStocks.length;
                                    if (newLength > 0) {
                                      const newWeight = Math.floor(100 / newLength);
                                      const remainder = 100 - (newWeight * newLength);
                                      
                                      // 更新所有股票的權重
                                      const updatedStocks = currentStocks.map((stock, index) => ({
                                        ...stock,
                                        weight: index === newLength - 1 ? newWeight + remainder : newWeight
                                      }));
                                      
                                      // 更新表單數據
                                      form.setFieldsValue({
                                        data_settings: {
                                          portfolio: {
                                            stocks: updatedStocks
                                          }
                                        }
                                      });
                                    }
                                  }}
                                  style={{ cursor: 'pointer' }}
                                />
                              </Space>
                            </Col>
                          ))}
                        </Row>
                      ))}
                    </div>
                  )}
                </Form.List>
              </Form.Item>
            </div>
          </>
        );

      case 'initial_capital':
        return (
          <>
            <Form.Item
              name={['initial_capital', 'initial_cash']}
              label="初始資金"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={100000}
                max={10000000}
                step={100000}
                formatter={value => `$ ${value}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}
                parser={value => value.replace(/\$\s?|(,*)/g, '')}
              />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'commission_rate']}
              label="交易手續費率"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={0.01}
                step={0.0001}
                formatter={value => `${(value * 100).toFixed(4)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'slippage']}
              label="滑價率"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={0.01}
                step={0.0001}
                formatter={value => `${(value * 100).toFixed(4)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'min_trade_unit']}
              label="最小交易單位"
              rules={[{ required: true }]}
            >
              <InputNumber style={numberInputStyle} min={1000} step={1000} />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'max_position_ratio']}
              label="最大持倉比例"
              rules={[{ required: true }]}
            >
              <Slider
                style={sliderStyle}
                min={0}
                max={1}
                step={0.1}
                marks={{
                  0: '0%',
                  0.2: '20%',
                  0.4: '40%',
                  0.6: '60%',
                  0.8: '80%',
                  1: '100%'
                }}
              />
            </Form.Item>
          </>
        );

      case 'stop_settings':
        return (
          <>
            <Form.Item
              name={['initial_capital', 'stop_settings', 'stop_loss', 'enabled']}
              label="啟用停損"
              valuePropName="checked"
            >
              <Switch style={{ width: '60px' }} />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'stop_settings', 'stop_loss', 'threshold']}
              label="停損閾值"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={1}
                step={0.01}
                formatter={value => `${(value * 100).toFixed(2)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'stop_settings', 'take_profit', 'enabled']}
              label="啟用停利"
              valuePropName="checked"
            >
              <Switch style={{ width: '60px' }} />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'stop_settings', 'take_profit', 'threshold']}
              label="停利閾值"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={1}
                step={0.01}
                formatter={value => `${(value * 100).toFixed(2)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'stop_settings', 'trailing_stop', 'enabled']}
              label="啟用追蹤止損"
              valuePropName="checked"
            >
              <Switch style={{ width: '60px' }} />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'stop_settings', 'trailing_stop', 'threshold']}
              label="追蹤止損閾值"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={1}
                step={0.01}
                formatter={value => `${(value * 100).toFixed(2)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>
          </>
        );

      case 'margin_trading':
        return (
          <>
            <Form.Item
              name={['initial_capital', 'margin_trading', 'enabled']}
              label="啟用融資融券"
              valuePropName="checked"
            >
              <Switch style={{ width: '60px' }} />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'margin_trading', 'margin_rate']}
              label="融資保證金率"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={1}
                step={0.1}
                formatter={value => `${(value * 100).toFixed(1)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'margin_trading', 'margin_interest_rate']}
              label="融資利率"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={0.01}
                step={0.0001}
                formatter={value => `${(value * 100).toFixed(4)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'margin_trading', 'short_selling', 'enabled']}
              label="啟用融券"
              valuePropName="checked"
            >
              <Switch style={{ width: '60px' }} />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'margin_trading', 'short_selling', 'short_margin_rate']}
              label="融券保證金率"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={1}
                step={0.1}
                formatter={value => `${(value * 100).toFixed(1)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['initial_capital', 'margin_trading', 'short_selling', 'short_interest_rate']}
              label="融券利率"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={0.01}
                step={0.0001}
                formatter={value => `${(value * 100).toFixed(4)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>
          </>
        );

      case 'action_space':
        return (
          <>
            <Form.Item
              name={['action_space', 'action_type']}
              label="動作類型"
              rules={[{ required: true }]}
            >
              <Radio.Group style={inputStyle}>
                <Radio value="discrete">離散</Radio>
                <Radio value="continuous">連續</Radio>
              </Radio.Group>
            </Form.Item>

            <Form.Item
              name={['action_space', 'action_levels']}
              label="動作等級數量"
              rules={[{ required: true }]}
            >
              <InputNumber style={numberInputStyle} min={3} max={11} step={2} />
            </Form.Item>
          </>
        );

      case 'reward_settings':
        return (
          <>
            <Form.Item
              name={['reward_settings', 'reward_type']}
              label="獎勵類型"
              rules={[{ required: true }]}
            >
              <Radio.Group style={inputStyle}>
                <Radio value="simple">簡單</Radio>
                <Radio value="risk_adjusted">風險調整</Radio>
              </Radio.Group>
            </Form.Item>

            <Form.Item
              name={['reward_settings', 'risk_adjustment']}
              label="風險調整係數"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={0.01}
                step={0.001}
                formatter={value => `${(value * 100).toFixed(3)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['reward_settings', 'trade_penalty']}
              label="交易懲罰係數"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={0.01}
                step={0.001}
                formatter={value => `${(value * 100).toFixed(3)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['reward_settings', 'max_drawdown_penalty']}
              label="最大回撤懲罰係數"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={0.1}
                step={0.01}
                formatter={value => `${(value * 100).toFixed(2)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>
          </>
        );

      case 'training_parameters':
        return (
          <>
            <Form.Item
              name={['training_parameters', 'algorithm']}
              label="強化學習算法"
              rules={[{ required: true }]}
            >
              <Select style={inputStyle}>
                <Option value="DQN">DQN</Option>
                <Option value="DDPG">DDPG</Option>
                <Option value="PPO">PPO</Option>
                <Option value="SAC">SAC</Option>
              </Select>
            </Form.Item>

            <Form.Item
              name={['training_parameters', 'episodes']}
              label="訓練回合數"
              rules={[{ required: true }]}
            >
              <InputNumber style={numberInputStyle} min={100} max={10000} step={100} />
            </Form.Item>

            <Form.Item
              name={['training_parameters', 'learning_rate']}
              label="學習率"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0.0001}
                max={0.01}
                step={0.0001}
                formatter={value => `${value}`}
              />
            </Form.Item>

            <Form.Item
              name={['training_parameters', 'discount_factor']}
              label="折扣因子"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0.1}
                max={0.99}
                step={0.01}
                formatter={value => `${value}`}
              />
            </Form.Item>

            <Form.Item
              name={['training_parameters', 'batch_size']}
              label="批次大小"
              rules={[{ required: true }]}
            >
              <InputNumber style={numberInputStyle} min={16} max={256} step={16} />
            </Form.Item>

            <Form.Item
              name={['training_parameters', 'memory_size']}
              label="記憶體大小"
              rules={[{ required: true }]}
            >
              <InputNumber style={numberInputStyle} min={1000} max={1000000} step={1000} />
            </Form.Item>

            <Form.Item
              name={['training_parameters', 'target_update']}
              label="目標網絡更新頻率"
              rules={[{ required: true }]}
            >
              <InputNumber style={numberInputStyle} min={100} max={10000} step={100} />
            </Form.Item>

            <Form.Item
              name={['training_parameters', 'exploration_rate']}
              label="初始探索率"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={1}
                step={0.1}
                formatter={value => `${(value * 100).toFixed(1)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>

            <Form.Item
              name={['training_parameters', 'min_exploration_rate']}
              label="最小探索率"
              rules={[{ required: true }]}
            >
              <InputNumber
                style={numberInputStyle}
                min={0}
                max={0.5}
                step={0.01}
                formatter={value => `${(value * 100).toFixed(2)}%`}
                parser={value => value.replace('%', '') / 100}
              />
            </Form.Item>
          </>
        );

      default:
        return null;
    }
  };

  return (
    <Layout style={{ height: 'calc(80vh - 64px)' }}>
      <Sider width={300} theme="light" style={{ borderRight: '1px solid #f0f0f0' }}>
        <div style={{ padding: '16px' }}>
          <Button 
            type="primary" 
            icon={<PlusOutlined />} 
            onClick={handleCreateConfig}
            style={{ width: '100%', marginBottom: '16px' }}
          >
            新增配置
          </Button>
        </div>
        <List
          size="small"
          dataSource={configList}
          renderItem={item => (
            <List.Item
              key={item.version}
              actions={[
                <CopyOutlined 
                  key="copy"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDuplicateConfig(item.version);
                  }}
                  style={{ fontSize: '16px', color: '#1890ff' }}
                />,
                <DeleteOutlined 
                  key="delete"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDeleteConfig(item.version);
                  }}
                  style={{ fontSize: '16px', color: '#ff4d4f' }}
                />
              ]}
              style={{ 
                backgroundColor: selectedConfig === item.version ? '#e6f7ff' : 'transparent',
                cursor: 'pointer',
                padding: '12px 24px',
                transition: 'all 0.3s',
                borderLeft: item.active ? '4px solid #52c41a' : '4px solid transparent'
              }}
              onClick={() => setSelectedConfig(item.version)}
            >
              <List.Item.Meta
                title={
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span style={{ 
                      fontWeight: item.active ? '600' : 'normal',
                      color: item.active ? '#52c41a' : 'inherit'
                    }}>
                      {item.name}
                    </span>
                    {item.active && (
                      <Tag color="success" style={{ marginLeft: '8px' }}>
                        <CheckCircleFilled /> 使用中
                      </Tag>
                    )}
                  </div>
                }
                description={
                  <div style={{ 
                    fontSize: '12px',
                    color: '#8c8c8c',
                    marginTop: '4px'
                  }}>
                    <div>版本: {item.version}</div>
                    {item.description && (
                      <div style={{ 
                        marginTop: '4px',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap'
                      }}>
                        {item.description}
                      </div>
                    )}
                  </div>
                }
              />
            </List.Item>
          )}
        />
      </Sider>
      <Layout>
        <Content style={{ padding: '16px', overflow: 'hidden', height: '100%' }}>
          {selectedConfig ? (
            <Form
              form={form}
              layout="vertical"
              onFinish={handleSave}
              style={{ height: '100%' }}
            >
              <Card style={{ height: '100%' }}>
                <Tabs 
                  activeKey={activeTab} 
                  onChange={setActiveTab}
                  style={{ height: '100%' }}
                >
                  {configSections.map(section => (
                    <TabPane
                      key={section.key}
                      tab={
                        <span>
                          {section.icon} {section.title}
                        </span>
                      }
                    >
                      <div style={{ 
                        padding: '10px', 
                        height: 'calc(80vh - 100px)', 
                        overflowY: 'auto',
                        overflowX: 'hidden'
                      }}>
                        {renderFormContent()}
                      </div>
                    </TabPane>
                  ))}
                </Tabs>
                <div style={{ 
                  textAlign: 'right', 
                  marginTop: '16px',
                  position: 'absolute',
                  bottom: '16px',
                  right: '24px',
                  background: '#fff',
                  padding: '8px 0'
                }}>
                  <Button 
                    type="primary" 
                    htmlType="submit" 
                    icon={<SaveOutlined />}
                    loading={loading}
                  >
                    保存設置
                  </Button>
                </div>
              </Card>
            </Form>
          ) : (
            <div style={{ textAlign: 'center', marginTop: '20%' }}>
              請選擇或創建一個配置
            </div>
          )}
        </Content>
      </Layout>
    </Layout>
  );
};

export default RLEnvConfig;

