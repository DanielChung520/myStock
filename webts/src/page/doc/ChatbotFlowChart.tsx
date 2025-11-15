import React, { useCallback, useState, useEffect } from 'react';
import ReactFlow, {
  addEdge,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  Handle,
  Position,
  useReactFlow,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { Card, Typography, Tag, Space, Button, Modal } from 'antd';
import { 
  MessageOutlined, 
  DatabaseOutlined, 
  CloudOutlined,
  RobotOutlined,
  HistoryOutlined,
  FileTextOutlined,
  SyncOutlined,
  ApiOutlined,
  UserOutlined,
  SettingOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';

const { Title, Text } = Typography;

// 自定義CSS樣式來強制覆蓋React Flow的默認樣式
const customStyles = `
  .react-flow__handle {
    position: absolute !important;
    width: 8px !important;
    height: 8px !important;
    background: #555 !important;
    border: 2px solid #fff !important;
    border-radius: 50% !important;
    box-shadow: 0 0 4px rgba(0,0,0,0.3) !important;
    cursor: crosshair !important;
    z-index: 10 !important;
  }
  
  .react-flow__handle:hover {
    background: #1890ff !important;
    transform: scale(1.2) !important;
  }
`;

// 注入自定義樣式
if (typeof document !== 'undefined') {
  const styleElement = document.createElement('style');
  styleElement.textContent = customStyles;
  document.head.appendChild(styleElement);
}

// 子流程數據
const subFlowData = {
  context: {
    title: '上下文管理子流程',
    description: '詳細的上下文處理和管理流程',
    steps: [
      {
        title: '對話歷史檢索',
        description: '從數據庫獲取最近的對話記錄',
        details: ['檢索最近3-5筆對話', '過濾無關對話', '按時間排序']
      },
      {
        title: '記憶檢索請求',
        description: '向記憶管理請求相關記憶',
        details: ['發送查詢請求到記憶管理', '等待記憶檢索結果', '接收相關記憶摘要']
      },
      {
        title: 'System Prompt 組裝',
        description: '構建系統提示詞',
        details: ['插入角色設定', '添加任務指令', '包含上下文限制', '整合記憶摘要']
      },
      {
        title: '上下文長度控制',
        description: '確保上下文在模型限制內',
        details: ['計算token數量', '截斷過長內容', '保留重要信息']
      },
      {
        title: '記憶更新通知',
        description: '通知記憶管理更新對話內容',
        details: ['發送對話摘要到記憶管理', '更新記憶索引', '觸發記憶歸檔']
      }
    ]
  },
  memory: {
    title: '記憶管理子流程',
    description: '詳細的記憶存儲和檢索流程',
    steps: [
      {
        title: '接收上下文查詢',
        description: '接收來自上下文管理的查詢請求',
        details: ['解析查詢參數', '提取關鍵詞', '計算相似度閾值']
      },
      {
        title: '向量相似度搜索',
        description: '在向量數據庫中搜索相關記憶',
        details: ['使用embedding模型', '計算向量相似度', '返回Top-K結果']
      },
      {
        title: '記憶摘要生成',
        description: '為相關記憶生成摘要',
        details: ['使用LLM生成摘要', '提取核心觀點', '保留關鍵細節']
      },
      {
        title: '返回記憶結果',
        description: '將檢索到的記憶返回給上下文管理',
        details: ['格式化記憶摘要', '添加相關性分數', '發送回上下文管理']
      },
      {
        title: '接收對話更新',
        description: '接收來自上下文管理的對話更新',
        details: ['接收對話摘要', '分析重要性', '決定是否存儲']
      },
      {
        title: '記憶存儲處理',
        description: '將新的對話內容存儲到記憶系統',
        details: ['生成語義摘要', '向量化處理', '存儲到向量數據庫', '更新索引']
      }
    ]
  }
};

// API文檔模態框組件
const ApiDocModal = ({ visible, onClose }: any) => {
  return (
    <Modal
      title="Chat Routes API 文檔"
      open={visible}
      onCancel={onClose}
      footer={null}
      width="95%"
      style={{ top: 10 }}
      styles={{
        body: { 
          height: '85vh', 
          padding: '0',
          overflow: 'hidden'
        }
      }}
    >
      <iframe
        src="/chat_routes_api.html"
        style={{
          width: '100%',
          height: '100%',
          border: 'none',
          borderRadius: '8px'
        }}
        title="Chat Routes API Documentation"
      />
    </Modal>
  );
};

// 子流程詳情組件
const SubFlowDetail = ({ visible, onClose, flowType }: any) => {
  const data = subFlowData[flowType as keyof typeof subFlowData];
  
  if (!data) return null;

  return (
    <Modal
      title={data.title}
      open={visible}
      onCancel={onClose}
      footer={null}
      width={800}
      style={{ top: 20 }}
    >
      <div style={{ maxHeight: '70vh', overflow: 'auto' }}>
        <Text style={{ display: 'block', marginBottom: '20px', color: '#666' }}>
          {data.description}
        </Text>
        {data.steps.map((step, index) => (
          <Card
            key={index}
            size="small"
            style={{
              marginBottom: '16px',
              border: '1px solid #e8e8e8',
              borderRadius: '8px'
            }}
            styles={{
              body: { padding: '12px' }
            }}
          >
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: '12px' }}>
              <div style={{
                width: '24px',
                height: '24px',
                borderRadius: '50%',
                backgroundColor: '#1890ff',
                color: 'white',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '12px',
                fontWeight: 'bold',
                flexShrink: 0,
                marginTop: '2px'
              }}>
                {index + 1}
              </div>
              <div style={{ flex: 1 }}>
                <Title level={5} style={{ margin: '0 0 8px 0', fontSize: '16px' }}>
                  {step.title}
                </Title>
                <Text style={{ color: '#666', marginBottom: '12px', display: 'block' }}>
                  {step.description}
                </Text>
                <div style={{ backgroundColor: '#f5f5f5', padding: '8px', borderRadius: '4px' }}>
                  <Text strong style={{ fontSize: '12px', color: '#333' }}>詳細步驟：</Text>
                  <ul style={{ margin: '4px 0 0 0', paddingLeft: '16px', fontSize: '12px' }}>
                    {step.details.map((detail, detailIndex) => (
                      <li key={detailIndex} style={{ marginBottom: '2px' }}>{detail}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </Modal>
  );
};

// 主流程節點組件
const MainFlowNode = ({ data }: any) => {
  const getIcon = () => {
    switch (data.type) {
      case 'user':
        return <UserOutlined style={{ fontSize: '24px', color: '#eb2f96' }} />;
      case 'api':
        return <ApiOutlined style={{ fontSize: '24px', color: '#1890ff' }} />;
      case 'chat':
        return <MessageOutlined style={{ fontSize: '24px', color: '#52c41a' }} />;
      case 'ai':
        return <RobotOutlined style={{ fontSize: '24px', color: '#13c2c2' }} />;
      case 'response':
        return <SyncOutlined style={{ fontSize: '24px', color: '#fa8c16' }} />;
      default:
        return <FileTextOutlined style={{ fontSize: '24px', color: '#666' }} />;
    }
  };

  const getColor = () => {
    switch (data.type) {
      case 'user':
        return '#fff0f6';
      case 'api':
        return '#e6f7ff';
      case 'chat':
        return '#f6ffed';
      case 'ai':
        return '#e6fffb';
      case 'response':
        return '#fff7e6';
      default:
        return '#f5f5f5';
    }
  };

  return (
    <div style={{ position: 'relative' }}>
      {/* 左側連接點 */}
      <Handle
        type="target"
        position={Position.Left}
        id="left"
        style={{ 
          background: '#555',
          width: '8px',
          height: '8px',
          border: '2px solid #fff',
          boxShadow: '0 0 4px rgba(0,0,0,0.3)'
        }}
      />
      
      {/* 右側連接點 */}
      <Handle
        type="source"
        position={Position.Right}
        id="right"
        style={{ 
          background: '#555',
          width: '8px',
          height: '8px',
          border: '2px solid #fff',
          boxShadow: '0 0 4px rgba(0,0,0,0.3)'
        }}
      />
      
      {/* 右側上方連接點 - 用於發送到API */}
      <Handle
        type="source"
        position={Position.Right}
        id="right-top"
        style={{ 
          background: '#555',
          width: '8px',
          height: '8px',
          border: '2px solid #fff',
          boxShadow: '0 0 4px rgba(0,0,0,0.3)',
          top: '25%'
        }}
      />

      {/* 右側下方連接點 - 用於接收API返回 */}
      <Handle
        type="target"
        position={Position.Right}
        id="right-bottom-api-response"
        style={{ 
          right: '-4px',
          bottom: '20%',
          top: 'auto'
        }}
      />
      
      {/* 下方中央連接點 - 用於連接到API */}
      <Handle
        type="source"
        position={Position.Bottom}
        id="bottom-center"
        style={{ 
          background: '#555',
          width: '8px',
          height: '8px',
          border: '2px solid #fff',
          boxShadow: '0 0 4px rgba(0,0,0,0.3)',
          left: '50%',
          bottom: '-4px'
        }}
      />
      
      {/* 上方連接點 - 只有聊天室主流程需要 */}
      {data.type === 'chat' && (
        <>
          {/* 左側上方連接點 */}
          <Handle
            type="source"
            position={Position.Top}
            id="top-left"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              left: '25%',
              top: '-4px'
            }}
          />
          {/* 中間上方連接點 */}
          <Handle
            type="source"
            position={Position.Top}
            id="top-center"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              left: '50%',
              top: '-4px'
            }}
          />
          {/* 右側上方連接點 */}
          <Handle
            type="target"
            position={Position.Top}
            id="top-right"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              left: '75%',
              top: '-4px'
            }}
          />
        </>
      )}

      {/* 下方中央連接點 - 只有API節點需要 */}
      {data.type === 'api' && (
        <>
          <Handle
            type="target"
            position={Position.Bottom}
            id="bottom-center"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              left: '50%',
              bottom: '-4px'
            }}
          />
          {/* 左側上方連接點 - 用於接收來自user的請求 */}
          <Handle
            type="target"
            position={Position.Left}
            id="left-top"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              top: '25%'
            }}
          />
          {/* 左側下方連接點 - 用於返回給user */}
          <Handle
            type="source"
            position={Position.Left}
            id="left-bottom-user-response"
            style={{ 
              left: '-4px',
              bottom: '25%',
              top: 'auto'
            }}
          />
        </>
      )}
      
      <Card
        size="small"
        style={{
          width: 180,
          border: '2px solid #d9d9d9',
          borderRadius: '8px',
          backgroundColor: getColor(),
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
          cursor: data.type === 'api' ? 'pointer' : 'default',
          transition: 'all 0.3s ease',
        }}
        styles={{
          body: { padding: '12px' }
        }}
        onMouseEnter={(e) => {
          if (data.type === 'api') {
            e.currentTarget.style.transform = 'scale(1.05)';
            e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.2)';
          }
        }}
        onMouseLeave={(e) => {
          if (data.type === 'api') {
            e.currentTarget.style.transform = 'scale(1)';
            e.currentTarget.style.boxShadow = '0 2px 8px rgba(0,0,0,0.1)';
          }
        }}
      >
        <Space direction="vertical" size="small" style={{ width: '100%' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            {getIcon()}
            <Title level={5} style={{ margin: 0, fontSize: '14px' }}>
              {data.label}
            </Title>
          </div>
          <Text type="secondary" style={{ fontSize: '12px' }}>
            {data.description}
          </Text>
          <Tag color="blue" style={{ fontSize: '10px' }}>
            {data.type.toUpperCase()}
          </Tag>
          {data.type === 'api' && (
            <Button 
              size="small" 
              type="dashed" 
              style={{ fontSize: '10px', height: '24px' }}
            >
              查看API文檔
            </Button>
          )}
        </Space>
      </Card>
    </div>
  );
};

// 子流程節點組件
const SubFlowNode = ({ data, onClick }: any) => {
  const getIcon = () => {
    switch (data.type) {
      case 'context':
        return <HistoryOutlined style={{ fontSize: '24px', color: '#1890ff' }} />;
      case 'memory':
        return <DatabaseOutlined style={{ fontSize: '24px', color: '#722ed1' }} />;
      default:
        return <SettingOutlined style={{ fontSize: '24px', color: '#666' }} />;
    }
  };

  const getColor = () => {
    switch (data.type) {
      case 'context':
        return '#e6f7ff';
      case 'memory':
        return '#f9f0ff';
      default:
        return '#f5f5f5';
    }
  };

  return (
    <div style={{ position: 'relative' }}>
      {/* 左側連接點 - 只有上下文管理需要 */}
      {data.type === 'context' && (
        <Handle
          type="target"
          position={Position.Left}
          style={{ 
            background: '#555',
            width: '8px',
            height: '8px',
            border: '2px solid #fff',
            boxShadow: '0 0 4px rgba(0,0,0,0.3)'
          }}
        />
      )}
      
      {/* 右側連接點 - 只有上下文管理需要 */}
      {data.type === 'context' && (
        <>
          {/* 右側連接點 - 用於返回給主流程 */}
          <Handle
            type="source"
            position={Position.Right}
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)'
            }}
          />
          {/* 右側上方連接點 - 用於發送到記憶管理 */}
          <Handle
            type="source"
            position={Position.Right}
            id="right-top"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              top: '25%'
            }}
          />
        </>
      )}

      {/* 左側下方連接點 */}
      {data.type === 'context' && (
        <>
          <Handle
            type="target"
            position={Position.Bottom}
            id="bottom-left"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              left: '25%',
              bottom: '-4px'
            }}
          />
          {/* 右側下方連接點 - 用於返回給主流程 */}
          <Handle
            type="source"
            position={Position.Bottom}
            id="bottom-right"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              left: '75%',
              bottom: '-4px'
            }}
          />
          {/* 右側下方連接點 - 用於接收記憶管理返回 */}
          <Handle
            type="target"
            position={Position.Right}
            id="right-bottom-memory-response"
            style={{ 
              right: '-4px',
              bottom: '-4px',
              top: 'auto'
            }}
          />
        </>
      )}

      {/* 記憶管理節點的連接點 */}
      {data.type === 'memory' && (
        <>
          {/* 左側上方連接點 - 接收來自上下文管理的請求 */}
          <Handle
            type="target"
            position={Position.Left}
            id="left-top"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              top: '25%'
            }}
          />
          {/* 左側下方連接點 - 返回結果給上下文管理 */}
          <Handle
            type="source"
            position={Position.Left}
            id="left-bottom"
            style={{ 
              left: '-4px',
              bottom: '25%',
              top: 'auto'
            }}
          />
        </>
      )}
      
      <Card
        size="small"
        style={{
          width: 160,
          border: '2px dashed #d9d9d9',
          borderRadius: '8px',
          backgroundColor: getColor(),
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
          cursor: 'pointer',
          transition: 'all 0.3s ease',
        }}
        styles={{
          body: { padding: '12px' }
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.transform = 'scale(1.05)';
          e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.2)';
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.transform = 'scale(1)';
          e.currentTarget.style.boxShadow = '0 2px 8px rgba(0,0,0,0.1)';
        }}
      >
        <Space direction="vertical" size="small" style={{ width: '100%' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            {getIcon()}
            <Title level={5} style={{ margin: 0, fontSize: '13px' }}>
              {data.label}
            </Title>
          </div>
          <Text type="secondary" style={{ fontSize: '11px' }}>
            {data.description}
          </Text>
          <Button 
            size="small" 
            type="dashed" 
            style={{ fontSize: '10px', height: '24px' }}
          >
            {data.type === 'context' ? '查看子流程' : '點擊查看詳情'}
          </Button>
        </Space>
      </Card>
    </div>
  );
};

const nodeTypes = {
  mainFlow: MainFlowNode,
  subFlow: SubFlowNode,
};

const ChatbotFlowChart: React.FC = () => {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [subFlowVisible, setSubFlowVisible] = useState(false);
  const [currentSubFlow, setCurrentSubFlow] = useState('');
  const [apiDocVisible, setApiDocVisible] = useState(false);
  const navigate = useNavigate();

  // 初始化節點和邊
  React.useEffect(() => {
    const initialNodes = [
      {
        id: 'user',
        type: 'mainFlow',
        position: { x: 50, y: 200 },
        data: {
          type: 'user',
          label: '前端用戶輸入',
          description: '用戶在聊天界面輸入問題'
        },
      },
      {
        id: 'api',
        type: 'mainFlow',
        position: { x: 300, y: 185 },
        data: {
          type: 'api',
          label: '呼叫API',
          description: '前端發送請求到後端API',
          onClick: () => setApiDocVisible(true)
        },
      },
      {
        id: 'chat',
        type: 'mainFlow',
        position: { x: 550, y: 200 },
        data: {
          type: 'chat',
          label: '聊天室主流程',
          description: '核心聊天處理邏輯'
        },
      },
      {
        id: 'ai',
        type: 'mainFlow',
        position: { x: 800, y: 200 },
        data: {
          type: 'ai',
          label: 'AI回應生成',
          description: '生成AI回應內容'
        },
      },
      {
        id: 'response',
        type: 'mainFlow',
        position: { x: 1050, y: 200 },
        data: {
          type: 'response',
          label: '返回前端',
          description: '將回應返回給前端用戶'
        },
      },
      // 子流程節點
      {
        id: 'context',
        type: 'subFlow',
        position: { x: 560, y: 10 },
        data: {
          type: 'context',
          label: '上下文管理',
          description: 'AI Context Management'
        },
      },
      {
        id: 'memory',
        type: 'subFlow',
        position: { x: 850, y: 10 },
        data: {
          type: 'memory',
          label: '記憶管理',
          description: '管理長期記憶和向量存儲'
        },
      },
    ];

    const initialEdges = [
      {
        id: 'user-api',
        source: 'user',
        target: 'api',
        sourceHandle: 'right-top',
        targetHandle: 'left-top',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#1890ff', strokeWidth: 3 },
        label: '用戶請求',
      },
      {
        id: 'api-user',
        source: 'api',
        target: 'user',
        sourceHandle: 'left-bottom-user-response',
        targetHandle: 'right-bottom-api-response',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#52c41a', strokeWidth: 2, strokeDasharray: '5,5' },
        label: 'API回應',
        labelStyle: { fill: '#52c41a', fontWeight: 600 },
        labelBgStyle: { fill: '#fff', fillOpacity: 0.8 },
        labelBgPadding: [4, 4] as [number, number],
        labelBgBorderRadius: 4,
      },
      {
        id: 'api-chat',
        source: 'api',
        target: 'chat',
        sourceHandle: 'right',
        targetHandle: 'left',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#52c41a', strokeWidth: 3 },
        label: 'API調用',
      },
      {
        id: 'chat-ai',
        source: 'chat',
        target: 'ai',
        sourceHandle: 'right',
        targetHandle: 'left',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#fa8c16', strokeWidth: 3 },
        label: '處理完成',
      },
      {
        id: 'ai-response',
        source: 'ai',
        target: 'response',
        sourceHandle: 'right',
        targetHandle: 'left',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#722ed1', strokeWidth: 3 },
        label: 'AI回應',
      },
      {
        id: 'response-api',
        source: 'response',
        target: 'api',
        sourceHandle: 'bottom-center',
        targetHandle: 'bottom-center',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#eb2f96', strokeWidth: 2, strokeDasharray: '5,5' },
        label: '循環處理',
        labelStyle: { fill: '#eb2f96', fontWeight: 600 },
        labelBgStyle: { fill: '#fff', fillOpacity: 0.8 },
        labelBgPadding: [4, 4] as [number, number],
        labelBgBorderRadius: 4,
      },
      // 子流程連接 - 只保留上下文管理與主流程的連接
      {
        id: 'chat-context-request',
        source: 'chat',
        target: 'context',
        sourceHandle: 'top-left',
        targetHandle: 'bottom-left',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#13c2c2', strokeWidth: 2, strokeDasharray: '5,5' },
        label: '請求上下文',
        labelStyle: { fill: '#13c2c2', fontWeight: 600 },
        labelBgStyle: { fill: '#fff', fillOpacity: 0.8 },
        labelBgPadding: [4, 4] as [number, number],
        labelBgBorderRadius: 4,
      },
      {
        id: 'context-chat-response',
        source: 'context',
        target: 'chat',
        sourceHandle: 'bottom-right',
        targetHandle: 'top-right',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#52c41a', strokeWidth: 2, strokeDasharray: '5,5' },
        label: '返回上下文',
        labelStyle: { fill: '#52c41a', fontWeight: 600 },
        labelBgStyle: { fill: '#fff', fillOpacity: 0.8 },
        labelBgPadding: [4, 4] as [number, number],
        labelBgBorderRadius: 4,
      },
      // 記憶管理與上下文管理的交互
      {
        id: 'context-memory',
        source: 'context',
        target: 'memory',
        sourceHandle: 'right-top',
        targetHandle: 'left-top',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#fa541c', strokeWidth: 2, strokeDasharray: '3,3' },
        label: '記憶檢索',
      },
      {
        id: 'memory-context',
        source: 'memory',
        target: 'context',
        sourceHandle: 'left-bottom',
        targetHandle: 'right-bottom-memory-response',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#a0d911', strokeWidth: 2, strokeDasharray: '3,3' },
        label: '上下文更新',
      },
    ];

    console.log('初始化節點:', initialNodes);
    console.log('初始化連接線:', initialEdges);
    
    // 調試連接線配置
    console.log('上下文返回連接線配置:', {
      id: 'context-chat-response',
      source: 'context',
      target: 'chat',
      sourceHandle: 'bottom-right',
      targetHandle: 'top-right'
    });
    
    console.log('記憶管理連接線配置:', {
      'context-memory': {
        source: 'context',
        target: 'memory',
        sourceHandle: 'right-top',
        targetHandle: 'left-top'
      },
      'memory-context': {
        source: 'memory',
        target: 'context',
        sourceHandle: 'left-bottom',
        targetHandle: 'right-bottom-memory-response'
      }
    });
    
    // 檢查連接點定義
    console.log('連接點檢查:', {
      'context.right-bottom': 'target (接收記憶管理返回)',
      'memory.left-bottom': 'source (返回給上下文管理)'
    });
    
    console.log('API回應連接線檢查:', {
      'api-user': {
        source: 'api',
        target: 'user',
        sourceHandle: 'left-bottom-user-response',
        targetHandle: 'right-bottom-api-response'
      }
    });
    
    console.log('連接點位置檢查:', {
      'api.left-bottom-user-response': 'left: -4px, bottom: 25%',
      'user.right-bottom-api-response': 'right: -4px, bottom: 20%'
    });
    
    setNodes(initialNodes);
    setEdges(initialEdges);
  }, []);

  const onConnect = useCallback(
    (params: any) => setEdges((eds) => addEdge(params, eds)),
    [setEdges],
  );

  const handleSubFlowClick = useCallback((flowType: string) => {
    console.log('handleSubFlowClick called with:', flowType);
    if (flowType === 'context') {
      // 跳轉到上下文管理子流程頁面
      console.log('Navigating to /doc/icm');
      navigate('/doc/icm');
    } else {
      // 其他子流程顯示模態框
      setCurrentSubFlow(flowType);
      setSubFlowVisible(true);
    }
  }, [navigate]);

  // 處理節點點擊事件
  const onNodeClick = useCallback((event: any, node: any) => {
    console.log('Node clicked:', node);
    if (node.data?.type === 'api') {
      console.log('API node clicked, opening modal');
      setApiDocVisible(true);
    } else if (node.type === 'subFlow') {
      console.log('SubFlow node clicked:', node.data?.type);
      handleSubFlowClick(node.data?.type);
    }
  }, [handleSubFlowClick]);

  // 更新節點數據以包含點擊處理器
  const nodesWithHandlers = nodes.map(node => {
    // 保持API節點的點擊處理函數
    if (node.data?.type === 'api') {
      return {
        ...node,
        data: {
          ...node.data,
          onClick: () => setApiDocVisible(true),
        }
      };
    }
    return node;
  });

  return (
    <div style={{ width: '100%', height: '80vh' }}>
      <div style={{ 
        padding: '20px', 
        backgroundColor: '#f0f2f5', 
        borderRadius: '8px',
        marginBottom: '20px'
      }}>
        <Title level={2} style={{ textAlign: 'center', marginBottom: '10px' }}>
          聊天機器人系統流程圖
        </Title>
        <div style={{ textAlign: 'center' }}>
          <Button 
            type="primary" 
            onClick={() => {
              console.log('Test navigation to ICM');
              navigate('/doc/icm');
            }}
            style={{ marginRight: '10px' }}
          >
            測試跳轉到ICM
          </Button>
        </div>
      </div>
      
      <div style={{ 
        border: '1px solid #d9d9d9', 
        borderRadius: '8px', 
        overflow: 'hidden',
        height: 'calc(100% - 120px)'
      }}>
        <ReactFlow
          nodes={nodesWithHandlers}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          nodeTypes={nodeTypes}
          fitView
          fitViewOptions={{ padding: 0.2 }}
          attributionPosition="bottom-left"
          style={{ backgroundColor: '#fafafa' }}
          defaultEdgeOptions={{
            type: 'smoothstep',
            animated: true,
            style: { strokeWidth: 3 }
          }}
          nodesDraggable={false}
          nodesConnectable={false}
          elementsSelectable={true}
          deleteKeyCode="Delete"
          onNodeClick={onNodeClick}
        >
          <Controls />
          <MiniMap 
            nodeStrokeColor={(n: any) => {
              if (n.type === 'mainFlow') return '#1890ff';
              if (n.type === 'subFlow') return '#722ed1';
              return '#eee';
            }}
            nodeColor={(n: any) => {
              if (n.data?.type === 'ai') return '#13c2c2';
              if (n.data?.type === 'user') return '#eb2f96';
              return '#fff';
            }}
            nodeBorderRadius={2}
          />
          <Background color="#aaa" gap={16} />
        </ReactFlow>
      </div>

      <SubFlowDetail 
        visible={subFlowVisible}
        onClose={() => setSubFlowVisible(false)}
        flowType={currentSubFlow}
      />

      <ApiDocModal 
        visible={apiDocVisible}
        onClose={() => setApiDocVisible(false)}
      />
    </div>
  );
};

export default ChatbotFlowChart; 