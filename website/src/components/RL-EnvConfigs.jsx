import React, { useState, useEffect } from 'react';
import { Tabs, Layout, List, Button, Modal, Form, Input, message, Spin } from 'antd';
import { PlusOutlined, CopyOutlined, DeleteOutlined } from '@ant-design/icons';
import axios from 'axios';

const { Sider, Content } = Layout;
const { TabPane } = Tabs;

const ConfigList = ({ configs, activeVersion, onSelect, onCopy, onDelete }) => (
  <List
    size="small"
    dataSource={configs}
    renderItem={(item) => (
      <List.Item
        actions={[
          <Button 
            icon={<CopyOutlined />} 
            size="small" 
            onClick={() => onCopy(item.version)}
          />,
          <Button 
            icon={<DeleteOutlined />} 
            size="small" 
            danger 
            onClick={() => onDelete(item.version)}
          />
        ]}
        className={item.version === activeVersion ? 'active-config' : ''}
        onClick={() => onSelect(item.version)}
      >
        <List.Item.Meta
          title={item.version}
          description={item.description}
        />
      </List.Item>
    )}
  />
);

const DataSettingsForm = ({ config, onChange }) => (
  <Form layout="vertical">
    <Form.Item label="开始日期">
      <Input 
        type="date" 
        value={config.start_date} 
        onChange={e => onChange('start_date', e.target.value)} 
      />
    </Form.Item>
    <Form.Item label="结束日期">
      <Input 
        type="date" 
        value={config.end_date} 
        onChange={e => onChange('end_date', e.target.value)} 
      />
    </Form.Item>
    <Form.Item label="股票代码">
      <Input 
        value={config.symbols.join(',')} 
        onChange={e => onChange('symbols', e.target.value.split(','))} 
      />
    </Form.Item>
    <Form.Item label="时间间隔">
      <Input 
        value={config.time_interval} 
        onChange={e => onChange('time_interval', e.target.value)} 
      />
    </Form.Item>
  </Form>
);

const AccountSettingsForm = ({ config, onChange }) => (
  <Form layout="vertical">
    <Form.Item label="初始资金">
      <Input 
        type="number" 
        value={config.initial_balance} 
        onChange={e => onChange('initial_balance', parseFloat(e.target.value))} 
      />
    </Form.Item>
    <Form.Item label="手续费率">
      <Input 
        type="number" 
        value={config.commission_rate} 
        onChange={e => onChange('commission_rate', parseFloat(e.target.value))} 
      />
    </Form.Item>
    <Form.Item label="保证金率">
      <Input 
        type="number" 
        value={config.margin_rate} 
        onChange={e => onChange('margin_rate', parseFloat(e.target.value))} 
      />
    </Form.Item>
  </Form>
);

const ActionSpaceForm = ({ config, onChange }) => (
  <Form layout="vertical">
    <Form.Item label="离散动作">
      <Input 
        type="checkbox" 
        checked={config.discrete} 
        onChange={e => onChange('discrete', e.target.checked)} 
      />
    </Form.Item>
    <Form.Item label="动作列表">
      <Input 
        value={config.actions.join(',')} 
        onChange={e => onChange('actions', e.target.value.split(',').map(Number))} 
      />
    </Form.Item>
  </Form>
);

const RewardSettingsForm = ({ config, onChange }) => (
  <Form layout="vertical">
    <Form.Item label="奖励类型">
      <Input 
        value={config.type} 
        onChange={e => onChange('type', e.target.value)} 
      />
    </Form.Item>
    <Form.Item label="无风险利率">
      <Input 
        type="number" 
        value={config.risk_free_rate} 
        onChange={e => onChange('risk_free_rate', parseFloat(e.target.value))} 
      />
    </Form.Item>
    <Form.Item label="窗口大小">
      <Input 
        type="number" 
        value={config.window_size} 
        onChange={e => onChange('window_size', parseInt(e.target.value))} 
      />
    </Form.Item>
  </Form>
);

const TrainingParamsForm = ({ config, onChange }) => (
  <Form layout="vertical">
    <Form.Item label="训练回合">
      <Input 
        type="number" 
        value={config.episodes} 
        onChange={e => onChange('episodes', parseInt(e.target.value))} 
      />
    </Form.Item>
    <Form.Item label="每回合步数">
      <Input 
        type="number" 
        value={config.steps_per_episode} 
        onChange={e => onChange('steps_per_episode', parseInt(e.target.value))} 
      />
    </Form.Item>
    <Form.Item label="批次大小">
      <Input 
        type="number" 
        value={config.batch_size} 
        onChange={e => onChange('batch_size', parseInt(e.target.value))} 
      />
    </Form.Item>
    <Form.Item label="学习率">
      <Input 
        type="number" 
        value={config.learning_rate} 
        onChange={e => onChange('learning_rate', parseFloat(e.target.value))} 
      />
    </Form.Item>
  </Form>
);

const RLEnvConfig = () => {
  const [configs, setConfigs] = useState([]);
  const [activeVersion, setActiveVersion] = useState(null);
  const [currentConfig, setCurrentConfig] = useState(null);
  const [loading, setLoading] = useState(false);
  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [copyModalVisible, setCopyModalVisible] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchConfigs();
  }, []);

  const fetchConfigs = async () => {
    setLoading(true);
    try {
      const response = await axios.get('/api/rl_config/list');
      setConfigs(response.data.data);
      const activeConfig = response.data.data.find(c => c.active);
      if (activeConfig) {
        setActiveVersion(activeConfig.version);
        fetchConfigDetail(activeConfig.version);
      }
    } catch (error) {
      message.error('获取配置列表失败');
    }
    setLoading(false);
  };

  const fetchConfigDetail = async (version) => {
    try {
      const response = await axios.get(`/api/rl_config/detail/${version}`);
      setCurrentConfig(response.data.data);
    } catch (error) {
      message.error('获取配置详情失败');
    }
  };

  const handleCreateConfig = async (values) => {
    try {
      await axios.post('/api/rl_config/create', {
        version: values.version,
        config: {
          description: values.description,
          ...currentConfig
        }
      });
      message.success('创建成功');
      setCreateModalVisible(false);
      fetchConfigs();
    } catch (error) {
      message.error('创建失败');
    }
  };

  const handleCopyConfig = async (values) => {
    try {
      await axios.post('/api/rl_config/copy', {
        source_version: activeVersion,
        target_version: values.version
      });
      message.success('复制成功');
      setCopyModalVisible(false);
      fetchConfigs();
    } catch (error) {
      message.error('复制失败');
    }
  };

  const handleDeleteConfig = async (version) => {
    try {
      await axios.delete(`/api/rl_config/delete/${version}`);
      message.success('删除成功');
      if (version === activeVersion) {
        setActiveVersion(null);
        setCurrentConfig(null);
      }
      fetchConfigs();
    } catch (error) {
      message.error('删除失败');
    }
  };

  const handleConfigSelect = async (version) => {
    setActiveVersion(version);
    fetchConfigDetail(version);
    try {
      await axios.post(`/api/rl_config/activate/${version}`);
    } catch (error) {
      message.error('激活配置失败');
    }
  };

  const handleConfigChange = async (section, field, value) => {
    const newConfig = {
      ...currentConfig,
      [section]: {
        ...currentConfig[section],
        [field]: value
      }
    };
    setCurrentConfig(newConfig);
    try {
      await axios.put(`/api/rl_config/update/${activeVersion}`, newConfig);
    } catch (error) {
      message.error('更新失败');
    }
  };

  if (loading) {
    return <Spin />;
  }

  return (
    <Layout style={{ height: '100%' }}>
      <Sider width={300} theme="light">
        <div style={{ padding: '16px' }}>
          <Button 
            type="primary" 
            icon={<PlusOutlined />}
            onClick={() => setCreateModalVisible(true)}
            style={{ marginBottom: '16px', width: '100%' }}
          >
            创建配置
          </Button>
          <ConfigList
            configs={configs}
            activeVersion={activeVersion}
            onSelect={handleConfigSelect}
            onCopy={() => setCopyModalVisible(true)}
            onDelete={handleDeleteConfig}
          />
        </div>
      </Sider>
      <Content style={{ padding: '24px' }}>
        {currentConfig ? (
          <Tabs defaultActiveKey="1">
            <TabPane tab="数据设置" key="1">
              <DataSettingsForm
                config={currentConfig.data_settings}
                onChange={(field, value) => handleConfigChange('data_settings', field, value)}
              />
            </TabPane>
            <TabPane tab="账户设置" key="2">
              <AccountSettingsForm
                config={currentConfig.account_settings}
                onChange={(field, value) => handleConfigChange('account_settings', field, value)}
              />
            </TabPane>
            <TabPane tab="动作空间" key="3">
              <ActionSpaceForm
                config={currentConfig.action_space}
                onChange={(field, value) => handleConfigChange('action_space', field, value)}
              />
            </TabPane>
            <TabPane tab="奖励设置" key="4">
              <RewardSettingsForm
                config={currentConfig.reward_settings}
                onChange={(field, value) => handleConfigChange('reward_settings', field, value)}
              />
            </TabPane>
            <TabPane tab="训练参数" key="5">
              <TrainingParamsForm
                config={currentConfig.training_params}
                onChange={(field, value) => handleConfigChange('training_params', field, value)}
              />
            </TabPane>
          </Tabs>
        ) : (
          <div>请选择一个配置版本</div>
        )}
      </Content>

      <Modal
        title="创建新配置"
        visible={createModalVisible}
        onCancel={() => setCreateModalVisible(false)}
        onOk={() => form.submit()}
      >
        <Form form={form} onFinish={handleCreateConfig}>
          <Form.Item
            name="version"
            label="版本号"
            rules={[{ required: true }]}
          >
            <Input />
          </Form.Item>
          <Form.Item
            name="description"
            label="描述"
            rules={[{ required: true }]}
          >
            <Input.TextArea />
          </Form.Item>
        </Form>
      </Modal>

      <Modal
        title="复制配置"
        visible={copyModalVisible}
        onCancel={() => setCopyModalVisible(false)}
        onOk={() => form.submit()}
      >
        <Form form={form} onFinish={handleCopyConfig}>
          <Form.Item
            name="version"
            label="新版本号"
            rules={[{ required: true }]}
          >
            <Input />
          </Form.Item>
        </Form>
      </Modal>
    </Layout>
  );
};

export default RLEnvConfig; 