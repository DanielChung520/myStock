import React, { useState, useEffect, forwardRef, useRef, useMemo, useCallback } from 'react';
import { message, Switch, Row, Col, Radio, Input, Button, Modal } from 'antd';
import axios from 'axios';
import PropTypes from 'prop-types';
import * as echarts from 'echarts';
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  flexRender,
} from '@tanstack/react-table';

const FinRLEvalueTab = forwardRef(({ modelId, apiBaseUrl }, ref) => {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);
  const [loading, setLoading] = useState(false);
  const [evals, setEvals] = useState([]);
  const [viewMode, setViewMode] = useState('table');
  const [selectedStock, setSelectedStock] = useState('全部');
  const [selectedEpisode, setSelectedEpisode] = useState('全部');
  const [stockList, setStockList] = useState([]);
  const [sorting, setSorting] = useState([]);
  const [selectedType, setSelectedType] = useState('全部');
  const [stockDialogOpen, setStockDialogOpen] = useState(false);
  const [stockInputValue, setStockInputValue] = useState('');

  // 使用 useCallback 優化 fetchEvalue
  const fetchEvalue = useCallback(async () => {
    if (modelId) {
      setLoading(true);
      try {
        const response = await axios.get(`${apiBaseUrl}/api/rl_data/evaluation/${modelId}`);
        if (
          response.data &&
          response.data.evaluations &&
          Array.isArray(response.data.evaluations.data)
        ) {
          const formatted = response.data.evaluations.data.map((item, idx) => ({
            ...item,
            id: item.id || `${modelId}_${item.episode || 0}_${item.ticker || ''}_${idx}`,
          }));
          setEvals(formatted);
          const uniqueStocks = [...new Set(formatted.map((item) => item.ticker))];
          setStockList(['全部', ...uniqueStocks]);
        } else {
          throw new Error('獲取評估資料失敗：數據為空');
        }
      } catch (error) {
        console.error('獲取評估資料失敗:', error);
        message.error('獲取評估資料失敗：' + error.message);
      } finally {
        setLoading(false);
      }
    }
  }, [modelId, apiBaseUrl]);

  useEffect(() => {
    fetchEvalue();
  }, [modelId]);

  React.useImperativeHandle(ref, () => ({
    fetchEvalue,
  }));

  // 定義列配置
  const columns = useMemo(() => [
    {
      accessorKey: 'episode',
      header: '回合',
      size: 60,
      enableSorting: false,
    },
    {
      accessorKey: 'ticker',
      header: '股票',
      size: 80,
    },
    {
      accessorKey: 'total_trades',
      header: '交易次',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>{value}</span>;
      },
    },
    {
      accessorKey: 'win_rate',
      header: '勝率',
      size: 70,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value) * 100).toFixed(1) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'total_pl',
      header: '總損益',
      size: 120,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value ? Number(value).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) : value}
        </span>;
      },
    },
    {
      accessorKey: 'sharpe_ratio',
      header: '夏普%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value) * 100).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'sortino_ratio',
      header: '索提諾%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value) * 100).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'max_drawdown',
      header: '回撤%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value) * 100).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'volatility',
      header: '波動%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value) * 100).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'avg_return',
      header: 'D-avg%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value) * 100).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'return_30d',
      header: 'D30%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value)).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'return_90d',
      header: 'D90%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value)).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'return_180d',
      header: 'D180%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value)).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'return_360d',
      header: 'D360%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value)).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'annual_return',
      header: 'annual%',
      size: 100,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value)).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'position_pl',
      header: '持倉損益',
      size: 100,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value ? Number(value).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) : value}
        </span>;
      },
    },
    {
      accessorKey: 'cash_ratio',
      header: 'Cash%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value) * 100).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'portfolio_value',
      header: '投資組合價值',
      size: 120,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value ? Number(value).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) : value}
        </span>;
      },
    },
    {
      accessorKey: 'daily_return',
      header: 'daily%',
      size: 90,
      cell: ({ getValue }) => {
        const value = getValue();
        return <span style={{ color: Number(value) < 0 ? '#d32f2f' : undefined }}>
          {value !== undefined ? (Number(value)).toFixed(2) + '%' : ''}
        </span>;
      },
    },
    {
      accessorKey: 'timestamp',
      header: '記錄時間',
      size: 240,
    },
  ], []);

  // 使用 useMemo 優化過濾邏輯
  const filteredEvals = useMemo(() => {
    return evals.filter(item => {
      const stockMatch = selectedStock === '全部' ? true : item.ticker === selectedStock;
      const episodeMatch = selectedEpisode === '全部' ? true : String(item.episode) === String(selectedEpisode);
      const typeMatch = selectedType === '全部' ? true : item.type === selectedType;
      return stockMatch && episodeMatch && typeMatch;
    });
  }, [evals, selectedStock, selectedEpisode, selectedType]);

  // 使用 useMemo 優化表格配置
  const table = useReactTable({
    data: filteredEvals,
    columns,
    state: {
      sorting,
    },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    debugTable: false,
  });

  // 使用 useCallback 優化事件處理
  const handleViewModeChange = useCallback((checked) => {
    setViewMode(checked ? 'chart' : 'table');
    setSelectedEpisode('全部');
  }, []);

  const handleStockChange = useCallback((stock) => {
    setSelectedStock(stock);
    setStockInputValue(stock === '全部' ? '' : stock);
    setSelectedEpisode('全部');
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

  // 取得所有 episode
  const episodeList = React.useMemo(() => {
    if (viewMode !== 'chart' || selectedStock === '全部') return [];
    const episodes = evals
      .filter(item => item.ticker === selectedStock)
      .map(item => item.episode)
      .filter(e => e !== undefined && e !== null);
    return ['全部', ...Array.from(new Set(episodes)).sort((a, b) => a - b)];
  }, [evals, selectedStock, viewMode]);

  // 定義比率欄位與金額欄位
  const ratioFields = [
    { key: 'win_rate', name: '勝率', color: '#1976d2', format: v => Number(v) * 100 },
    { key: 'sharpe_ratio', name: '夏普%', color: '#388e3c', format: v => Number(v) * 100 },
    { key: 'sortino_ratio', name: '索提諾%', color: '#fbc02d', format: v => Number(v) * 100 },
    { key: 'max_drawdown', name: '回撤%', color: '#d32f2f', format: v => Number(v) * 100 },
    { key: 'volatility', name: '波動%', color: '#7b1fa2', format: v => Number(v) * 100 },
    { key: 'avg_return', name: 'D-avg%', color: '#0288d1', format: v => Number(v) * 100 },
    { key: 'return_30d', name: 'D30%', color: '#0097a7', format: v => Number(v) },
    { key: 'return_90d', name: 'D90%', color: '#43a047', format: v => Number(v) },
    { key: 'return_180d', name: 'D180%', color: '#f57c00', format: v => Number(v) },
    { key: 'return_360d', name: 'D360%', color: '#c2185b', format: v => Number(v) },
    { key: 'annual_return', name: 'annual%', color: '#512da8', format: v => Number(v) },
    { key: 'cash_ratio', name: 'Cash%', color: '#607d8b', format: v => Number(v) * 100 },
    { key: 'daily_return', name: 'daily%', color: '#455a64', format: v => Number(v) },
  ];

  const amountFields = [
    { key: 'total_pl', name: '總損益', color: '#1976d2' },
    { key: 'position_pl', name: '持倉損益', color: '#388e3c' },
    { key: 'portfolio_value', name: '投資組合價值', color: '#fbc02d' },
  ];

  // 修改 getChartOption 函數
  const getChartOption = () => {
    if (!evals.length) return {};

    // 過濾資料（加入 type 過濾）
    const filteredData = evals.filter(item => {
      const stockMatch = selectedStock === '全部' ? true : item.ticker === selectedStock;
      const episodeMatch = selectedEpisode === '全部' ? true : String(item.episode) === String(selectedEpisode);
      const typeMatch = selectedType === '全部' ? true : item.type === selectedType;
      return stockMatch && episodeMatch && typeMatch;
    });

    // 以回合為 X 軸，但要按照 type 分組
    const episodes = filteredData.map(e => e.episode).filter(e => e !== undefined && e !== null);

    // 比率資料，根據 type 分組
    const ratioSeries = ratioFields.map(field => {
      if (selectedType === '全部') {
        // 如果選擇全部，則分別創建訓練和回測的系列
        return [
          {
            name: `${field.name}(訓練)`,
            type: 'line',
            yAxisIndex: 0,
            data: filteredData
              .filter(e => e.type === 'T')
              .map(e => {
                const v = field.format(e[field.key]);
                return isNaN(v) ? 0 : v;
              }),
            showSymbol: false,
            lineStyle: { width: 2, color: field.color, type: 'solid' },
            itemStyle: { color: field.color },
            tooltip: {
              valueFormatter: (value) => `${Number(value).toFixed(2)}%`
            }
          },
          {
            name: `${field.name}(回測)`,
            type: 'line',
            yAxisIndex: 0,
            data: filteredData
              .filter(e => e.type === 'B')
              .map(e => {
                const v = field.format(e[field.key]);
                return isNaN(v) ? 0 : v;
              }),
            showSymbol: false,
            lineStyle: { width: 2, color: field.color, type: 'dashed' },
            itemStyle: { color: field.color },
            tooltip: {
              valueFormatter: (value) => `${Number(value).toFixed(2)}%`
            }
          }
        ];
      } else {
        // 如果選擇特定類型，則只創建一個系列
        return [{
          name: field.name,
          type: 'line',
          yAxisIndex: 0,
          data: filteredData.map(e => {
            const v = field.format(e[field.key]);
            return isNaN(v) ? 0 : v;
          }),
          showSymbol: false,
          lineStyle: { width: 2, color: field.color },
          itemStyle: { color: field.color },
          tooltip: {
            valueFormatter: (value) => `${Number(value).toFixed(2)}%`
          }
        }];
      }
    }).flat(); // 展平數組

    // 金額資料，同樣根據 type 分組
    const amountSeries = amountFields.map(field => {
      if (selectedType === '全部') {
        return [
          {
            name: `${field.name}(訓練)`,
            type: 'bar',
            yAxisIndex: 1,
            data: filteredData
              .filter(e => e.type === 'T')
              .map(e => {
                const v = Number(e[field.key]);
                return isNaN(v) ? 0 : v;
              }),
            barMaxWidth: 24,
            itemStyle: { color: field.color, opacity: 0.8 },
            tooltip: {
              valueFormatter: (value) => Number(value).toLocaleString(undefined, {
                minimumFractionDigits: 1,
                maximumFractionDigits: 1
              })
            }
          },
          {
            name: `${field.name}(回測)`,
            type: 'bar',
            yAxisIndex: 1,
            data: filteredData
              .filter(e => e.type === 'B')
              .map(e => {
                const v = Number(e[field.key]);
                return isNaN(v) ? 0 : v;
              }),
            barMaxWidth: 24,
            itemStyle: { 
              color: field.color, 
              opacity: 0.5,
              borderType: 'dashed',
              borderWidth: 2
            },
            tooltip: {
              valueFormatter: (value) => Number(value).toLocaleString(undefined, {
                minimumFractionDigits: 1,
                maximumFractionDigits: 1
              })
            }
          }
        ];
      } else {
        return [{
          name: field.name,
          type: 'bar',
          yAxisIndex: 1,
          data: filteredData.map(e => {
            const v = Number(e[field.key]);
            return isNaN(v) ? 0 : v;
          }),
          barMaxWidth: 24,
          itemStyle: { color: field.color },
          tooltip: {
            valueFormatter: (value) => Number(value).toLocaleString(undefined, {
              minimumFractionDigits: 1,
              maximumFractionDigits: 1
            })
          }
        }];
      }
    }).flat(); // 展平數組

    return {
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'cross' }
      },
      legend: {
        data: [...ratioSeries.map(s => s.name), ...amountSeries.map(s => s.name)],
        type: 'scroll',
        top: 0
      },
      grid: {
        top: 60,
        left: 60,
        right: 60,
        bottom: 40,
        containLabel: true
      },
      dataZoom: [
        { type: 'inside', start: 0, end: 100 },
        { type: 'slider', start: 0, end: 100 }
      ],
      xAxis: {
        type: 'category',
        data: episodes,
        name: '回合'
      },
      yAxis: [
        {
          type: 'value',
          name: '比率 (%)',
          position: 'left',
          axisLabel: { formatter: '{value}%' }
        },
        {
          type: 'value',
          name: '金額',
          position: 'right',
          axisLabel: { formatter: value => Number(value).toLocaleString() }
        }
      ],
      series: [...ratioSeries, ...amountSeries]
    };
  };

  // 修改圖表初始化的 useEffect 依賴項，加入 selectedType
  useEffect(() => {
    if (viewMode === 'chart' && chartRef.current) {
      if (!chartInstance.current) {
        chartInstance.current = echarts.init(chartRef.current);
      }
      const option = getChartOption();
      chartInstance.current.setOption(option, true); // 添加 true 參數以完全重置圖表
    }

    return () => {
      if (chartInstance.current) {
        chartInstance.current.dispose();
        chartInstance.current = null;
      }
    };
  }, [viewMode, evals, selectedStock, selectedEpisode, selectedType]); // 添加 selectedType 到依賴項

  // 處理視窗大小變化
  useEffect(() => {
    const handleResize = () => {
      if (chartInstance.current) {
        chartInstance.current.resize();
      }
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return (
    <>
      <style>
        {`
          .finrl-row-buy {
            background-color: #ffe5d0 !important;
            transition: background 0.2s;
          }
          .finrl-row-buy:hover {
            background-color: #ffb899 !important;
          }
          .finrl-row-sell {
            background-color: #f3e6fa !important;
            transition: background 0.2s;
          }
          .finrl-row-sell:hover {
            background-color: #d1a6f7 !important;
          }
          .custom-table {
            width: 100%;
            border-collapse: collapse;
            table-layout: fixed;
            min-width: 2000px;
          }
          .custom-table th {
            background: #222 !important;
            color: #fff !important;
            font-weight: bold;
            padding: 4px 10px !important;
            height: 40px !important;
            line-height: 1.2 !important;
            border-bottom: 1px solid #f0f0f0 !important;
            text-align: left;
            position: sticky;
            top: 0;
            z-index: 1;
            white-space: nowrap;
          }
          .custom-table th.freeze-left {
            position: sticky;
            left: 0;
            z-index: 2;
            background: #222 !important;
          }
          .custom-table th.freeze-left-second {
            position: sticky;
            left: 60px;
            z-index: 2;
            background: #222 !important;
          }
          .custom-table td {
            padding: 4px 10px !important;
            height: 32px !important;
            line-height: 1.2 !important;
            border-bottom: 1px solid #f0f0f0;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            background: #fff;
          }
          .custom-table td.freeze-left {
            position: sticky;
            left: 0;
            z-index: 1;
            background: #fff;
          }
          .custom-table td.freeze-left-second {
            position: sticky;
            left: 60px;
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
          .table-container {
            height: calc(100vh - 250px);
            overflow: auto;
            position: relative;
            will-change: transform;
          }
          .table-container::-webkit-scrollbar {
            width: 8px;
            height: 8px;
          }
          .table-container::-webkit-scrollbar-track {
            background: #f1f1f1;
          }
          .table-container::-webkit-scrollbar-thumb {
            background: #888;
            border-radius: 4px;
          }
          .table-container::-webkit-scrollbar-thumb:hover {
            background: #555;
          }
        `}
      </style>
      <div>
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
          <Col>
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
        </Row>
        {viewMode === 'table' ? (
          <div className="table-container">
            <table className="custom-table">
              <thead>
                {table.getHeaderGroups().map(headerGroup => (
                  <tr key={headerGroup.id}>
                    {headerGroup.headers.map((header, index) => (
                      <th
                        key={header.id}
                        style={{ width: header.column.columnDef.size }}
                        onClick={header.column.getToggleSortingHandler()}
                        className={index === 0 ? 'freeze-left' : index === 1 ? 'freeze-left-second' : ''}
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
                  <tr key={row.id}>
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
        ) : (
          <div style={{ 
            margin: '0 24px',           
            textAlign: 'center', 
            height: '650px',
            backgroundColor: '#fff',
            borderRadius: '8px',
            boxShadow: '0 1px 3px rgba(0,0,0,0.1)'
          }}>
            <div ref={chartRef} style={{ height: '100%', width: '100%' }} />
          </div>
        )}
      </div>
    </>
  );
});

FinRLEvalueTab.propTypes = {
  modelId: PropTypes.string.isRequired,
  apiBaseUrl: PropTypes.string.isRequired,
};

export default React.memo(FinRLEvalueTab);