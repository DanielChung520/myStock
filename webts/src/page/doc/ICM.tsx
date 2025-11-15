import React, { useState, useCallback, useMemo } from 'react';
import ReactFlow, {
  Handle,
  Position,
  useNodesState,
  useEdgesState,
  addEdge,
  Background,
  Controls,
  MiniMap,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { Card, Typography, Button, Space, Tooltip } from 'antd';
import { 
  SaveOutlined, 
  DatabaseOutlined, 
  HistoryOutlined, 
  SearchOutlined, 
  FileTextOutlined,
  RobotOutlined,
  UserOutlined,
  ArrowLeftOutlined,
  CheckCircleOutlined,
  BranchesOutlined,
  SyncOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';

const { Title, Text } = Typography;

// 用戶提問流程節點組件
const UserFlowNode = ({ data }: any) => {
  const getIcon = () => {
    switch (data.step) {
      case 'extract':
        return <HistoryOutlined style={{ fontSize: '20px', color: '#722ed1' }} />;
      case 'search':
        return <SearchOutlined style={{ fontSize: '20px', color: '#fa8c16' }} />;
      case 'combine':
        return <FileTextOutlined style={{ fontSize: '20px', color: '#eb2f96' }} />;
      default:
        return <CheckCircleOutlined style={{ fontSize: '20px', color: '#52c41a' }} />;
    }
  };

  // 根據步驟類型調整寬度
  const getWidth = () => {
    return data.step === 'combine' ? 200 : 140; // 組合prompt節點寬度增加25%
  };

  return (
    <div style={{ position: 'relative' }}>
      {/* 連接點 */}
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
      
      <Card
        size="small"
        style={{
          width: getWidth(),
          border: '2px solid #1890ff',
          borderRadius: '8px',
          backgroundColor: '#e6f7ff',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        }}
        styles={{
          body: { padding: '12px' }
        }}
      >
        <div style={{ textAlign: 'center' }}>
          {getIcon()}
          <div style={{ marginTop: '8px' }}>
            <Text strong style={{ fontSize: '12px', display: 'block' }}>
              {data.label}
            </Text>
            <Tooltip title={data.tooltip} placement="top">
              <Text type="secondary" style={{ fontSize: '10px', cursor: 'help' }}>
                {data.description}
              </Text>
            </Tooltip>
          </div>
        </div>
      </Card>
    </div>
  );
};

// 儲存記錄節點組件
const SaveNode = ({ data }: any) => {
  return (
    <div style={{ position: 'relative' }}>
      {/* 連接點 */}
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
      
      <div
        style={{
          width: 140,
          border: '2px solid #52c41a',
          borderRadius: '8px',
          backgroundColor: '#f6ffed',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
          padding: '12px',
          cursor: 'help',
        }}
        title="儲存到目錄ai/data/history/<user>.json"
      >
        <div style={{ textAlign: 'center' }}>
          <SaveOutlined style={{ fontSize: '20px', color: '#52c41a' }} />
          <div style={{ marginTop: '8px' }}>
            <Text type="secondary" style={{ fontSize: '10px' }}>
            記錄儲存到目錄ai/data/history/
            </Text>
          </div>
        </div>
      </div>
    </div>
  );
};

// 異步處理節點組件
const AsyncNode = ({ data }: any) => {
  return (
    <div style={{ position: 'relative' }}>
      {/* 連接點 */}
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
      
      <div
        style={{
          width: 100,
          height: 100,
          borderRadius: '50%',
          border: '2px solid #fa541c',
          backgroundColor: '#fff2e8',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        }}
      >
        <div style={{ textAlign: 'center' }}>
          <SyncOutlined style={{ fontSize: '16px', color: '#fa541c' }} />
          <div style={{ marginTop: '4px' }}>
            <Text strong style={{ fontSize: '10px', display: 'block', color: '#fa541c' }}>
              異步處理
            </Text>
          </div>
        </div>
      </div>
    </div>
  );
};

// 判斷節點組件
const DecisionNode = ({ data }: any) => {
  return (
    <div style={{ position: 'relative' }}>
      {/* 連接點 */}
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
      
      <Card
        size="small"
        style={{
          width: 120,
          border: '2px solid #fa8c16',
          borderRadius: '8px',
          backgroundColor: '#fff7e6',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        }}
        styles={{
          body: { padding: '12px' }
        }}
      >
        <div style={{ textAlign: 'center' }}>
          <BranchesOutlined style={{ fontSize: '20px', color: '#fa8c16' }} />
          <div style={{ marginTop: '8px' }}>
            <Text strong style={{ fontSize: '12px', display: 'block' }}>
              判斷消息類型
            </Text>
            <Text type="secondary" style={{ fontSize: '10px' }}>
              User提問
            </Text>
          </div>
        </div>
      </Card>
    </div>
  );
};

// 開始/結束節點組件
const StartEndNode = ({ data }: any) => {
  return (
    <div style={{ position: 'relative' }}>
      {/* 連接點 */}
      {data.type === 'start' && (
        <>
          <Handle
            type="source"
            position={Position.Right}
            id="main-flow"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              top: '25%'
            }}
          />
          <Handle
            type="source"
            position={Position.Right}
            id="save-flow"
            style={{ 
              background: '#555',
              width: '8px',
              height: '8px',
              border: '2px solid #fff',
              boxShadow: '0 0 4px rgba(0,0,0,0.3)',
              top: '75%'
            }}
          />
        </>
      )}
      {data.type === 'end' && (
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
      
      <Card
        size="small"
        style={{
          width: 80,
          height: 40,
          border: '2px solid #52c41a',
          borderRadius: '20px',
          backgroundColor: '#f6ffed',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        }}
        styles={{
          body: { 
            padding: '8px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            height: '100%'
          }
        }}
      >
        <Text strong style={{ fontSize: '12px', color: '#52c41a' }}>
          {data.type === 'start' ? '開始' : '結束'}
        </Text>
      </Card>
    </div>
  );
};

// 向量化處理節點組件
const VectorizeNode = ({ data }: any) => {
  const getIcon = () => {
    switch (data.step) {
      case 'extract':
        return <HistoryOutlined style={{ fontSize: '20px', color: '#722ed1' }} />;
      case 'vectorize':
        return <DatabaseOutlined style={{ fontSize: '20px', color: '#1890ff' }} />;
      case 'confirm':
        return <CheckCircleOutlined style={{ fontSize: '20px', color: '#52c41a' }} />;
      default:
        return <CheckCircleOutlined style={{ fontSize: '20px', color: '#52c41a' }} />;
    }
  };

  return (
    <div style={{ position: 'relative' }}>
      {/* 連接點 */}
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
      
      <Card
        size="small"
        style={{
          width: 140,
          border: '2px solid #fa541c',
          borderRadius: '8px',
          backgroundColor: '#fff2e8',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        }}
        styles={{
          body: { padding: '12px' }
        }}
      >
        <div style={{ textAlign: 'center' }}>
          {getIcon()}
          <div style={{ marginTop: '8px' }}>
            <Text strong style={{ fontSize: '12px', display: 'block' }}>
              {data.label}
            </Text>
            <Tooltip title={data.tooltip} placement="top">
              <Text type="secondary" style={{ fontSize: '10px', cursor: 'help' }}>
                {data.description}
              </Text>
            </Tooltip>
          </div>
        </div>
      </Card>
    </div>
  );
};

const nodeTypes = {
  userFlow: UserFlowNode,
  decision: DecisionNode,
  startEnd: StartEndNode,
  save: SaveNode,
  async: AsyncNode,
  vectorize: VectorizeNode,
};

const ICM: React.FC = () => {
  const navigate = useNavigate();
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  // 初始化流程圖
  React.useEffect(() => {
    const initialNodes = [
      // 開始節點
      {
        id: 'start',
        type: 'startEnd',
        position: { x: 50, y: 200 },
        data: { type: 'start' }
      },
      // 儲存記錄節點
      {
        id: 'save',
        type: 'save',
        position: { x: 200, y: 100 },
        data: {}
      },
      // 判斷節點
      {
        id: 'decision',
        type: 'decision',
        position: { x: 200, y: 300 },
        data: {}
      },
      // 用戶提問分支
      {
        id: 'user-extract',
        type: 'userFlow',
        position: { x: 400, y: 300 },
        data: {
          step: 'extract',
          label: '提取最近記錄',
          description: '提取最近15筆記錄',
          tooltip: '從ai/data/history/<user>.json提取最近15筆對話記錄'
        }
      },
      {
        id: 'user-search',
        type: 'userFlow',
        position: { x: 630, y: 300 },
        data: {
          step: 'search',
          label: '檢索比對',
          description: '檢索向量資料庫',
          tooltip: '檢索比對在向量資料庫，該user的collections，找到後根據相關性，到<user>.json根據metadata的link提取相關資料'
        }
      },
      {
        id: 'user-combine',
        type: 'userFlow',
        position: { x: 850, y: 288 },
        data: {
          step: 'combine',
          label: '組合prompt',
          description: '組合{提問}+"過去提起"+最近記錄+檢索資料成為提問prompt',
          tooltip: '組合{提問}+"過去提起"+最近記錄+檢索資料成為提問prompt'
        }
      },
      // 異步處理流程
      {
        id: 'async',
        type: 'async',
        position: { x: 400, y: 100 },
        data: {}
      },
      // 向量化處理子流程
      {
        id: 'vectorize-extract',
        type: 'vectorize',
        position: { x: 600, y: 100 },
        data: {
          step: 'extract',
          label: '提取未向量化記錄',
          description: '檢查聊天記錄檔',
          tooltip: '檢查聊天記錄檔，狀態尚未向量化的記錄'
        }
      },
      {
        id: 'vectorize-process',
        type: 'vectorize',
        position: { x: 800, y: 100 },
        data: {
          step: 'vectorize',
          label: '進行向量化',
          description: '向量化並寫入collection',
          tooltip: '將記錄向量化後並將寫入該user的collection'
        }
      },
      {
        id: 'vectorize-confirm',
        type: 'vectorize',
        position: { x: 1000, y: 100 },
        data: {
          step: 'confirm',
          label: '確認寫入狀態',
          description: '變更聊天記錄狀態',
          tooltip: '確認成功寫入，變更聊天記錄的狀態'
        }
      },
      // 結束節點
      {
        id: 'end',
        type: 'startEnd',
        position: { x: 1200, y: 200 },
        data: { type: 'end' }
      }
    ];

    const initialEdges = [
      // 開始分叉：儲存流程
      {
        id: 'start-save',
        source: 'start',
        target: 'save',
        sourceHandle: 'main-flow',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#52c41a', strokeWidth: 3 }
      },
      // 開始分叉：判斷流程
      {
        id: 'start-decision',
        source: 'start',
        target: 'decision',
        sourceHandle: 'save-flow',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#1890ff', strokeWidth: 3 }
      },
      // 儲存到異步處理
      {
        id: 'save-async',
        source: 'save',
        target: 'async',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#52c41a', strokeWidth: 3 }
      },
      // 異步處理到向量化流程
      {
        id: 'async-vectorize',
        source: 'async',
        target: 'vectorize-extract',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#fa541c', strokeWidth: 2 }
      },
      // 向量化子流程
      {
        id: 'vectorize-extract-process',
        source: 'vectorize-extract',
        target: 'vectorize-process',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#fa541c', strokeWidth: 2 }
      },
      {
        id: 'vectorize-process-confirm',
        source: 'vectorize-process',
        target: 'vectorize-confirm',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#fa541c', strokeWidth: 2 }
      },
      // 判斷到用戶分支
      {
        id: 'decision-user',
        source: 'decision',
        target: 'user-extract',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#1890ff', strokeWidth: 2 },
        label: 'User提問',
        labelStyle: { fill: '#1890ff', fontWeight: 600 }
      },
      // 用戶分支流程
      {
        id: 'user-extract-search',
        source: 'user-extract',
        target: 'user-search',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#1890ff', strokeWidth: 2 }
      },
      {
        id: 'user-search-combine',
        source: 'user-search',
        target: 'user-combine',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#1890ff', strokeWidth: 2 }
      },
      // 到結束
      {
        id: 'user-combine-end',
        source: 'user-combine',
        target: 'end',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#52c41a', strokeWidth: 2 }
      },
      // 向量化確認到結束
      {
        id: 'vectorize-confirm-end',
        source: 'vectorize-confirm',
        target: 'end',
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#fa541c', strokeWidth: 2 }
      }
    ];

    setNodes(initialNodes);
    setEdges(initialEdges);
  }, []);

  const onConnect = useCallback(
    (params: any) => setEdges((eds) => addEdge(params, eds)),
    [setEdges],
  );

  return (
    <div style={{ width: '100%', height: '100vh' }}>
      {/* 頁面標題 */}
      <div style={{ 
        padding: '20px', 
        backgroundColor: '#f0f2f5', 
        borderRadius: '8px',
        marginBottom: '20px'
      }}>
        <Button 
          type="link" 
          icon={<ArrowLeftOutlined />} 
          onClick={() => navigate(-1)}
          style={{ padding: 0, marginBottom: '16px' }}
        >
          返回流程圖
        </Button>
        <Title level={2} style={{ textAlign: 'center', marginBottom: '10px' }}>
          <HistoryOutlined style={{ marginRight: '12px', color: '#1890ff' }} />
          上下文管理子流程
        </Title>
        <div style={{ textAlign: 'center' }}>
          <Space size="large">
            <Text type="secondary">
              <UserOutlined style={{ marginRight: '4px' }} />
              調用代碼：context_memory_manager.py
            </Text>
            <Text type="secondary">
              <SyncOutlined style={{ marginRight: '4px' }} />
              異步處理：向量化子流程
            </Text>
          </Space>
        </div>
      </div>
      
      {/* 流程圖 */}
      <div style={{ 
        border: '1px solid #d9d9d9', 
        borderRadius: '8px', 
        overflow: 'hidden',
        height: 'calc(100vh - 140px)'
      }}>
        <ReactFlow
          nodes={nodes}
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
            style: { strokeWidth: 2 }
          }}
          nodesDraggable={false}
          nodesConnectable={false}
          elementsSelectable={false}
        >
          <Controls />
          <MiniMap 
            nodeStrokeColor={(n: any) => {
              if (n.type === 'userFlow') return '#1890ff';
              if (n.type === 'async') return '#fa541c';
              if (n.type === 'vectorize') return '#fa541c';
              if (n.type === 'decision') return '#fa8c16';
              return '#52c41a';
            }}
            nodeColor={(n: any) => {
              if (n.type === 'userFlow') return '#e6f7ff';
              if (n.type === 'async') return '#fff2e8';
              if (n.type === 'vectorize') return '#fff2e8';
              if (n.type === 'decision') return '#fff7e6';
              return '#f6ffed';
            }}
            nodeBorderRadius={2}
          />
          <Background color="#aaa" gap={16} />
        </ReactFlow>
      </div>
    </div>
  );
};

export default ICM;
