# 任務管理系統文檔

## 1. API 服務器配置

### 1.1 環境變量配置 (.env)

```plaintext
VITE_API_URL=http://localhost:5505
REACT_APP_API_BASE_URL=http://localhost:5505
```

### 1.2 Vite 代理配置 (vite.config.js)

```javascript
server: {
  port: 8085,
  proxy: {
    '/api': {
      target: 'http://localhost:5505',
      changeOrigin: true,
      secure: false,
      configure: (proxy, _options) => {
        proxy.on('error', (err, _req, _res) => {
          console.log('proxy error', err);
        });
        proxy.on('proxyReq', (proxyReq, req, _res) => {
          console.log('Sending Request to the Target:', req.method, req.url);
        });
        proxy.on('proxyRes', (proxyRes, req, _res) => {
          console.log('Received Response from the Target:', proxyRes.statusCode, req.url);
        });
      }
    }
  }
}
```

### 1.3 API 調用示例

```javascript
// 使用環境變量中的 API URL
const API_BASE_URL = import.meta.env.VITE_API_URL;

// 創建任務
const createTask = async () => {
  const response = await fetch(`${API_BASE_URL}/api/tasks/create`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      task_type: 'data_download'
    })
  });
};

// WebSocket 連接
const socket = io(API_BASE_URL, {
  transports: ['polling', 'websocket']
});
```

## 2. 任務創建與管理

### 2.1 創建任務

任務創建通過 `/api/tasks/create` API 端點完成：

```javascript
const response = await fetch('http://localhost:5505/api/tasks/create', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    task_type: 'data_download',  // 任務類型
    parameters: {},              // 任務參數
    metadata: {                  // 任務元數據
      total_stocks: 0,
      processed_stocks: 0,
      error_count: 0
    }
  })
});
```

### 2.2 任務狀態

任務狀態包括：
- `initializing`: 初始化中
- `running`: 運行中
- `stopping`: 正在停止
- `stopped`: 已停止
- `completed`: 已完成
- `error`: 錯誤

### 2.3 停止任務

通過 `/api/tasks/stop` API 端點停止任務：

```javascript
const response = await fetch('http://localhost:5505/api/tasks/stop', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    task_id: currentTaskId
  })
});
```

## 3. WebSocket 通信

### 3.1 初始化 WebSocket

```javascript
const socket = io('http://localhost:5505', {
  transports: ['polling', 'websocket'],
  reconnection: true,
  reconnectionDelay: 2000,
  reconnectionAttempts: 3,
  timeout: 5000,
  forceNew: true
});
```

### 3.2 事件監聽

主要事件：
- `task_status_updated`: 任務狀態更新
- `download_progress`: 下載進度更新
- `task_error`: 任務錯誤

### 3.3 訂閱任務更新

```javascript
socket.emit('subscribe_task', { task_id: taskId });
```

## 4. TaskStatusModal 組件

### 4.1 基本用法

```javascript
<TaskStatusModal
  open={taskModalOpen}
  onClose={() => setTaskModalOpen(false)}
  taskStatus={taskStatus}
  progress={progress}
  message={message}
  isMinimized={isMinimized}
  onMinimize={() => setIsMinimized(true)}
  onRestore={() => setIsMinimized(false)}
  onStop={handleStopTask}
  title="下載歷史數據"
/>
```

### 4.2 組件屬性

- `open`: 控制模態框顯示/隱藏
- `onClose`: 關閉模態框的回調函數
- `taskStatus`: 任務狀態對象
- `progress`: 進度值（0-100）
- `message`: 顯示消息
- `isMinimized`: 是否最小化
- `onMinimize`: 最小化回調
- `onRestore`: 恢復回調
- `onStop`: 停止任務回調
- `title`: 模態框標題

### 4.3 狀態顯示邏輯

```javascript
const modalState = {
  showStopButton: status === 'running',
  showMinimizeButton: status === 'running',
  showCloseButton: status !== 'running',
  statusColor: getStatusColor(status)
};
```

## 5. 任務進度更新

### 5.1 進度信息格式

```javascript
{
  status: 'running',
  message: '正在下載數據...',
  metadata: {
    processed_stocks: 10,
    total_stocks: 100,
    current_stock: '2317.TW',
    error_count: 0
  },
  progress: 45
}
```

### 5.2 進度計算

```javascript
const currentProgress = Math.round((processedStocks / totalStocks) * 100);
```

## 6. 錯誤處理

### 6.1 錯誤消息格式化

```javascript
const truncateErrorMessage = (message, maxLength = 450) => {
  if (len(message) <= maxLength) return message;
  return message.slice(0, maxLength) + "...";
};
```

### 6.2 錯誤狀態更新

```javascript
setTaskStatus({
  status: 'error',
  message: `錯誤: ${error.message}`,
  metadata: {
    error_count: (prevMetadata?.error_count || 0) + 1
  }
});
```

## 7. 最佳實踐

1. 始終在創建任務時提供完整的元數據
2. 使用 WebSocket 實時更新任務狀態
3. 實現錯誤重試機制
4. 提供任務停止功能
5. 保存任務執行歷史
6. 提供清晰的用戶反饋
7. 實現任務狀態持久化
