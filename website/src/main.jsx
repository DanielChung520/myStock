import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { CssVarsProvider, extendTheme } from '@mui/joy/styles';
import CssBaseline from '@mui/joy/CssBaseline';
import App from './App';
import './index.css';
import { ThemeProvider } from '@mui/joy/styles';
import './styles/SelectFix.css';
// import './config/dev';

// 修改主題配置為標準 Joy UI 格式
const theme = extendTheme({
  colorSchemes: {
    light: {
      palette: {
        primary: {
          500: '#007FFF',
        },
      },
    },
  },
});

// 在应用初始化前添加资源检查
const checkMapResources = async () => {
  try {
    const [css, js] = await Promise.all([
      fetch('/maplibre/maplibre-gl.css', { headers: { 'Content-Type': 'text/css' } }),
      fetch('/maplibre/maplibre-gl.js', { headers: { 'Content-Type': 'application/javascript' } })
    ]);
    
    if (!css.ok || !js.ok) {
      throw new Error('Map resources not found');
    }
  } catch (error) {
    console.error('地图资源加载失败:', error);
    alert('地图组件所需资源加载失败，请检查网络连接');
  }
};

// 在应用挂载前执行
checkMapResources().then(() => {
  ReactDOM.createRoot(document.getElementById('root')).render(
    <BrowserRouter>
      <ThemeProvider>
        <App />
      </ThemeProvider>
    </BrowserRouter>
  );
});

console.error = () => {}; // 不推薦但可臨時使用

