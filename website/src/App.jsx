import { Routes, Route, Navigate, useLocation } from "react-router-dom";
import { Suspense, lazy, StrictMode } from 'react';
import { AuthProvider } from "./contexts/AuthContext";
import { FunctionProvider } from "./contexts/FunctionContext";
import { I18nextProvider } from "react-i18next";
import i18n from "./i18n";
import LandingPage from '@system/LandingPage';
import Login from '@system/Login';
import MainLayout from "@pages/system/MainLayout";
import UnderConstruction from "@component/UnderConstruction";
import { PageTitleProvider } from '@pages/system/PageTitleContext';
import { ThemeProvider } from '@component/ThemeProvider';
import { OrgProvider } from './contexts/OrgContext';
import Dashboard from '@pages/Dashboard';
import { ErrorBoundary } from 'react-error-boundary';
import { Box, CircularProgress } from '@mui/material';

// import { useLocation } from "react-router-dom";

// 使用 Vite 的 glob 導入
const pages = import.meta.glob('./pages/**/*.jsx');

// 修改動態導入頁面組件的邏輯
const importPage = (path) => {
  const fullPath = `./pages/${path}.jsx`;
  console.log('Looking for page:', fullPath);
  
  // 直接導入 GlobalMaps 組件
  if (path === 'Maps/GlobalMaps') {
    return lazy(() => import('@pages/Maps/GlobalMaps.jsx'));
  }
  
  const pageModule = pages[fullPath];
  if (!pageModule) {
    console.warn(`找不到页面模块: ${fullPath}`);
    return lazy(() => Promise.resolve({ default: UnderConstruction }));
  }

  return lazy(() => 
    pageModule().catch(error => {
      console.error('页面加载失败:', error);
      return { default: UnderConstruction };
    })
  );
};

// 添加錯誤回調處理函數
const ErrorFallback = ({ error }) => {
  console.error('Page Error:', error);
  return <UnderConstruction error={error} />;
};

// 修改 DynamicPage 組件
const DynamicPage = () => {
  const location = useLocation();
  const path = location.pathname.replace('/app/', '');
  
  console.log('Current path:', path); // 添加路徑日誌
  
  const Component = importPage(path);
  console.log('Loaded component:', Component); // 添加組件日誌

  return (
    <ErrorBoundary 
      FallbackComponent={ErrorFallback}
      onError={(error) => {
        console.error('Page Error in ErrorBoundary:', error); // 添加錯誤日誌
      }}
    >
      <Suspense fallback={
        <div style={{ 
          display: 'flex', 
          justifyContent: 'center', 
          alignItems: 'center', 
          height: '100vh' 
        }}>
          <div>加載中...</div>
        </div>
      }>
        <Component />
      </Suspense>
    </ErrorBoundary>
  );
};

// 添加路由配置
const routerConfig = {
  future: {
    v7_startTransition: true,
    v7_relativeSplatPath: true,
    v7_normalizeFormMethod: true
  }
};

function App() {
  console.log('App rendering...');
  
  return (
    <StrictMode>
      <ThemeProvider>
        <OrgProvider>
          <PageTitleProvider>
            <I18nextProvider i18n={i18n}>
              <AuthProvider>
                <FunctionProvider>
                  <Routes {...routerConfig}>
                    <Route path="/" element={<LandingPage />} />
                    <Route path="/login" element={<Login />} />
                    <Route path="/app" element={<MainLayout />}>
                      <Route index element={<Navigate to="Maps/GlobalMaps" />} />
                      {/* 直接使用 GlobalMaps 組件 */}
                      <Route 
                        path="Maps/GlobalMaps" 
                        element={
                          <Suspense fallback={
                            <Box sx={{ 
                              display: 'flex', 
                              justifyContent: 'center', 
                              alignItems: 'center', 
                              height: '100vh' 
                            }}>
                              <CircularProgress />
                            </Box>
                          }>
                            <DynamicPage />
                          </Suspense>
                        } 
                      />
                      <Route path="*" element={<DynamicPage />} />
                    </Route>
                    <Route path="/dashboard" element={<Dashboard />} />
                  </Routes>
                </FunctionProvider>
              </AuthProvider>
            </I18nextProvider>
          </PageTitleProvider>
        </OrgProvider>
      </ThemeProvider>
    </StrictMode>
  );
}

export default App;
