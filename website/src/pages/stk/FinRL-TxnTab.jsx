import React, { useState, useEffect, forwardRef, useMemo, useCallback } from 'react';
import { Table, message, Switch, Row, Col, Radio, Select, Input, Button, Modal } from 'antd';
import axios from 'axios';
import PropTypes from 'prop-types';
import KChartRL from './K-ChartRL'; // 引入 KChartRL 組件
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  getPaginationRowModel,
  flexRender,
} from '@tanstack/react-table';

// 定義 API 基礎 URL
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

const FinRLTxnTab = forwardRef(({ modelId }, ref) => {
  const [loading, setLoading] = useState(false);
  const [trades, setTrades] = useState([]);
  const [viewMode, setViewMode] = useState('table'); // 默認為表格模式
  const [selectedStock, setSelectedStock] = useState('全部'); // 默認為全部
  const [selectedEpisode, setSelectedEpisode] = useState('0'); // 預設為第0回合
  const [episodeDialogOpen, setEpisodeDialogOpen] = useState(false);
  const [stockDialogOpen, setStockDialogOpen] = useState(false); // 新增股票选择对话框状态
  const [stockList, setStockList] = useState([]); // 股票列表
  const [priceData, setPriceData] = useState([]); // 股票價格數據
  const [chartLoading, setChartLoading] = useState(false); // 圖表加載狀態
  const [sorting, setSorting] = useState([]);
  const [pagination, setPagination] = useState({
    pageIndex: 0,
    pageSize: 20,
  });
  const [stockInputValue, setStockInputValue] = useState(''); // 新增股票输入框的值
  const [selectedType, setSelectedType] = useState('全部'); // 添加類型篩選狀態

  // 使用 useMemo 優化過濾後的交易記錄
  const filteredTrades = useMemo(() => {
    return trades.filter(trade => {
      const stockMatch = selectedStock === '全部' ? true : trade.ticker === selectedStock;
      const episodeMatch = selectedEpisode === '全部' ? true : String(trade.episode) === String(selectedEpisode);
      const typeMatch = selectedType === '全部' ? true : trade.type === selectedType;
      return stockMatch && episodeMatch && typeMatch;
    });
  }, [trades, selectedStock, selectedEpisode, selectedType]);

  // 永遠顯示所有出現過的 episode
  const episodeList = useMemo(() => {
    const episodes = trades.map(trade => trade.episode);
    return ['全部', ...Array.from(new Set(episodes)).sort((a, b) => a - b)];
  }, [trades]);

  // 使用 useCallback 優化事件處理函數
  const handleViewModeChange = useCallback((checked) => {
    setViewMode(checked ? 'chart' : 'table');
    setSelectedEpisode('全部');
  }, []);

  const handleStockChange = useCallback((stock) => {
    setSelectedStock(stock);
    setStockInputValue(stock === '全部' ? '' : stock);
    setStockDialogOpen(false);
  }, []);

  const handleStockInputChange = useCallback((e) => {
    const value = e.target.value;
    setStockInputValue(value);
  }, []);

  const handleStockInputPressEnter = useCallback((e) => {
    const value = e.target.value;
    if (value === '' || stockList.includes(value)) {
      setSelectedStock(value === '' ? '全部' : value);
    } else {
      message.warning('無效的股票代碼');
    }
  }, [stockList]);

  const handleEpisodeChange = useCallback((e) => {
    setSelectedEpisode(e.target.value);
  }, []);

  // 使用 useCallback 優化 fetchTrades
  const fetchTrades = useCallback(async () => {
    if (modelId) {
      setLoading(true);
      try {
        const response = await axios.get(`${API_BASE_URL}/api/rl_data/trades/${modelId}`);
        if (response.data && response.data.trades && response.data.trades.status === 'success' && Array.isArray(response.data.trades.data) && response.data.trades.data.length > 0) {
          const formattedTrades = response.data.trades.data.map((trade) => ({
            ...trade,
            id: `${trade.model_id}_${trade.episode}_${trade.step}`,
          }));
          setTrades(formattedTrades);

          const uniqueStocks = [...new Set(formattedTrades.map((trade) => trade.ticker))];
          setStockList(['全部', ...uniqueStocks]);
        } else {
          throw new Error('獲取交易記錄失敗：數據為空');
        }
      } catch (error) {
        console.error('獲取交易記錄失敗:', error);
        message.error('獲取交易記錄失敗：' + error.message);
      } finally {
        setLoading(false);
      }
    }
  }, [modelId]);

  // 使用 useCallback 優化 fetchPriceData
  const fetchPriceData = useCallback(async (ticker, startDate, endDate) => {
    setChartLoading(true);
    try {
      const stockNo = ticker.split('.')[0];
      const response = await axios.get(`${API_BASE_URL}/api/stock/price/stk_no/${stockNo}`, {
        params: {
          start_date: startDate,
          end_date: endDate,
        },
      });
      
      if (response.data && response.data.success) {
        let stockData = response.data.data;
        
        if (!Array.isArray(stockData) && typeof stockData === 'object') {
          const possibleDataKeys = Object.keys(stockData);
          for (const key of possibleDataKeys) {
            if (Array.isArray(stockData[key])) {
              stockData = stockData[key];
              break;
            }
          }
        }
        
        if (Array.isArray(stockData)) {
          const formattedData = stockData.map((item) => ({
            date: item.date || item.trade_date,
            open: parseFloat(item.open || item.open_price),
            close: parseFloat(item.close || item.close_price),
            low: parseFloat(item.low || item.low_price),
            high: parseFloat(item.high || item.high_price),
            volume: parseFloat(item.volume || item.trade_volume || 0),
          }));
          
          if (formattedData.length === 0) {
            message.warning('查詢區間內無交易數據');
          }
          
          setPriceData(formattedData);
        } else {
          console.error('Stock data is not an array:', stockData);
          message.error('數據格式錯誤');
          setPriceData([]);
        }
      } else {
        throw new Error('獲取價格數據失敗');
      }
    } catch (error) {
      console.error('獲取價格數據失敗:', error);
      message.error('獲取價格數據失敗：' + error.message);
      setPriceData([]);
    } finally {
      setChartLoading(false);
    }
  }, []);

  // 取得該股票所有交易的最小/最大日期
  useEffect(() => {
    if (viewMode === 'chart' && selectedStock !== '全部') {
      // 這裡要用所有該股票的 trades
      const stockTrades = trades.filter((trade) => trade.ticker === selectedStock);
      if (stockTrades.length === 0) {
        setPriceData([]);
        return;
      }
      const tradeDates = stockTrades.map((trade) => new Date(trade.trade_date));
      const minDate = new Date(Math.min(...tradeDates)).toISOString().split('T')[0];
      const maxDate = new Date(Math.max(...tradeDates)).toISOString().split('T')[0];

      // 調用 API 獲取價格數據
      fetchPriceData(selectedStock, minDate, maxDate);
    } else {
      setPriceData([]);
    }
  }, [viewMode, selectedStock, trades, fetchPriceData]);

  // 當 modelId 變化時自動刷新數據
  useEffect(() => {
    fetchTrades();
  }, [modelId, fetchTrades]);

  // 檢查 priceData 是否更新
  useEffect(() => {
    console.log("priceData updated:", priceData);
  }, [priceData]);

  // 將 fetchTrades 方法暴露給父組件
  React.useImperativeHandle(ref, () => ({
    fetchTrades,
  }), [fetchTrades]);

  // TanStack Table 欄位定義
  const tanColumns = useMemo(() => [
    { 
      accessorKey: 'trade_date', 
      header: '交易日期', 
      size: 80,
      cell: info => {
        const date = new Date(info.getValue());
        return date.toLocaleDateString('zh-TW');
      }
    },

    { 
      accessorKey: 'ticker', 
      header: '股票代碼', 
      size: 60 
    },
    { 
      accessorKey: 'type', 
      header: '類型', 
      size: 50,
      cell: info => info.getValue() === 'T' ? '訓練' : info.getValue() === 'B' ? '回測' : info.getValue()
    },
    { 
      accessorKey: 'action', 
      header: '動作', 
      size: 40,
      cell: info => {
        const action = info.getValue();
        return action === 'buy' ? '買入' : action === 'sell' ? '賣出' : action;
      }
    },
    { 
      accessorKey: 'action_value', 
      header: '行動值', 
      size: 60, 
      cell: info => {
        const num = Number(info.getValue());
        let color = '';
        if (num > 0) color = '#388e3c';
        else if (num < 0) color = '#d32f2f';
        return <span style={{ color }}>{num?.toLocaleString(undefined, { minimumFractionDigits: 1, maximumFractionDigits: 1 }) ?? info.getValue()}</span>;
      }
    },
    { 
      accessorKey: 'reward', 
      header: '獎勵', 
      size: 60, 
      cell: info => {
        const num = Number(info.getValue());
        let color = '';
        if (num > 0) color = '#388e3c';
        else if (num < 0) color = '#d32f2f';
        return <span style={{ color }}>{(num * 100).toFixed(2) + '%'}</span>;
      }
    },
    
    
    { 
      accessorKey: 'daily_return', 
      header: 'd-rate', 
      size: 60, 
      cell: info => {
        const val = info.getValue();
        if (val === undefined || val === null || isNaN(val)) return '';
        const num = val * 100;
        let color = '';
        if (num > 0) color = '#388e3c';
        else if (num < 0) color = '#d32f2f';
        return <span style={{ color }}>{num.toFixed(2) + '%'}</span>;
      }
    },
    { 
      accessorKey: 'quantity', 
      header: '數量', 
      size: 60, 
      cell: info => {
        const num = Number(info.getValue());
        let color = '';
        if (num > 0) color = '#388e3c';
        else if (num < 0) color = '#d32f2f';
        return <span style={{ color }}>{num?.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 }) ?? info.getValue()}</span>;
      }
    },
    { 
      accessorKey: 'position', 
      header: '持倉', 
      size: 60, 
      cell: info => info.getValue()?.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 }) ?? info.getValue() 
    },
    { 
      accessorKey: 'price_per_share', 
      header: '價格', 
      size: 60, 
      cell: info => info.getValue()?.toLocaleString(undefined, { minimumFractionDigits: 1, maximumFractionDigits: 1 }) ?? info.getValue() 
    },
    { 
      accessorKey: 'amount', 
      header: '金額', 
      size: 80, 
      cell: info => {
        const num = Math.round(Number(info.getValue() || 0));
        return num.toLocaleString('zh-TW', { minimumFractionDigits: 0, maximumFractionDigits: 0 });
      }
    },
    { 
      accessorKey: 'commission', 
      header: '手續費', 
      size: 80, 
      cell: info => info.getValue()?.toLocaleString(undefined, { minimumFractionDigits: 1, maximumFractionDigits: 1 }) ?? info.getValue() 
    },

    { 
      accessorKey: 'txn_pl', 
      header: '交易盈虧', 
      size: 80, 
      cell: info => {
        const num = Number(info.getValue());
        let color = '';
        if (num > 0) color = '#388e3c';
        else if (num < 0) color = '#d32f2f';
        return <span style={{ color }}>{num?.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 }) ?? info.getValue()}</span>;
      } 
    },
    { 
      accessorKey: 'total_pl', 
      header: '累計盈虧', 
      size: 100, 
      cell: info => {
        const num = Number(info.getValue());
        let color = '';
        if (num > 0) color = '#388e3c';
        else if (num < 0) color = '#d32f2f';
        return <span style={{ color }}>{num?.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 }) ?? info.getValue()}</span>;
      }
    },
    { 
      accessorKey: 'cash_balance', 
      header: '投資餘額', 
      size: 100, 
      cell: info => {
        const num = Math.round(Number(info.getValue() || 0));
        return num.toLocaleString('zh-TW', { minimumFractionDigits: 0, maximumFractionDigits: 0 });
      }
    },
    { 
      accessorKey: 'portfolio_value', 
      header: '資產價值', 
      size: 100, 
      cell: info => {
        const num = Math.round(Number(info.getValue() || 0));
        return num.toLocaleString('zh-TW', { minimumFractionDigits: 0, maximumFractionDigits: 0 });
      }
    },
  ], []);

  // TanStack Table 實例
  const table = useReactTable({
    data: filteredTrades,
    columns: tanColumns,
    state: {
      sorting,
      pagination,
    },
    onSortingChange: setSorting,
    onPaginationChange: setPagination,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
    debugTable: false,
  });

  // 檢查 trades 是否更新
  useEffect(() => {
    console.log("trades updated:", trades);
  }, [trades]);

  const chartTrades = useMemo(() => {
    // 只保留需要的欄位，並根據 ticker 和 episode 過濾
    return trades
      .filter(trade => 
        (selectedStock === '全部' || trade.ticker === selectedStock) &&
        (selectedEpisode === '全部' || String(trade.episode) === String(selectedEpisode))
      )
      .map(trade => ({
        trade_date: trade.trade_date,
        action: trade.action,
        price_per_share: trade.price_per_share,
        quantity: trade.quantity,
      }));
  }, [trades, selectedStock, selectedEpisode]);

  return (
    <>
      <style>
        {`
          .finrl-row-buy {
            background-color:rgba(0, 255, 0, 0.1) !important;
            transition: background 0.2s;
          }
          .finrl-row-buy:hover {
            background-color:rgba(0, 255, 0, 0.2) !important;
          }
          .finrl-row-sell {
            background-color:rgba(255, 0, 0, 0.1) !important;
            transition: background 0.2s;
          }
          .finrl-row-sell:hover {
            background-color:rgba(255, 0, 0, 0.2) !important;
          }
          /* 徹底消除 header 與 body 間隙 */
          .ant-table-thead,
          .ant-table-thead > tr,
          .ant-table-thead > tr > th,
          .ant-table-tbody,
          .ant-table-tbody > tr,
          .ant-table-tbody > tr > td {
            margin: 0 !important;
            padding: 0 !important;
            border: none !important;
            height: 34px !important;
            min-height: 0 !important;
            max-height: 34px !important;
            line-height: 34px !important;
            box-shadow: none !important;
            vertical-align: middle !important;
          }
          .ant-table-thead > tr > th {
            background: #222 !important;
            color: #fff !important;
            font-weight: bold;
          }
          .ant-table-measure-row,
          .ant-table-measure-row > tr,
          .ant-table-measure-row > tr > td {
            height: 0 !important;
            min-height: 0 !important;
            max-height: 0 !important;
            padding: 0 !important;
            line-height: 0 !important;
            border: none !important;
            font-size: 0 !important;
          }
          .ant-table-tbody {
            position: relative !important;
            /* 你也可以嘗試 absolute、sticky，看你想要什麼效果 */
          }
          /* 新增 TanStack Table 樣式 */
          .table-container {

            overflow-y: auto;
            max-height: calc(100vh - 100px);
            width:100%;
          }
          .custom-table {
            width: 100%;
            border-collapse: collapse;
            table-layout: fixed;
            min-width: 800px;
          }
          .custom-table th {
            background: #222 !important;
            color: #fff !important;
            font-weight: bold;
            padding: 4px 10px !important;
            height: 34px !important;
            line-height: 1.2 !important;
            border-bottom: 1px solid #f0f0f0 !important;
            text-align: left;
            position: sticky;
            top: 0;
            z-index: 1;
            white-space: nowrap;
            cursor: pointer;
            user-select: none;
          }
          /* 讓數值型欄位表頭靠右 */
          .custom-table th.col-action_value,
          .custom-table th.col-reward,
          .custom-table th.col-quantity,
          .custom-table th.col-price_per_share,
          .custom-table th.col-amount,
          .custom-table th.col-position,
          .custom-table th.col-commission,
          .custom-table th.col-slippage,
          .custom-table th.col-txn_pl,
          .custom-table th.col-cash_balance,
          .custom-table th.col-portfolio_value,
          .custom-table th.col-total_pl {
            text-align: right !important;
          }
          .custom-table th:hover {
            background: #333 !important;
          }
          .custom-table td {
            padding: 4px 10px !important;
            height: 34px !important;
            line-height: 1.2 !important;
            border-bottom: 1px solid #f0f0f0;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            background: #fff;
            text-align: right;
          }
          .custom-table td:first-child,
          .custom-table td:nth-child(2),
          .custom-table td:nth-child(3) {
            text-align: left;
          }
          .custom-table td.freeze-left {
            position: sticky;
            left: 0;
            z-index: 1;
            background: #fff;
          }
          .custom-table td.freeze-left-second {
            position: sticky;
            left: 100px;
            z-index: 1;
            background: #fff;
          }
          .custom-table tr:hover td {
            background: #f5f5f5;
          }
          .custom-table tr:hover td.freeze-left,
          .custom-table tr:hover td.freeze-left-second {
            background: #f5f5f5;
          }
          .pagination {
            display: flex;
            justify-content: flex-end;
            align-items: center;
            padding: 8px;
            gap: 8px;
          }
          .pagination button {
            padding: 4px 8px;
            border: 1px solid #d9d9d9;
            background: #fff;
            cursor: pointer;
            border-radius: 4px;
          }
          .pagination button:disabled {
            background: #f5f5f5;
            cursor: not-allowed;
          }
          .pagination select {
            padding: 4px;
            border: 1px solid #d9d9d9;
            border-radius: 4px;
          }
        `}
      </style>
      <div>
        {/* Switch 切換按鈕和股票選擇按鈕組 */}
        <Row justify="start" style={{ marginBottom: 16 }}>
          <Col>
            <Switch
              checkedChildren="圖表"
              unCheckedChildren="表格"
              checked={viewMode === 'chart'}
              onChange={handleViewModeChange}
              style={{ backgroundColor: viewMode === 'table' ? '#1890ff' : '#52c41a' }}
            />
          </Col>
          <Col style={{ marginLeft: 16 }}>
            <Radio.Group
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
              buttonStyle="solid"
              style={{ marginRight: 16 }}
            >
              <Radio.Button value="全部">全部</Radio.Button>
              <Radio.Button value="T">訓練</Radio.Button>
              <Radio.Button value="B">回測</Radio.Button>
            </Radio.Group>
          </Col>
          <Col style={{ marginLeft: 16 }}>
            {stockList.length > 0 && (
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <Input
                  style={{ width: 80 }}
                  value={stockInputValue}
                  onChange={handleStockInputChange}
                  onPressEnter={handleStockInputPressEnter}
                  placeholder="股票代碼"
                  allowClear={false}
                />
                <Button onClick={() => setStockDialogOpen(true)}>
                  選擇股票
                </Button>
                <Modal
                  open={stockDialogOpen}
                  onCancel={() => setStockDialogOpen(false)}
                  footer={null}
                  title="選擇股票"
                  width={500}
                  bodyStyle={{ padding: 16 }}
                >
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 8 }}>
                    {stockList
                      .filter((stock) => viewMode === 'table' || stock !== '全部')
                      .map((stock) => (
                        <Button
                          key={stock}
                          type={stock === selectedStock ? 'primary' : 'default'}
                          style={{ margin: 0 }}
                          onClick={() => handleStockChange(stock)}
                        >
                          {stock}
                        </Button>
                      ))}
                  </div>
                </Modal>
              </div>
            )}
          </Col>
          {/* 回合選擇：左側可輸入欄位，右側按鈕彈出 Dialog grid */}
          <Col style={{ marginLeft: 16, minWidth: 180, display: 'flex', alignItems: 'center', gap: 8 }}>
            <Input
              style={{ width: 80 }}
              value={selectedEpisode}
              onChange={e => setSelectedEpisode(e.target.value)}
              placeholder="回合編號"
              onPressEnter={e => setSelectedEpisode(e.target.value)}
              allowClear={false}
            />
            <Button onClick={() => setEpisodeDialogOpen(true)}>
              選擇回合
            </Button>
            <Modal
              open={episodeDialogOpen}
              onCancel={() => setEpisodeDialogOpen(false)}
              footer={null}
              title="選擇回合"
              width={500}
              bodyStyle={{ padding: 16 }}
            >
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 8 }}>
                {episodeList.map(ep => (
                  <Button
                    key={ep}
                    type={String(ep) === String(selectedEpisode) ? 'primary' : 'default'}
                    style={{ margin: 0 }}
                    onClick={() => {
                      setSelectedEpisode(String(ep));
                      setEpisodeDialogOpen(false);
                    }}
                  >
                    {ep}
                  </Button>
                ))}
              </div>
            </Modal>
          </Col>
        </Row>

        {/* 根據 viewMode 顯示表格或圖表 */}
        {viewMode === 'table' ? (
          <>
            <div className="table-container">
              <table className="custom-table">
                <thead>
                  {table.getHeaderGroups().map(headerGroup => (
                    <tr key={headerGroup.id}>
                      {headerGroup.headers.map((header, index) => (
                        <th
                          key={header.id}
                          style={{ width: header.column.columnDef.size }}
                          className={
                            (index === 0 ? 'freeze-left ' : '') +
                            (index === 1 ? 'freeze-left-second ' : '') +
                            `col-${header.column.id}`
                          }
                          onClick={header.column.getToggleSortingHandler()}
                        >
                          {flexRender(
                            header.column.columnDef.header,
                            header.getContext()
                          )}
                          {{
                            asc: ' 🔼',
                            desc: ' 🔽',
                          }[header.column.getIsSorted()] ?? null}
                        </th>
                      ))}
                    </tr>
                  ))}
                </thead>
                <tbody>
                  {table.getRowModel().rows.map(row => (
                    <tr key={row.id} className={row.original.action === 'buy' ? 'finrl-row-buy' : row.original.action === 'sell' ? 'finrl-row-sell' : ''}>
                      {row.getVisibleCells().map((cell, index) => (
                        <td
                          key={cell.id}
                          style={{ width: cell.column.columnDef.size }}
                          className={index === 0 ? 'freeze-left' : index === 1 ? 'freeze-left-second' : ''}
                        >
                          {flexRender(cell.column.columnDef.cell, cell.getContext())}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="pagination">
              <button
                onClick={() => table.setPageIndex(0)}
                disabled={!table.getCanPreviousPage()}
              >
                {'<<'}
              </button>
              <button
                onClick={() => table.previousPage()}
                disabled={!table.getCanPreviousPage()}
              >
                {'<'}
              </button>
              <button
                onClick={() => table.nextPage()}
                disabled={!table.getCanNextPage()}
              >
                {'>'}
              </button>
              <button
                onClick={() => table.setPageIndex(table.getPageCount() - 1)}
                disabled={!table.getCanNextPage()}
              >
                {'>>'}
              </button>
              <span>
                第 {table.getState().pagination.pageIndex + 1} 頁，共 {table.getPageCount()} 頁
              </span>
              <select
                value={table.getState().pagination.pageSize}
                onChange={e => {
                  table.setPageSize(Number(e.target.value))
                }}
              >
                {[10, 20, 30, 40, 50].map(pageSize => (
                  <option key={pageSize} value={pageSize}>
                    每頁 {pageSize} 筆
                  </option>
                ))}
              </select>
            </div>
          </>
        ) : (
          <div style={{ 
            margin: '0 1px',           
            textAlign: 'center', 
            height: '650px',
            backgroundColor: '#fff',
            borderRadius: '8px',
            boxShadow: '0 1px 3px rgba(0,0,0,0.1)'
          }}>
            {chartLoading ? (
              <div>加載中...</div>
            ) : (
              <KChartRL data={priceData} trades={chartTrades} />
            )}
          </div>
        )}
      </div>
    </>
  );
});

FinRLTxnTab.propTypes = {
  modelId: PropTypes.string.isRequired,
};

// 使用 React.memo 包裝組件
export default React.memo(FinRLTxnTab);

