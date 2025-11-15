import React, { useState, useEffect } from 'react';
import {
  Table,
  Stack,
  Input,
  Card,
  Grid,
  Button,
  Box,
  CircularProgress,
  Typography,
  Dropdown,
  Menu,
  MenuButton,
  MenuItem,
  Tabs,
  TabList,
  Tab,
  TabPanel,
  Link,
  CardContent,
} from '@mui/joy';
import { Search as SearchIcon, RefreshRounded as RefreshRoundedIcon } from '@mui/icons-material';
import KeyboardArrowDownIcon from '@mui/icons-material/KeyboardArrowDown';
import moment from 'moment';
import axios from 'axios';
import KChart from './K-Chart';
import '../../styles/tableStyles.css';
import { io } from 'socket.io-client';
import TaskStatusModal from '../component/TaskStatusModal';

// 添加環境變量引用
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

const HistoricalData = () => {
  // 状态管理
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState([]);
  const [stockInput, setStockInput] = useState('');
  const [stockName, setStockName] = useState('');
  const [sortDirection, setSortDirection] = useState('desc');
  const [sortBy, setSortBy] = useState('date');
  const [tabValue, setTabValue] = useState(0);
  const [filters, setFilters] = useState({
    stk_no: '',
    startDate: moment().subtract(3, 'months').format('YYYY-MM-DD'),
    endDate: moment().format('YYYY-MM-DD'),
    frequency: 'daily',
    visibleBars: 60
  });
  const [finType, setFinType] = useState('income_statement');
  const [finData, setFinData] = useState([]);
  const [stockInfo, setStockInfo] = useState(null);
  const [taskModalOpen, setTaskModalOpen] = useState(false);
  const [taskStatus, setTaskStatus] = useState({
    status: null,
    message: '',
    metadata: null
  });
  const [socket, setSocket] = useState(null);
  const [currentTaskId, setCurrentTaskId] = useState(null);
  const [progress, setProgress] = useState(0);
  const [message, setMessage] = useState('');
  const [isMinimized, setIsMinimized] = useState(false);
  const [error, setError] = useState('');

  // 表格列定义
  const columns = [
    {
      key: 'date',
      title: '日期',
      dataIndex: 'date',
      sortable: true,
      render: (text) => moment(text).format('YYYY-MM-DD')
    },
    {
      key: 'open',
      title: '開盤價',
      dataIndex: 'open',
      align: 'right',
      sortable: true,
      render: (value) => value?.toFixed(2)
    },
    {
      key: 'high',
      title: '最高價',
      dataIndex: 'high',
      align: 'right',
      sortable: true,
      render: (value) => value?.toFixed(2)
    },
    {
      key: 'low',
      title: '最低價',
      dataIndex: 'low',
      align: 'right',
      sortable: true,
      render: (value) => value?.toFixed(2)
    },
    {
      key: 'close',
      title: '收盤價',
      dataIndex: 'close',
      align: 'right',
      sortable: true,
      render: (value) => value?.toFixed(2)
    },
    {
      key: 'adj_close',
      title: '調整後收盤價',
      dataIndex: 'adj_close',
      align: 'right',
      sortable: true,
      render: (value) => value?.toFixed(2)
    },
    {
      key: 'volume',
      title: '成交量',
      dataIndex: 'volume',
      align: 'right',
      sortable: true,
      render: (value) => value?.toLocaleString()
    }
  ];

  // 新增财务报表列定义
  const finColumns = {
    income_statement: [
      { key: 'date', title: '日期', dataIndex: 'date', sortable: true },
      { key: 'revenue', title: '營業收入', dataIndex: 'revenue', align: 'right', sortable: true },
      { key: 'gross_profit', title: '毛利', dataIndex: 'gross_profit', align: 'right', sortable: true },
      { key: 'operating_income', title: '營業利益', dataIndex: 'operating_income', align: 'right', sortable: true },
      { key: 'net_income', title: '稅後淨利', dataIndex: 'net_income', align: 'right', sortable: true },
      { key: 'eps', title: '每股盈餘', dataIndex: 'eps', align: 'right', sortable: true }
    ],
    balance_sheet: [
      { key: 'total_assets', title: '資產總額', dataIndex: 'total_assets', align: 'right', sortable: true },
      { key: 'total_liabilities', title: '負債總額', dataIndex: 'total_liabilities', align: 'right', sortable: true },
      { key: 'total_equity', title: '權益總額', dataIndex: 'total_equity', align: 'right', sortable: true }
    ],
    cash_flow: [
      { key: 'date', title: '日期', dataIndex: 'date', sortable: true },
      { key: 'operating_cash_flow', title: '營業現金流', dataIndex: 'operating_cash_flow', align: 'right', sortable: true },
      { key: 'investing_cash_flow', title: '投資現金流', dataIndex: 'investing_cash_flow', align: 'right', sortable: true },
      { key: 'financing_cash_flow', title: '籌資現金流', dataIndex: 'financing_cash_flow', align: 'right', sortable: true },
      { key: 'net_cash_flow', title: '淨現金流', dataIndex: 'net_cash_flow', align: 'right', sortable: true }
    ]
  };

  // 财务报表科目定义
  const finItems = {
    income_statement: [
      // 營業收入相關
      { key: 'total_revenue', title: '總收入' },
      { key: 'operating_revenue', title: '營業收入' },
      { key: 'cost_of_revenue', title: '營業成本' },
      { key: 'gross_profit', title: '毛利' },
      
      // 營業費用
      { key: 'operating_expense', title: '營業費用' },
      { key: 'selling_general_administration', title: '銷售及管理費用' },
      { key: 'research_development', title: '研發費用' },
      { key: 'total_expenses', title: '總費用' },
      
      // 營業利潤
      { key: 'operating_income', title: '營業利益' },
      { key: 'total_operating_income', title: '營業利益總額' },
      
      // 利息相關
      { key: 'interest_income', title: '利息收入' },
      { key: 'interest_expense', title: '利息支出' },
      { key: 'interest_income_non_operating', title: '營業外利息收入' },
      { key: 'interest_expense_non_operating', title: '營業外利息支出' },
      { key: 'net_non_operating_interest_income_expense', title: '營業外淨利息收支' },
      { key: 'net_interest_income', title: '淨利息收入' },
      
      // 其他收支
      { key: 'other_non_operating_income_expenses', title: '其他營業外收支' },
      { key: 'other_income_expense', title: '其他收支' },
      
      // 稅前及稅後利潤
      { key: 'pretax_income', title: '稅前利潤' },
      { key: 'tax_provision', title: '所得稅費用' },
      { key: 'tax_rate_calcs', title: '計算稅率' },
      
      // 淨利潤相關
      { key: 'net_income_continuous_operations', title: '持續經營淨利' },
      { key: 'net_income_including_noncontrolling_interests', title: '含少數股權淨利' },
      { key: 'net_income', title: '淨利' },
      { key: 'net_income_common_stockholders', title: '普通股股東淨利' },
      
      // 每股指標
      { key: 'basic_eps', title: '基本每股盈餘' },
      { key: 'diluted_eps', title: '稀釋每股盈餘' },
      { key: 'basic_average_shares', title: '基本平均股數' },
      { key: 'diluted_average_shares', title: '稀釋平均股數' },
      
      // 調整後指標
      { key: 'normalized_income', title: '調整後淨利' },
      { key: 'normalized_ebitda', title: '調整後EBITDA' },
      { key: 'ebit', title: 'EBIT' },
      { key: 'ebitda', title: 'EBITDA' }
    ],
    balance_sheet: [
      // 現金及約當現金
      { key: 'cash', title: '現金及約當現金' },
      { key: 'cash_equiv', title: '約當現金' },
      { key: 'cash_financial', title: '金融現金' },
      
      // 短期投資
      { key: 'short_term_invest', title: '短期投資' },
      { key: 'cash_equiv_short_term_invest', title: '現金約當及短期投資' },
      
      // 應收帳款
      { key: 'accounts_receivable', title: '應收帳款' },
      { key: 'other_receivables', title: '其他應收款' },
      { key: 'receivables', title: '應收款項總額' },
      
      // 存貨及其他流動資產
      { key: 'inventory', title: '存貨' },
      { key: 'other_current_assets', title: '其他流動資產' },
      { key: 'current_assets', title: '流動資產總額' },
      
      // 固定資產
      { key: 'properties', title: '不動產' },
      { key: 'land_improvements', title: '土地及改良' },
      { key: 'machinery_equipment', title: '機器設備' },
      { key: 'leases', title: '租賃' },
      { key: 'gross_ppe', title: '固定資產原值' },
      { key: 'accumulated_depreciation', title: '累計折舊' },
      { key: 'net_ppe', title: '固定資產淨值' },
      
      // 投資
      { key: 'available_sale_securities', title: '可供出售證券' },
      { key: 'investment_financial_assets', title: '金融資產投資' },
      { key: 'other_investments', title: '其他投資' },
      { key: 'investments_advances', title: '投資及預付款' },
      
      // 遞延資產
      { key: 'non_current_deferred_taxes_assets', title: '遞延所得稅資產' },
      { key: 'non_current_deferred_assets', title: '遞延資產' },
      { key: 'other_non_current_assets', title: '其他非流動資產' },
      { key: 'total_non_current_assets', title: '非流動資產總額' },
      
      // 資產總額
      { key: 'total_assets', title: '資產總額' },
      
      // 流動負債
      { key: 'accounts_payable', title: '應付帳款' },
      { key: 'payables', title: '應付款項' },
      { key: 'income_tax_payable', title: '應付所得稅' },
      { key: 'current_debt', title: '短期借款' },
      { key: 'current_capital_lease_obligation', title: '短期租賃義務' },
      { key: 'current_deferred_revenue', title: '遞延收入' },
      { key: 'other_current_liabilities', title: '其他流動負債' },
      { key: 'current_liabilities', title: '流動負債總額' },
      
      // 長期負債
      { key: 'long_term_debt', title: '長期借款' },
      { key: 'long_term_capital_lease_obligation', title: '長期租賃義務' },
      { key: 'other_non_current_liabilities', title: '其他非流動負債' },
      { key: 'total_non_current_liabilities', title: '非流動負債總額' },
      
      // 負債總額
      { key: 'total_liabilities', title: '負債總額' },
      
      // 股東權益
      { key: 'common_stock', title: '普通股' },
      { key: 'capital_stock', title: '股本' },
      { key: 'retained_earnings', title: '保留盈餘' },
      { key: 'other_equity_adjustments', title: '其他權益調整' },
      { key: 'stockholders_equity', title: '股東權益' },
      { key: 'total_equity_gross_minority_interest', title: '權益總額(含少數股權)' },
      
      // 其他重要指標
      { key: 'working_capital', title: '營運資金' },
      { key: 'invested_capital', title: '投入資本' },
      { key: 'tangible_book_value', title: '有形資產淨值' },
      { key: 'total_debt', title: '總債務' },
      { key: 'net_debt', title: '淨債務' }
    ],
    cash_flow: [
      // 經營活動現金流
      { key: 'operating_cash_flow', title: '經營活動現金流' },
      { key: 'cash_flow_from_continuing_operating_activities', title: '持續經營活動現金流' },
      { key: 'net_income_from_continuing_operations', title: '持續經營淨利' },
      
      // 折舊攤銷
      { key: 'depreciation_and_amortization', title: '折舊和攤銷' },
      { key: 'depreciation_amortization_depletion', title: '折舊、攤銷和損耗' },
      
      // 遞延稅項
      { key: 'deferred_income_tax', title: '遞延所得稅' },
      { key: 'deferred_tax', title: '遞延稅項' },
      
      // 非現金項目
      { key: 'stock_based_compensation', title: '股票薪酬' },
      { key: 'other_non_cash_items', title: '其他非現金項目' },
      
      // 營運資金變動
      { key: 'change_in_working_capital', title: '營運資金變動' },
      { key: 'change_in_receivables', title: '應收帳款變動' },
      { key: 'change_in_inventory', title: '存貨變動' },
      { key: 'change_in_account_payable', title: '應付帳款變動' },
      { key: 'change_in_other_current_assets', title: '其他流動資產變動' },
      { key: 'change_in_other_current_liabilities', title: '其他流動負債變動' },
      
      // 投資活動現金流
      { key: 'investing_cash_flow', title: '投資活動現金流' },
      { key: 'cash_flow_from_continuing_investing_activities', title: '持續投資活動現金流' },
      { key: 'capital_expenditure', title: '資本支出' },
      { key: 'net_ppe_purchase_and_sale', title: '固定資產買賣淨額' },
      { key: 'purchase_of_investment', title: '投資支出' },
      { key: 'sale_of_investment', title: '投資收入' },
      { key: 'purchase_of_business', title: '企業收購' },
      
      // 籌資活動現金流
      { key: 'financing_cash_flow', title: '籌資活動現金流' },
      { key: 'cash_flow_from_continuing_financing_activities', title: '持續籌資活動現金流' },
      { key: 'net_short_term_debt_issuance', title: '短期債務淨發行' },
      { key: 'long_term_debt_issuance', title: '長期債務發行' },
      { key: 'long_term_debt_payments', title: '長期債務償還' },
      { key: 'net_common_stock_issuance', title: '普通股淨發行' },
      { key: 'cash_dividends_paid', title: '現金股利支付' },
      
      // 現金變動
      { key: 'free_cash_flow', title: '自由現金流' },
      { key: 'changes_in_cash', title: '現金變動' },
      { key: 'beginning_cash_position', title: '期初現金' },
      { key: 'end_cash_position', title: '期末現金' },
      
      // 補充資料
      { key: 'income_tax_paid_supplemental_data', title: '所得稅支付' },
      { key: 'interest_paid_supplemental_data', title: '利息支付' }
    ]
  };

  // 格式化数字显示
  const formatNumber = (value) => {
    if (value === undefined || value === null) return '-';
    return Number(value).toLocaleString('en-US', {
      maximumFractionDigits: 2,
      minimumFractionDigits: 2
    });
  };

  // 格式化日期显示
  const formatDate = (date) => {
    return moment(date).format('YYYY/Q[Q]');
  };

  // 处理排序
  const handleSortRequest = (property) => {
    const isAsc = sortBy === property && sortDirection === 'asc';
    setSortDirection(isAsc ? 'desc' : 'asc');
    setSortBy(property);
  };

  // 排序数据
  const sortedData = [...data].sort((a, b) => {
    if (sortDirection === 'asc') {
      return a[sortBy] < b[sortBy] ? -1 : 1;
    } else {
      return a[sortBy] > b[sortBy] ? -1 : 1;
    }
  });

  // 处理股票输入
  const handleStockInputChange = (event) => {
    const value = event.target.value.toUpperCase();
    setStockInput(value);
    if (!value) {
      setStockName('');
      setFilters(prev => ({ ...prev, stk_no: '' }));
    }
  };

  const checkStockInfo = async (value) => {
    if (!value) {
      setStockName('');
      setStockInfo(null);
      return;
    }
    
    // 移除可能的 .TW 后缀并去除空格
    const stockNo = value.trim().replace('.TW', '');
    setFilters(prev => ({ ...prev, stk_no: stockNo }));

    if (stockNo.length >= 4) {
      try {
        const response = await axios.get(`/api/stock/stk_no/${stockNo}`);
        if (response.data.success && response.data.data) {
          setStockName(response.data.data.name || '');
          setStockInfo(response.data.data);
        } else {
          setStockName('查無此代號');
          setStockInfo(null);
        }
      } catch (error) {
        console.error('获取股票信息失败:', error);
        setStockName('查無此代號');
        setStockInfo(null);
      }
    } else {
      setStockName('');
      setStockInfo(null);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === 'Enter') {
      checkStockInfo(event.target.value);
    }
  };

  const handleBlur = (event) => {
    checkStockInfo(event.target.value);
  };

  // 处理日期范围变化
  const handleStartDateChange = (e) => {
    const date = e.target.value;
    setFilters(prev => ({
      ...prev,
      startDate: date
    }));
  };

  const handleEndDateChange = (e) => {
    const date = e.target.value;
    setFilters(prev => ({
      ...prev,
      endDate: date
    }));
  };

  // 获取历史数据
  const fetchHistoricalData = async () => {
    if (!filters.stk_no) {
      alert('請輸入股票代碼');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.get(`/api/stock/price/stk_no/${filters.stk_no}`);

      if (response.data.success) {
        const items = response.data.data.items || [];
        setData(items);

        if (items.length === 0) {
          alert('查詢期間無交易資料');
        }
      } else {
        alert(response.data.message || '獲取數據失敗');
      }
    } catch (error) {
      console.error('获取历史数据失败:', error);
      alert('獲取數據失敗，請確認股票代碼是否正確');
    } finally {
      setLoading(false);
    }
  };

  // 处理查询
  const handleSearch = () => {
    fetchHistoricalData();
  };

  const handleKeyPress = (event) => {
    if (event.key === 'Enter') {
      handleSearch();
    }
  };

  const SortButton = ({ column, label }) => (
    <MenuButton
      variant="plain"
      size="sm"
      sx={{ 
        gap: 1,
        '&:hover': { bgcolor: 'transparent' }
      }}
    >
      {label}
      <KeyboardArrowDownIcon 
        sx={{ 
          transform: sortBy === column && sortDirection === 'desc' ? 'rotate(180deg)' : 'none',
          transition: '0.2s',
        }}
      />
    </MenuButton>
  );

  // 新增获取财务数据的函数
  const fetchFinancialData = async (type) => {
    if (!filters.stk_no || !stockInfo) {
      alert('請輸入有效的股票代碼');
      return;
    }

    setLoading(true);
    try {
      // 使用stockInfo中的ticker
      const ticker = stockInfo.ticker || `${filters.stk_no}.TW`;
      const response = await axios.get(`/api/financial/${type}/${ticker}`);
      
      if (response.data.success) {
        const items = response.data.data.items || [];
        setFinData(items);

        if (items.length === 0) {
          alert('無財務數據');
        }
      } else {
        alert(response.data.message || '獲取數據失敗');
      }
    } catch (error) {
      console.error('获取财务数据失败:', error);
      alert('獲取數據失敗，請確認股票代碼是否正確');
    } finally {
      setLoading(false);
    }
  };

  // 监听标签页和报表类型变化
  useEffect(() => {
    if (tabValue === 2 && filters.stk_no && stockInfo) {
      const apiEndpoint = {
        'income_statement': 'income_statement',
        'balance_sheet': 'balance_sheet',
        'cash_flow': 'cash_flow'
      }[finType];
      
      if (apiEndpoint) {
        fetchFinancialData(apiEndpoint);
      }
    }
  }, [tabValue, finType, filters.stk_no, stockInfo]);

  // WebSocket 初始化
  useEffect(() => {
    const initializeSocket = () => {
      try {
        const newSocket = io(API_BASE_URL, {
          transports: ['polling', 'websocket'],
          reconnection: true,
          reconnectionDelay: 2000,
          reconnectionAttempts: 3,
          timeout: 5000,
          forceNew: true
        });

        newSocket.on('connect', () => {
          console.log('Socket.IO 連接成功');
        });

        newSocket.on('connect_error', (error) => {
          console.error('Socket.IO 連接錯誤:', error);
        });

        // 監聽任務狀態更新
        newSocket.on('task_status_updated', (data) => {
          console.log('收到任務狀態更新:', data);
          if (data.task_id === currentTaskId) {
            const metadata = data.metadata || {};
            const processedStocks = metadata.processed_stocks || 0;
            const totalStocks = metadata.total_stocks || 0;
            const totalCount = metadata.total_count || 0;
            
            // 更新進度和消息
            setProgress(data.progress || 0);
            setMessage(data.message || '');
            
            // 更新任務狀態
            setTaskStatus(prevStatus => ({
              ...prevStatus,
              status: data.status,
              message: data.message || '',
              metadata: {
                ...prevStatus.metadata,
                ...metadata,
                processed_stocks: processedStocks,
                total_stocks: totalStocks,
                total_count: totalCount
              }
            }));

            // 如果任務完成、出錯或停止，且當前有選擇的股票，則刷新該股票數據
            if (['completed', 'error', 'stopped'].includes(data.status) && filters.stk_no) {
              fetchHistoricalData();
            }
          }
        });

        // 監聽下載進度更新
        newSocket.on('download_progress', (data) => {
          console.log('收到下載進度更新:', data);
          
          // 解析進度數據
          const metadata = data.metadata || {};
          const processedStocks = data.processed_stocks || metadata.processed_stocks || 0;
          const totalStocks = data.total_stocks || metadata.total_stocks || 0;
          const totalCount = data.total_count || metadata.total_count || 0;
          const currentProgress = data.progress || Math.round((processedStocks / totalStocks) * 100) || 0;
          
          // 更新進度和消息
          setProgress(currentProgress);
          setMessage(data.message || '');
          
          // 根據狀態更新任務狀態
          const newStatus = {
            status: data.status,
            message: data.message || '',
            metadata: {
              processed_stocks: processedStocks,
              total_stocks: totalStocks,
              total_count: totalCount,
              current_stock: data.current_stock,
              error_count: data.error_count || 0
            }
          };
          
          // 特殊狀態處理
          switch (data.status) {
            case 'start':
              newStatus.status = 'running';
              break;
            case 'current_stock':
            case 'in_progress':
            case 'progress':
              newStatus.status = 'running';
              break;
            case 'stopping':
              newStatus.status = 'stopping';
              break;
            case 'stopped':
            case 'completed':
            case 'error':
              // 保持原狀態
              break;
            default:
              newStatus.status = data.status;
          }
          
          setTaskStatus(newStatus);
          
          // 如果任務完成、出錯或停止，且當前有選擇的股票，則刷新該股票數據
          if (['completed', 'error', 'stopped'].includes(data.status) && filters.stk_no) {
            fetchHistoricalData();
          }
        });

        setSocket(newSocket);

        return () => {
          if (newSocket) {
            console.log('清理 Socket 連接');
            newSocket.removeAllListeners();
            newSocket.disconnect();
          }
        };
      } catch (error) {
        console.error('初始化 Socket.IO 時發生錯誤:', error);
      }
    };

    if (currentTaskId) {
      initializeSocket();
    }

    return () => {
      if (socket) {
        socket.removeAllListeners();
        socket.disconnect();
      }
    };
  }, [currentTaskId]);

  // 處理停止任務
  const handleStopTask = async () => {
    try {
      console.log('嘗試停止任務:', { currentTaskId, taskStatus });
      
      if (!currentTaskId) {
        setMessage('沒有正在執行的任務');
        return;
      }

      // 更新狀態為正在停止
      setTaskStatus(prev => ({
        ...prev,
        status: 'stopping',
        message: '正在停止任務...'
      }));
      setMessage('正在停止任務...');

      // 通過 WebSocket 發送停止信號
      if (socket?.connected) {
        console.log('發送 WebSocket 停止信號:', currentTaskId);
        socket.emit('stop_task', { task_id: currentTaskId });
      }

      // 發送 HTTP 請求停止任務
      const response = await fetch(`${API_BASE_URL}/api/tasks/stop`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          task_id: currentTaskId
        })
      });

      const data = await response.json();
      console.log('停止任務響應:', data);

      if (data.status === 'success') {
        // 等待任務實際停止
        let checkCount = 0;
        const maxChecks = 10; // 最多檢查10次
        const checkInterval = setInterval(async () => {
          try {
            const statusResponse = await fetch(`${API_BASE_URL}/api/tasks/${currentTaskId}`);
            const statusData = await statusResponse.json();
            
            if (statusData.data.status === 'stopped') {
              clearInterval(checkInterval);
              const metadata = statusData.data.metadata || {};
              setTaskStatus(prev => ({
                ...prev,
                status: 'stopped',
                message: statusData.data.message || '任務已停止',
                metadata: {
                  ...prev.metadata,
                  ...metadata
                }
              }));
              setMessage(statusData.data.message || '任務已停止');
              setProgress(statusData.data.progress || 0);
              
              // 如果當前有選擇的股票，則刷新該股票數據
              if (filters.stk_no) {
                fetchHistoricalData();
              }
            } else if (++checkCount >= maxChecks) {
              clearInterval(checkInterval);
              throw new Error('停止任務超時');
            }
          } catch (error) {
            clearInterval(checkInterval);
            console.error('檢查任務狀態失敗:', error);
            throw error;
          }
        }, 1000); // 每秒檢查一次
      } else {
        throw new Error(data.message || '停止任務失敗');
      }
    } catch (error) {
      console.error('停止任務失敗:', error);
      setTaskStatus(prev => ({
        ...prev,
        status: 'error',
        message: `停止任務失敗: ${error.message}`
      }));
      setMessage(`停止任務失敗: ${error.message}`);
    }
  };

  // 更新歷史數據按鈕點擊處理
  const handleUpdateHistoricalData = async () => {
    try {
      console.log('開始更新歷史數據...');
      
      // 初始化狀態
      setTaskModalOpen(true);
      setProgress(0);
      setMessage('正在創建下載任務...');
      setTaskStatus({
        status: 'initializing',
        message: '正在創建下載任務...',
        metadata: {
          total_stocks: 0,
          processed_stocks: 0,
          error_count: 0
        }
      });

      // 發送創建任務請求
      const response = await fetch(`${API_BASE_URL}/api/tasks/create`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          task_type: 'data_download',
          parameters: {},
          metadata: {
            total_stocks: 0,
            processed_stocks: 0,
            error_count: 0
          }
        })
      });

      const data = await response.json();
      console.log('任務創建響應:', data);

      if (data.status === 'success') {
        const taskId = data.data.id;
        console.log('任務創建成功，ID:', taskId);
        setCurrentTaskId(taskId);
        
        // 更新任務狀態
        setTaskStatus({
          status: 'running',
          message: '正在開始下載歷史數據...',
          metadata: data.data.metadata || {}
        });

        // 訂閱任務更新
        if (socket?.connected) {
          console.log('訂閱任務更新:', taskId);
          socket.emit('subscribe_task', { task_id: taskId });
        } else {
          console.warn('WebSocket未連接，無法訂閱任務更新');
        }
      } else {
        throw new Error(data.message || '創建任務失敗');
      }
    } catch (error) {
      console.error('創建任務失敗:', error);
      setTaskStatus({
        status: 'error',
        message: `創建任務失敗: ${error.message}`
      });
      setMessage(`創建任務失敗: ${error.message}`);
    }
  };

  return (
    <>
      <Card className="accounts-table-container">
        <Stack spacing={1}>
          <Grid container spacing={1} alignItems="flex-end">
            <Grid xs={4}>
              <Box sx={{ display: 'flex', flexDirection: 'column' }}>
                <Typography level="body-sm" sx={{ mb: 1 }}>股票代號</Typography>
                <Stack direction="row" spacing={1} alignItems="center">
                  <Input
                    placeholder="輸入代號 (例：2317 或 2317.TW)"
                    value={stockInput}
                    onChange={handleStockInputChange}
                    onKeyDown={handleKeyDown}
                    onBlur={handleBlur}
                    onKeyPress={handleKeyPress}
                    sx={{
                      width: '180px',
                      '--Input-decoratorChildHeight': '45px',
                    }}
                  />
                  {stockName && (
                    <Typography
                      level="body-sm"
                      sx={{
                        minWidth: '80px',
                        color: stockName === '查無此代號' ? 'danger.500' : 'text.secondary'
                      }}
                    >
                      {stockName}
                    </Typography>
                  )}
                </Stack>
              </Box>
            </Grid>
            <Grid xs={6}>
              <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', width: '100%' }}>
                <Stack direction="row" spacing={2}>
                  <Box sx={{ display: 'flex', flexDirection: 'column' }}>
                    <Typography level="body-sm" sx={{ mb: 1 }}>日期區間-起始</Typography>
                    <Input
                      type="date"
                      value={filters.startDate}
                      onChange={handleStartDateChange}
                      sx={{
                        width: '140px',
                        '--Input-decoratorChildHeight': '45px',
                      }}
                    />
                  </Box>
                  <Box sx={{ display: 'flex', flexDirection: 'column' }}>
                    <Typography level="body-sm" sx={{ mb: 1 }}>日期區間-截止</Typography>
                    <Input
                      type="date"
                      value={filters.endDate}
                      onChange={handleEndDateChange}
                      sx={{
                        width: '140px',
                        '--Input-decoratorChildHeight': '45px',
                      }}
                    />
                  </Box>
                </Stack>
              </Box>
            </Grid>
            <Grid xs={2}>
              <Stack direction="row" spacing={1}>
              <Button
                startDecorator={<SearchIcon />}
                onClick={handleSearch}
                  disabled={loading}
                  sx={{
                    height: '45px',
                    flex: 1
                  }}
                >
                  {loading ? <CircularProgress size="sm" /> : '查詢'}
                </Button>
                <Button
                  variant="solid"
                  color="primary"
                  onClick={handleUpdateHistoricalData}
                  startDecorator={<RefreshRoundedIcon />}
                >
                  更新歷史資料
                </Button>
              </Stack>
            </Grid>
          </Grid>

          <Tabs 
            value={tabValue}
            onChange={(event, newValue) => setTabValue(newValue)}
            sx={{ 
              width: '100%',
              height: 'calc(100vh - 175px)',
              overflow: 'hidden',
              '& .MuiTabs-root': {
                backgroundColor: 'transparent',
              },
              '& .MuiTab-root': {
                backgroundColor: 'transparent',
                '&.Mui-selected': {
                  backgroundColor: 'transparent',
                },
                '&:hover': {
                  backgroundColor: 'var(--joy-palette-background-level1)',
                }
              },
              '& .MuiTabPanel-root': {
                backgroundColor: 'transparent',
                padding: '0px 0',
                height: '100%',
                overflow: 'auto'
              },
              '& .MuiTabs-indicator': {
                backgroundColor: 'var(--joy-palette-primary-500)',
              },
              '& .MuiTabList-root': {
                backgroundColor: 'transparent',
              }
            }}
          >
            <TabList>
              <Tab>K線圖</Tab>
              <Tab>歷史數據</Tab>
              <Tab>財務分析</Tab>
            </TabList>
            <TabPanel value={0}>
              <Box sx={{ 
                height: '100%',
                padding: '6px',
                boxSizing: 'border-box'
              }}>
                <KChart 
                  data={data} 
                  symbol={filters.stk_no} 
                  frequency={filters.frequency}
                  visibleBars={filters.visibleBars}
                  onFrequencyChange={(newFrequency) => {
                    setFilters(prev => ({ ...prev, frequency: newFrequency }));
                  }}
                />
              </Box>
            </TabPanel>
            <TabPanel value={1}>
              <Box sx={{ 
                height: '100%',
                padding: '6px',
                boxSizing: 'border-box'
              }}>
                <div className="accounts-table-wrapper">
                  <table className="accounts-table">
                <thead>
                  <tr>
                          {columns.map((column) => (
                    <th
                      key={column.key}
                            style={{
                              textAlign: column.align || 'left',
                            }}
                          >
                            {column.sortable ? (
                              <Dropdown>
                                <SortButton column={column.key} label={column.title} />
                                <Menu>
                                  <MenuItem
                                    onClick={() => {
                                      setSortBy(column.key);
                                      setSortDirection('asc');
                                    }}
                                  >
                                    升序
                                  </MenuItem>
                                  <MenuItem
                                    onClick={() => {
                                      setSortBy(column.key);
                                      setSortDirection('desc');
                                    }}
                                  >
                                    降序
                                  </MenuItem>
                                </Menu>
                              </Dropdown>
                            ) : (
                              column.title
                            )}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                      {sortedData.map((row, index) => (
                        <tr key={index}>
                          {columns.map((column) => (
                        <td
                          key={column.key}
                              style={{
                                textAlign: column.align || 'left',
                              }}
                            >
                              {column.render
                                ? column.render(row[column.dataIndex])
                                : row[column.dataIndex]}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Box>
            </TabPanel>
            <TabPanel value={2}>
              <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <Box sx={{ 
                  display: 'flex', 
                  gap: 2, 
                  p: 1, 
                  borderBottom: '1px solid',
                  borderColor: 'divider'
                }}>
                  <Link
                    component="button"
                    onClick={() => setFinType('income_statement')}
                    underline={finType === 'income_statement' ? 'always' : 'none'}
                    color={finType === 'income_statement' ? 'primary' : 'neutral'}
                  >
                    損益表
                  </Link>
                  <Link
                    component="button"
                    onClick={() => setFinType('balance_sheet')}
                    underline={finType === 'balance_sheet' ? 'always' : 'none'}
                    color={finType === 'balance_sheet' ? 'primary' : 'neutral'}
                  >
                    資產負債表
                  </Link>
                  <Link
                    component="button"
                    onClick={() => setFinType('cash_flow')}
                    underline={finType === 'cash_flow' ? 'always' : 'none'}
                    color={finType === 'cash_flow' ? 'primary' : 'neutral'}
                  >
                    現金流量表
                  </Link>
                </Box>
                <Box sx={{ flex: 1, overflow: 'auto', p: 1 }}>
                  <div className="accounts-table-wrapper">
                    <table className="accounts-table">
                      <thead>
                        <tr>
                          <th style={{ textAlign: 'left', minWidth: '200px' }}>會計科目</th>
                          {finData.map((quarter, index) => (
                            <th key={index} style={{ textAlign: 'right', minWidth: '120px' }}>
                              {formatDate(quarter.date)}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {finItems[finType].map((item) => (
                          <tr key={item.key}>
                            <td style={{ textAlign: 'left', fontWeight: 500 }}>
                              {item.title}
                            </td>
                            {finData.map((quarter, index) => (
                              <td key={index} style={{ textAlign: 'right' }}>
                                {formatNumber(quarter[item.key])}
                      </td>
                    ))}
                  </tr>
                        ))}
              </tbody>
                    </table>
                  </div>
                </Box>
          </Box>
            </TabPanel>
          </Tabs>
        </Stack>
      </Card>
      <TaskStatusModal
        open={taskModalOpen}
        onClose={() => {
          if (taskStatus?.status !== 'running') {
            setTaskModalOpen(false);
          }
        }}
        taskStatus={taskStatus}
        progress={progress}
        message={message}
        isMinimized={isMinimized}
        onMinimize={() => setIsMinimized(true)}
        onRestore={() => setIsMinimized(false)}
        onStop={handleStopTask}
        title="下載歷史數據"
      />
    </>
  );
};

export default HistoricalData;

