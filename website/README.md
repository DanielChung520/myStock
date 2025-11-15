# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react/README.md) uses [Babel](https://babeljs.io/) for Fast Refresh
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh


# Energy AI 系統

系統架構
一、系統簡介
二、### 系統平台模組簡介

### A. 能源管理營運平台 (含代管)

專注於能源案場和設備的管理，並提供全面的營運分析和能源材料供應鏈管理。核心功能包括：

1. **能源案場管理**：整合和管理各個能源案場的運行數據，實現集中監控和優化。
2. **能源設備管理**：跟蹤和管理能源設備的性能和維護，確保高效運行。
3. **營運（績效）分析**：對能源系統的運行數據進行分析，提供績效報告和改進建議。
4. **能源材料供應鏈**：管理能源相關材料的供應和流通，確保供應鏈的穩定和高效。
5. **能源與碳資產(信用)交易**：支持能源和碳資產的交易，提升資源利用率。
6. **儀表盤與資料監控平台**：提供可視化的儀表盤和即時數據監控，幫助管理者快速了解系統狀態。

### B. 企業節能營運管理

旨在幫助企業實現節能減排和可持續發展，通過全面的碳足跡管理和節能監控系統來達成目標。核心功能包括：

1. **能源來源管理**：管理企業能源的來源和使用，優化能源結構。
2. **來料碳足跡**：計算和管理供應鏈上游材料的碳足跡，促進綠色供應鏈管理。
3. **營運節能監控**：實時監控企業運營中的能源消耗，提供節能建議。
4. **生產製造循環產品碳足跡**：追蹤和管理生產製造過程中的碳排放。
5. **物流配送碳足跡**：計算和管理產品物流配送過程中的碳排放。
6. **企業碳資產(信用)結算與交易**：管理和交易企業的碳資產，促進碳中和目標的達成。
7. **可持續發展報告**：生成和管理企業的可持續發展報告，提升企業的社會責任形象。
8. **節能監控管理**：整合企業內部的節能監控系統，提高能源使用效率。
9. **企業微電網控制系統**：管理和優化企業內部的微電網系統，提高能源自給率和穩定性。
10. **企業智慧碳資產決策**：利用數據分析和人工智慧，提供企業碳資產管理的決策支持。

### C. 能源碳資產(信用)服務平台

專注於提供碳資產和碳金融服務，幫助企業和個人實現碳中和目標。核心功能包括：

1. **碳資產(信用)交易**：提供一個平台支持碳資產的交易，提高資源利用率。
2. **碳金融服務**：提供與碳資產相關的金融服務，包括碳抵押貸款和碳基金等。
3. **智慧碳盤查**：利用先進的數據分析技術，提供準確的碳排放數據盤查服務。
4. **碳匯項目管理**：管理和監控碳匯項目的運行，確保碳減排目標的達成。

## 系統安裝

### 前置需求
- Node.js (v16.0.0 或更高版本)
- npm (v7.0.0 或更高版本)

### 安裝步驟

1. 克隆專案

git clone [your-repository-url]

2. 安裝前端依賴

bash
cd frontend
npm install


3. 安裝的主要依賴包括：
bash:frontend/README.md
React 相關
npm install react react-dom
npm install @vitejs/plugin-react
路由
npm install react-router-dom
UI 框架
npm install @mui/material @emotion/react @emotion/styled
npm install @mui/icons-material
其他工具
npm install @vitejs/plugin-react

4. 啟動開發服務器
bash:frontend/README.md
npm run dev

## 檔案架構

frontend/README.md
frontend/
├── public/
│ └── assets/
│ └── images/
├── src/
│ ├── components/ # 共用元件
│ │ ├── PageContainer.jsx
│ │ ├── ProfileDialog.jsx
│ │ ├── ChangePasswordDialog.jsx
│ │ └── ProtectedRoute.jsx
│ │
│ ├── contexts/ # Context API 相關
│ │ ├── AuthContext.jsx
│ │ └── SystemSettingsContext.jsx
│ │
│ ├── pages/ # 頁面元件
│ │ ├── Dashboard.jsx # 主要儀表板頁面
│ │ ├── Login.jsx
│ │ ├── site/ # 案場管理相關頁面
│ │ │ └── SiteManagement.jsx
│ │ └── system/ # 系統設定相關頁面
│ │ └── BasicSettings.jsx
│ │
│ ├── styles/ # 樣式文件
│ │ ├── Dashboard.module.css
│ │ └── App.css
│ │
│ ├── App.jsx # 應用程式主入口
│ └── main.jsx # React 渲染入口
│
├── index.html
├── package.json
├── vite.config.js
└── README.md