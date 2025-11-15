import React, { useState, useEffect } from 'react';
import { Form, Input, Select, Slider, InputNumber, Button, Card, Row, Col, Divider, Radio, message, Switch, List, Tag } from 'antd';
import { SaveOutlined, CheckCircleOutlined } from '@ant-design/icons';
import axios from 'axios';

const { Option } = Select;

// 定义API基础URL
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

const RLEnv = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [configs, setConfigs] = useState([]);

  // RL 演算法選項
  const rlAlgorithms = [
    { value: 'DQN', label: 'DQN (Deep Q-Network)' },
    { value: 'PPO', label: 'PPO (Proximal Policy Optimization)' },
    { value: 'A2C', label: 'A2C (Advantage Actor-Critic)' },
    { value: 'SAC', label: 'SAC (Soft Actor-Critic)' },
    { value: 'TD3', label: 'TD3 (Twin Delayed DDPG)' },
  ];

  // 获取所有配置
  const fetchConfigs = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/rl/configs`);
      setConfigs(response.data);
    } catch (error) {
      message.error('获取配置列表失败');
      console.error('Error fetching configs:', error);
    }
  };

  // 设置配置激活状态
  const handleSetActive = async (version) => {
    try {
      setLoading(true);
      await axios.post(`${API_BASE_URL}/api/rl/configs/${version}/active`);
      message.success('配置激活成功');
      fetchConfigs(); // 重新获取配置列表
    } catch (error) {
      message.error('配置激活失败');
      console.error('Error setting active config:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchConfigs();
  }, []);

  return (
    <div style={{ padding: '24px' }}>
      <Card title="RL 环境配置列表" style={{ marginBottom: '24px' }}>
        <List
          dataSource={configs}
          renderItem={item => (
            <List.Item
              actions={[
                <Button 
                  type={item.active ? 'primary' : 'default'}
                  icon={item.active ? <CheckCircleOutlined /> : null}
                  onClick={() => handleSetActive(item.version)}
                  disabled={item.active}
                >
                  {item.active ? '当前激活' : '设为激活'}
                </Button>
              ]}
            >
              <List.Item.Meta
                title={
                  <span>
                    {item.name}
                    {item.active && (
                      <Tag color="green" style={{ marginLeft: '8px' }}>
                        Active
                      </Tag>
                    )}
                  </span>
                }
                description={
                  <div>
                    <div>版本: {item.version}</div>
                    <div>描述: {item.description}</div>
                    <div>创建时间: {item.created_at}</div>
                  </div>
                }
              />
            </List.Item>
          )}
        />
      </Card>
      
      <div style={{ 
        height: 'calc(100vh - 64px)',
        overflow: 'auto',
        padding: '10px'
      }}>
        <Card style={{ padding: '15px' }}>
          <Form
            form={form}
            layout="vertical"
            onFinish={onFinish}
            initialValues={{
              // 資料範圍設置
              stockSelection: 'single',
              dataFrequency: 'daily',
              // 初始資金設置
              initialCash: 1000000,
              commissionRate: 0.1425,
              slippage: 0.001,
              minTradeUnit: 1000,
              maxPositionRatio: 0.8,
              // 融資融券設置
              marginTrading: {
                enabled: false,
                marginRate: 0.6,
                marginInterestRate: 0.08,
                shortSelling: {
                  enabled: false,
                  shortMarginRate: 0.9,
                  shortInterestRate: 0.08
                }
              },
              // 動作空間設置
              actionType: 'discrete',
              actionLevels: 5,
              // 獎勵設置
              rewardType: 'simple',
              riskAdjustment: 0.5,
              tradePenalty: 0.001,
              maxDrawdownPenalty: 0.1,
              // 訓練參數
              algorithm: 'DQN',
              episodes: 1000,
              learningRate: 0.0003,
              discountFactor: 0.99,
              batchSize: 64,
              memorySize: 100000,
              targetUpdate: 1000,
              explorationRate: 1.0,
              minExplorationRate: 0.1,
            }}
          >
            <Divider orientation="left" style={{ margin: '2px 0', color: '#1890ff', borderColor: '#1890ff' }}>資料範圍設置</Divider>
            <Row gutter={8}>
              <Col span={6}>
                <Form.Item
                  name="dataFrequency"
                  label="資料頻率"
                  rules={[{ required: true }]}
                >
                  <Select>
                    <Option value="daily">日線</Option>
                    <Option value="hourly">時線</Option>
                    <Option value="15min">15分線</Option>
                    <Option value="5min">5分線</Option>
                    <Option value="1min">1分線</Option>
                    <Option value="tick">Tick</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name="stockSelection"
                  label="股票選擇"
                  rules={[{ required: true }]}
                >
                  <Radio.Group>
                    <Radio value="single">單支股票</Radio>
                    <Radio value="industry">產業</Radio>
                    <Radio value="all">全部</Radio>
                  </Radio.Group>
                </Form.Item>
              </Col>
              <Col span={6}>
                <Form.Item
                  noStyle
                  shouldUpdate={(prevValues, currentValues) => prevValues.stockSelection !== currentValues.stockSelection}
                >
                  {({ getFieldValue }) => {
                    const selection = getFieldValue('stockSelection');
                    if (selection === 'single') {
                      return (
                        <Form.Item
                          name="stockSymbol"
                          label="股票代號"
                          rules={[{ required: true, message: '請輸入股票代號' }]}
                        >
                          <Input placeholder="例如：2330" />
                        </Form.Item>
                      );
                    }
                    if (selection === 'industry') {
                      return (
                        <Form.Item
                          name="industryCode"
                          label="產業代號"
                          rules={[{ required: true, message: '請輸入產業代號' }]}
                        >
                          <Input placeholder="例如：電子業" />
                        </Form.Item>
                      );
                    }
                    return null;
                  }}
                </Form.Item>
              </Col>
            </Row>

            <Divider orientation="left" style={{ margin: '2px 0', color: '#1890ff', borderColor: '#1890ff' }}>初始資金設置</Divider>
            <Row gutter={8}>
              <Col span={4}>
                <Form.Item
                  name="initialCash"
                  label="初始現金"
                  rules={[{ required: true }]}
                >
                  <InputNumber
                    style={{ width: '100%' }}
                    formatter={value => `$ ${value}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',')}
                    parser={value => value.replace(/\$\s?|(,*)/g, '')}
                  />
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name="commissionRate"
                  label="手續費率"
                  rules={[{ required: true }]}
                >
                  <InputNumber
                    style={{ width: '100%' }}
                    min={0}
                    max={1}
                    step={0.01}
                    precision={2}
                    formatter={value => `${value}%`}
                    parser={value => value.replace('%', '')}
                  />
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name="slippage"
                  label="滑點"
                  rules={[{ required: true }]}
                >
                  <InputNumber
                    style={{ width: '100%' }}
                    min={0}
                    max={1}
                    step={0.0001}
                    formatter={value => `${value * 100}%`}
                    parser={value => value.replace('%', '') / 100}
                  />
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name="minTradeUnit"
                  label="最小交易單位"
                  rules={[{ required: true }]}
                >
                  <InputNumber style={{ width: '100%' }} min={1} />
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name="maxPositionRatio"
                  label="最大持倉比例"
                  rules={[{ required: true }]}
                >
                  <Slider
                    min={0}
                    max={1}
                    step={0.1}
                    marks={{
                      0: '0%',
                      0.5: '50%',
                      1: '100%'
                    }}
                  />
                </Form.Item>
              </Col>
            </Row>

            <Divider orientation="left" style={{ margin: '2px 0', color: '#1890ff', borderColor: '#1890ff' }}>融資融券設置</Divider>
            <Row gutter={8}>
              <Col span={2}>
                <Form.Item
                  name={['marginTrading', 'enabled']}
                  label="融資"
                  valuePropName="checked"
                >
                  <Switch />
                </Form.Item>
              </Col>
              <Col span={6}>
                <Form.Item
                  name={['marginTrading', 'marginRate']}
                  label="成數"
                  rules={[{ required: true }]}
                >
                  <Slider
                    min={0}
                    max={1}
                    step={0.1}
                    marks={{
                      0: '0%',
                      0.5: '50%',
                      1: '100%'
                    }}
                  />
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name={['marginTrading', 'marginInterestRate']}
                  label="利率"
                  rules={[{ required: true }]}
                >
                  <InputNumber
                    style={{ width: '100%' }}
                    min={0}
                    max={1}
                    step={0.01}
                    precision={2}
                    formatter={value => `${value}%`}
                    parser={value => value.replace('%', '')}
                  />
                </Form.Item>
              </Col>
              <Col span={2}>
                <Form.Item
                  name={['marginTrading', 'shortSelling', 'enabled']}
                  label="融券"
                  valuePropName="checked"
                >
                  <Switch />
                </Form.Item>
              </Col>
              <Col span={6}>
                <Form.Item
                  name={['marginTrading', 'shortSelling', 'shortMarginRate']}
                  label="成數"
                  rules={[{ required: true }]}
                >
                  <Slider
                    min={0}
                    max={1}
                    step={0.1}
                    marks={{
                      0: '0%',
                      0.5: '50%',
                      1: '100%'
                    }}
                  />
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name={['marginTrading', 'shortSelling', 'shortInterestRate']}
                  label="利率"
                  rules={[{ required: true }]}
                >
                  <InputNumber
                    style={{ width: '100%' }}
                    min={0}
                    max={1}
                    step={0.01}
                    precision={2}
                    formatter={value => `${value}%`}
                    parser={value => value.replace('%', '')}
                  />
                </Form.Item>
              </Col>
            </Row>

            <Divider orientation="left" style={{ margin: '2px 0', color: '#1890ff', borderColor: '#1890ff' }}>動作空間設置</Divider>
            <Row gutter={16}>
              <Col span={4}>
                <Form.Item
                  name="actionType"
                  label="動作模式"
                  rules={[{ required: true }]}
                >
                  <Select>
                    <Option value="discrete">單純買/賣/持有</Option>
                    <Option value="continuous">分批買賣</Option>
                    <Option value="multi-asset">多資產資金分配</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name="actionLevels"
                  label="動作檔位數"
                  rules={[{ required: true }]}
                >
                  <InputNumber style={{ width: '100%' }} min={1} max={10} />
                </Form.Item>
              </Col>
            </Row>

            <Divider orientation="left" style={{ margin: '2px 0', color: '#1890ff', borderColor: '#1890ff' }}>獎勵設置</Divider>
            <Row gutter={16}>
              <Col span={6}>
                <Form.Item
                  name="rewardType"
                  label="獎勵模式"
                  rules={[{ required: true }]}
                >
                  <Select>
                    <Option value="simple">資產增長</Option>
                    <Option value="cost-adjusted">報酬減去手續費/滑點</Option>
                    <Option value="risk-adjusted">報酬加上風險調整</Option>
                    <Option value="penalty">懲罰過度交易</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name="riskAdjustment"
                  label="風險調整係數"
                  rules={[{ required: true }]}
                >
                  <Slider
                    min={0}
                    max={1}
                    step={0.001}
                    marks={{
                      0: '0',
                      0.5: '0.5',
                      1: '1'
                    }}
                  />
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name="tradePenalty"
                  label="交易懲罰係數"
                  rules={[{ required: true }]}
                >
                  <Slider
                    min={0}
                    max={0.01}
                    step={0.001}
                    marks={{
                      0: '0',
                      0.005: '0.005',
                      0.01: '0.01'
                    }}
                  />
                </Form.Item>
              </Col>
            </Row>

            <Divider orientation="left" style={{ margin: '2px 0', color: '#1890ff', borderColor: '#1890ff' }}>訓練參數</Divider>
            <Row gutter={16}>
              <Col span={4}>
                <Form.Item
                  name="algorithm"
                  label="RL 演算法"
                  rules={[{ required: true }]}
                >
                  <Select>
                    {rlAlgorithms.map(alg => (
                      <Option key={alg.value} value={alg.value}>{alg.label}</Option>
                    ))}
                  </Select>
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name="episodes"
                  label="訓練回合數"
                  rules={[{ required: true }]}
                >
                  <InputNumber style={{ width: '100%' }} min={100} max={10000} />
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name="learningRate"
                  label="學習率"
                  rules={[{ required: true }]}
                >
                  <InputNumber
                    style={{ width: '100%' }}
                    min={0.00001}
                    max={0.01}
                    step={0.0001}
                  />
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name="discountFactor"
                  label="折扣因子"
                  rules={[{ required: true }]}
                >
                  <Slider
                    min={0.9}
                    max={1}
                    step={0.01}
                    marks={{
                      0.9: '0.9',
                      0.95: '0.95',
                      1: '1'
                    }}
                  />
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name="batchSize"
                  label="批次大小"
                  rules={[{ required: true }]}
                >
                  <InputNumber style={{ width: '100%' }} min={16} max={256} />
                </Form.Item>
              </Col>
              <Col span={4}>
                <Form.Item
                  name="memorySize"
                  label="記憶體大小"
                  rules={[{ required: true }]}
                >
                  <InputNumber
                    style={{ width: '100%' }}
                    min={10000}
                    max={1000000}
                    step={10000}
                  />
                </Form.Item>
              </Col>
            </Row>
            <Row gutter={16}>
              <Col span={4}>
                <Form.Item
                  name="targetUpdate"
                  label="目標網路更新頻率"
                  rules={[{ required: true }]}
                >
                  <InputNumber
                    style={{ width: '100%' }}
                    min={100}
                    max={10000}
                    step={100}
                  />
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name="explorationRate"
                  label="初始探索率"
                  rules={[{ required: true }]}
                >
                  <Slider
                    min={0}
                    max={1}
                    step={0.1}
                    marks={{
                      0: '0',
                      0.5: '0.5',
                      1: '1'
                    }}
                  />
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  name="minExplorationRate"
                  label="最小探索率"
                  rules={[{ required: true }]}
                >
                  <Slider
                    min={0}
                    max={0.5}
                    step={0.05}
                    marks={{
                      0: '0',
                      0.25: '0.25',
                      0.5: '0.5'
                    }}
                  />
                </Form.Item>
              </Col>
            </Row>

            <Form.Item style={{ textAlign: 'right', marginBottom: 0 }}>
              <Button 
                type="primary" 
                htmlType="submit" 
                icon={<SaveOutlined />}
                loading={loading}
              >
                保存設置
              </Button>
            </Form.Item>
          </Form>
        </Card>
      </div>
    </div>
  );
};

export default RLEnv;
