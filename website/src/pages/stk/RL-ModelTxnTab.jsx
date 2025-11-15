import React, { useState, useEffect, forwardRef, useImperativeHandle } from 'react';
import { Table, message } from 'antd';
import axios from 'axios';
import PropTypes from 'prop-types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

// 格式化數值，添加千分位，保留2位小數
const formatNumber = (value) => {
  if (value === null || value === undefined) return '-';
  return Number(value).toLocaleString('zh-TW', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
};

// 格式化整數，添加千分位
const formatInteger = (value) => {
  if (value === null || value === undefined) return '-';
  return Number(value).toLocaleString('zh-TW', {
    minimumFractionDigits: 0,
    maximumFractionDigits: 0
  });
};

// 格式化百分比，保留2位小數
const formatPercent = (value) => {
  if (value === null || value === undefined) return '-';
  return `${(Number(value) * 100).toFixed(2)}%`;
};

// 數值渲染函數，負值顯示紅色
const renderNumber = (value) => {
  if (value === null || value === undefined) return '-';
  const numValue = Number(value);
  const color = numValue < 0 ? '#ff4d4f' : '#000000';
  return <span style={{ color, textAlign: 'right', display: 'block' }}>{formatNumber(value)}</span>;
};

// 整數渲染函數，負值顯示紅色
const renderInteger = (value) => {
  if (value === null || value === undefined) return '-';
  const numValue = Number(value);
  const color = numValue < 0 ? '#ff4d4f' : '#000000';
  return <span style={{ color, textAlign: 'right', display: 'block' }}>{formatInteger(value)}</span>;
};

// 百分比渲染函數，負值顯示紅色
const renderPercent = (value) => {
  if (value === null || value === undefined) return '-';
  const numValue = Number(value);
  const color = numValue < 0 ? '#ff4d4f' : '#000000';
  return <span style={{ color, textAlign: 'right', display: 'block' }}>{formatPercent(value)}</span>;
};

// 持倉渲染函數（除以1000後取整）
const renderPosition = (value) => {
  if (value === null || value === undefined) return '-';
  const numValue = Math.floor(Number(value) / 1000);
  const color = numValue < 0 ? '#ff4d4f' : '#000000';
  return <span style={{ color, textAlign: 'right', display: 'block' }}>{formatInteger(numValue)}</span>;
};

// 持倉價值渲染函數（取整）
const renderQohValue = (value) => {
  if (value === null || value === undefined) return '-';
  const numValue = Math.floor(Number(value));
  const color = numValue < 0 ? '#ff4d4f' : '#000000';
  return <span style={{ color, textAlign: 'right', display: 'block' }}>{formatInteger(numValue)}</span>;
};

// 數量渲染函數，根據動作決定顏色
const renderQuantity = (value, record) => {
  if (value === null || value === undefined) return '-';
  const numValue = Number(value);
  let color = '#000000'; // 默認黑色
  
  // 根據動作決定顏色
  if (record.action === 1) { // 買入
    color = '#52c41a'; // 綠色
  } else if (record.action === -1) { // 賣出
    color = '#ff4d4f'; // 紅色
  }
  
  return <span style={{ color, textAlign: 'right', display: 'block' }}>{formatInteger(numValue)}</span>;
};

const RLModelTxnTab = forwardRef((props, ref) => {
  const [loading, setLoading] = useState(false);
  const [tradeHistory, setTradeHistory] = useState([]);
  const [stockFilters, setStockFilters] = useState([]);
  const [episodeFilters, setEpisodeFilters] = useState([]);
  const [pageSize, setPageSize] = useState(50);

  // 定义表格列
  const columns = [
    {
      title: '股票',
      dataIndex: 'ticker',
      key: 'ticker',
      width: 60,
      fixed: 'left',
      filters: stockFilters,
      onFilter: (value, record) => record.ticker === value,
      filterSearch: true,
    },
    {
      title: '回',
      dataIndex: 'episode',
      key: 'episode',
      width: 60,
      fixed: 'left',
      sorter: (a, b) => a.episode - b.episode,
      filters: episodeFilters,
      onFilter: (value, record) => record.episode === value,
      filterSearch: true,
    },
    {
      title: '步骤',
      dataIndex: 'step',
      key: 'step',
      width: 60,
      sorter: (a, b) => a.step - b.step,
    },
    {
      title: '交易日期',
      dataIndex: 'trade_date',
      key: 'trade_date',
      width: 80,
      sorter: (a, b) => new Date(a.trade_date) - new Date(b.trade_date),
      render: (date) => {
        if (!date) return '-';
        const d = new Date(date);
        return d.toISOString().split('T')[0];
      }
    },
    {
      title: '动作',
      dataIndex: 'action',
      key: 'action',
      width: 50,
      render: (action) => {
        const actionMap = {
          '-1': '卖出',
          '0': '持有',
          '1': '买入'
        };
        return actionMap[action] || action;
      },
    },
    {
      title: '数量',
      dataIndex: 'quantity',
      key: 'quantity',
      width: 80,
      sorter: (a, b) => a.quantity - b.quantity,
      align: 'right',
      render: renderQuantity,
    },
    {
      title: '持仓',
      dataIndex: 'position',
      key: 'position',
      width: 80,
      sorter: (a, b) => a.position - b.position,
      align: 'right',
      render: renderPosition,
    },
    {
      title: '交易金额',
      dataIndex: 'amount',
      key: 'amount',
      width: 80,
      sorter: (a, b) => a.amount - b.amount,
      align: 'right',
      render: renderNumber,
    },
    {
      title: '成交价',
      dataIndex: 'price_per_share',
      key: 'price_per_share',
      width: 90,
      sorter: (a, b) => a.price_per_share - b.price_per_share,
      align: 'right',
      render: renderNumber,
    },
    {
      title: '总奖励',
      dataIndex: 'total_reward',
      key: 'total_reward',
      width: 100,
      sorter: (a, b) => a.total_reward - b.total_reward,
      align: 'right',
      render: renderNumber,
    },
    {
      title: '持仓价值',
      dataIndex: 'qoh_value',
      key: 'qoh_value',
      width: 80,
      sorter: (a, b) => a.qoh_value - b.qoh_value,
      align: 'right',
      render: renderQohValue,
    },
    {
      title: '持仓成本',
      dataIndex: 'qoh_cost',
      key: 'qoh_cost',
      width: 80,
      sorter: (a, b) => a.qoh_cost - b.qoh_cost,
      align: 'right',
      render: renderNumber,
    },
    {
      title: '累计盈亏',
      dataIndex: 'total_pl',
      key: 'total_pl',
      width: 80,
      sorter: (a, b) => a.total_pl - b.total_pl,
      align: 'right',
      render: renderNumber,
    },
    {
      title: '现金余额',
      dataIndex: 'cash_balance',
      key: 'cash_balance',
      width: 80,
      sorter: (a, b) => a.cash_balance - b.cash_balance,
      align: 'right',
      render: renderNumber,
    }
  ];

  // 获取交易历史数据
  const fetchTradeHistory = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE_URL}/api/rl_training/trade-history`);
      if (response.data.success) {
        const data = response.data.data;
        setTradeHistory(data);
        
        // 計算最大step值
        const maxStep = Math.max(...data.map(item => item.step));
        // 設置分頁大小為最大step值，確保每個回合的所有步驟都能顯示在同一頁
        setPageSize(maxStep);
        
        // 生成股票代码筛选选项
        const uniqueStocks = [...new Set(data.map(item => item.ticker))];
        setStockFilters(uniqueStocks.map(stock => ({
          text: stock,
          value: stock
        })));

        // 生成回合筛选选项
        const uniqueEpisodes = [...new Set(data.map(item => item.episode))];
        uniqueEpisodes.sort((a, b) => a - b);
        setEpisodeFilters(uniqueEpisodes.map(episode => ({
          text: `第 ${episode} 回合`,
          value: episode
        })));
      } else {
        message.error('获取交易历史失败：' + response.data.error);
      }
    } catch (error) {
      message.error('获取交易历史时发生错误：' + error.message);
    } finally {
      setLoading(false);
    }
  };

  useImperativeHandle(ref, () => ({
    fetchTradeHistory
  }));

  useEffect(() => {
    fetchTradeHistory();
  }, []);

  return (
    <Table
      columns={columns}
      dataSource={tradeHistory}
      loading={loading}
      rowKey="id"
      scroll={{ 
        x: 1400,  // 增加水平滾動範圍
        y: 'calc(100vh - 350px)'
      }}
      size="small"
      pagination={{
        pageSize: pageSize,
        showSizeChanger: true,
        showQuickJumper: true,
        showTotal: (total) => `共 ${total} 条记录`,
        onShowSizeChange: (current, size) => {
          setPageSize(size);
        }
      }}
      sticky
    />
  );
});

RLModelTxnTab.propTypes = {};

export default RLModelTxnTab;
