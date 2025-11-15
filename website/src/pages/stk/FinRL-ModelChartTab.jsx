import React, { useState, useEffect } from 'react';
import { Card, Typography, Divider, Button, Table, Descriptions, Image, Row, Col } from 'antd';
import axios from 'axios';

const { Title, Paragraph } = Typography;
const { Group: ButtonGroup } = Button;

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

const TAB_LIST = [
  { key: 'summary', label: '結構' },
  { key: 'structure_image', label: '結構圖' },
  { key: 'weights', label: '權重' },
  { key: 'config', label: '配置' },
];

const FinRLModelChartTab = ({ selectedModel }) => {
  const [modelInfo, setModelInfo] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('summary');

  // 進入頁面或 selectedModel 變動時自動查詢
  useEffect(() => {
    if (!selectedModel) {
      setModelInfo(null);
      return;
    }
    setLoading(true);
    axios
      .get(`${API_BASE_URL}/api/rl_data/show_model/${selectedModel}`)
      .then(response => {
        if (response.data.status === 'success') {
          setModelInfo(response.data);
        } else {
          setModelInfo(null);
        }
      })
      .catch(() => setModelInfo(null))
      .finally(() => setLoading(false));
  }, [selectedModel]);

  // 權重資訊表格欄位
  const weightColumns = [
    { title: '層名稱', dataIndex: 'layer', key: 'layer' },
    { title: '權重形狀', dataIndex: 'weight_shape', key: 'weight_shape', render: arr => arr.map(s => JSON.stringify(s)).join(', ') },
    { title: '均值', dataIndex: 'weight_mean', key: 'weight_mean', render: arr => arr.map(v => v.toFixed(4)).join(', ') },
    { title: '標準差', dataIndex: 'weight_std', key: 'weight_std', render: arr => arr.map(v => v.toFixed(4)).join(', ') },
  ];

  // 根據 activeTab 顯示內容
  const renderTabContent = () => {
    if (!modelInfo) return null;
    switch (activeTab) {
      case 'summary':
        return (
          <>
            <Title level={5}>模型結構</Title>
            <pre style={{ maxHeight: 600, overflow: 'auto', background: '#f6f6f6' }}>
              {modelInfo.summary || '無結構資訊'}
            </pre>
          </>
        );
      case 'structure_image':
        return (
          <>
            <Title level={5}>模型結構圖</Title>
            {modelInfo.structure_image ? (
              <Image
                src={modelInfo.structure_image}
                alt="模型結構圖"
                style={{ maxWidth: '50%', background: '#fff', padding: 8 }}
              />
            ) : (
              <Paragraph type="secondary">無結構圖</Paragraph>
            )}
          </>
        );
      case 'weights':
        return (
          <>
            <Title level={5}>模型權重資訊</Title>
            <Table
              dataSource={modelInfo.weights || []}
              columns={weightColumns}
              rowKey="layer"
              size="small"
              pagination={false}
              style={{ marginBottom: 4 }}
              scroll={{ y: 500 }}
            />
          </>
        );
      case 'config':
        return (
          <>
            <Title level={5}>模型配置</Title>
            {modelInfo.config ? (
              <Descriptions bordered size="small" column={1}>
                {Object.entries(modelInfo.config).map(([key, value]) => (
                  <Descriptions.Item label={key} key={key}>
                    <pre style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-all', margin: 0 }}>
                      {typeof value === 'object' ? JSON.stringify(value, null, 2) : String(value)}
                    </pre>
                  </Descriptions.Item>
                ))}
              </Descriptions>
            ) : (
              <Paragraph type="secondary">無配置資訊</Paragraph>
            )}
          </>
        );
      default:
        return null;
    }
  };

  return (
    <div style={{ height: '80vh', overflowY: 'auto' }}>
      <Card loading={loading}>
        <div
          style={{
            position: 'sticky',
            top: 0,
            zIndex: 10,
            background: '#fff',
            paddingBottom: 12,
            marginBottom: 12,
          }}
        >
          <ButtonGroup>
            {TAB_LIST.map(tab => (
              <Button
                key={tab.key}
                type={activeTab === tab.key ? 'primary' : 'default'}
                onClick={() => setActiveTab(tab.key)}
              >
                {tab.label}
              </Button>
            ))}
          </ButtonGroup>
        </div>
        <Row>
          <Col span={24}>
            {modelInfo ? (
              renderTabContent()
            ) : (
              <Paragraph type="secondary">
                {selectedModel ? '查無資料' : '請先選擇模型'}
              </Paragraph>
            )}
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default FinRLModelChartTab;

