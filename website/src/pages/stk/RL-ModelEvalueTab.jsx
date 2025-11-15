import React, { useState, useEffect, forwardRef, useImperativeHandle } from 'react';
import { Card, message, Select, DatePicker, Space, Switch, Radio, Table } from 'antd';
import axios from 'axios';
import PropTypes from 'prop-types';
import ReactECharts from 'echarts-for-react';

const { RangePicker } = DatePicker;
const { Option } = Select;

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

// 定义指标分组
const METRIC_GROUPS = {
  RETURNS: {
    name: '收益指标',
    metrics: ['total_reward', 'total_pl', 'return_daily', 'return_cumulative']
  },
  CAPITAL: {
    name: '资金指标',
    metrics: ['cash_balance', 'available_cash', 'cash_utilization', 'total_position_value']
  },
  RISK: {
    name: '风险指标',
    metrics: ['sharpe_ratio', 'sortino_ratio', 'max_drawdown', 'volatility', 'var_95', 'cvar_95']
  }
};

const RLModelEvalueTab = forwardRef((props, ref) => {
  const { taskId } = props;
  const [evaluations, setEvaluations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [viewMode, setViewMode] = useState('chart'); // 'chart' or 'table'
  const [filterMode, setFilterMode] = useState('all'); // 'all' or ticker

  // 获取模型评估数据
  const fetchEvaluations = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/api/rl_training/model-evaluations/task/${taskId || 'null'}`);
      if (response.data.success) {
        setEvaluations(response.data.data);
      } else {
        message.error('获取模型评估数据失败');
      }
    } catch (error) {
      message.error('获取模型评估数据失败');
      console.error('Error fetching evaluations:', error);
    } finally {
      setLoading(false);
    }
  };

  // 获取所有唯一的股票代码
  const getUniqueTickers = () => {
    return [...new Set(evaluations.map(e => e.ticker))];
  };

  // 处理视图模式切换
  const handleViewModeChange = (e) => {
    setViewMode(e.target.value);
  };

  // 处理筛选模式切换
  const handleFilterModeChange = (e) => {
    setFilterMode(e.target.value);
  };

  // 获取筛选后的数据
  const getFilteredData = () => {
    if (filterMode === 'all') {
      // 按回合数分组
      const groupedByEpisode = evaluations.reduce((acc, curr) => {
        const episode = curr.metrics.episode;
        if (!acc[episode]) {
          acc[episode] = [];
        }
        acc[episode].push(curr);
        return acc;
      }, {});

      // 計算每個回合的平均值和總和
      return Object.entries(groupedByEpisode).map(([episode, group]) => {
        const metrics = {
          episode: parseInt(episode),
          // 比率相關指標取平均
          win_rate: group.reduce((sum, item) => sum + item.metrics.win_rate, 0) / group.length,
          sharpe_ratio: group.reduce((sum, item) => sum + item.metrics.sharpe_ratio, 0) / group.length,
          sortino_ratio: group.reduce((sum, item) => sum + item.metrics.sortino_ratio, 0) / group.length,
          volatility: group.reduce((sum, item) => sum + item.metrics.volatility, 0) / group.length,
          max_drawdown: group.reduce((sum, item) => sum + item.metrics.max_drawdown, 0) / group.length,
          var_95: group.reduce((sum, item) => sum + item.metrics.var_95, 0) / group.length,
          cvar_95: group.reduce((sum, item) => sum + item.metrics.cvar_95, 0) / group.length,
          position_return: group.reduce((sum, item) => sum + item.metrics.position_return, 0) / group.length,
          // 金額相關指標取總和
          total_reward: group.reduce((sum, item) => sum + item.metrics.total_reward, 0),
          position_value: group.reduce((sum, item) => sum + item.metrics.position_value, 0),
          // 其他指標
          total_trades: group.reduce((sum, item) => sum + item.metrics.total_trades, 0),
          episode_time: group.reduce((sum, item) => sum + item.metrics.episode_time, 0) / group.length,
          ttl_pl: group.reduce((sum, item) => sum + item.metrics.ttl_pl, 0),
          total_pl_realized: group.reduce((sum, item) => sum + item.metrics.total_pl_realized, 0),
          qoh_value: group.reduce((sum, item) => sum + item.metrics.qoh_value, 0),
          cash_balance: group.reduce((sum, item) => sum + item.metrics.cash_balance, 0),
          assets_amt: group.reduce((sum, item) => sum + item.metrics.assets_amt, 0)
        };

        return {
          id: `all_${episode}`,
          ticker: '全部',
          metrics
        };
      });
    }
    return evaluations.filter(e => e.ticker === filterMode);
  };

  useEffect(() => {
    if (taskId) {
      fetchEvaluations();
    }
  }, [taskId]);

  useImperativeHandle(ref, () => ({
    refresh: fetchEvaluations
  }));

  // 获取图表配置
  const getChartOption = () => {
    if (!evaluations.length) return {};

    const filteredData = getFilteredData();
    const episodes = filteredData.map(e => e.metrics.episode);

    // 比率相關指標
    const ratioMetrics = [
      { key: 'win_rate', name: '勝率', render: v => (v * 100).toFixed(2) + '%' },
      { key: 'sharpe_ratio', name: '夏普比率', render: v => v.toFixed(4) },
      { key: 'sortino_ratio', name: '索提諾比率', render: v => v.toFixed(4) },
      { key: 'volatility', name: '波動率', render: v => v.toFixed(2) + '%' },
      { key: 'max_drawdown', name: '最大回撤', render: v => (v * 100).toFixed(2) + '%' },
      { key: 'var_95', name: '95% VaR', render: v => (v * 100).toFixed(2) + '%' },
      { key: 'cvar_95', name: '95% CVaR', render: v => (v * 100).toFixed(2) + '%' },
      { key: 'position_return', name: '持倉回報', render: v => (v * 100).toFixed(2) + '%' }
    ];

    // 金額相關指標
    const amountMetrics = [
      { key: 'ttl_pl', name: '累計損益', render: v => v.toLocaleString('zh-TW') },
      { key: 'total_pl_realized', name: '已實現損益', render: v => v.toLocaleString('zh-TW') },
      { key: 'qoh_value', name: '持倉價值', render: v => v.toLocaleString('zh-TW') },
      { key: 'cash_balance', name: '現金餘額', render: v => v.toLocaleString('zh-TW') },
      { key: 'assets_amt', name: '資產總額', render: v => v.toLocaleString('zh-TW') }
    ];

    // 生成比率相關的線圖系列
    const ratioSeries = ratioMetrics.map(metric => ({
      name: metric.name,
      type: 'line',
      yAxisIndex: 0,
      data: filteredData.map(e => e.metrics[metric.key]),
      tooltip: {
        valueFormatter: metric.render
      }
    }));

    // 生成金額相關的柱狀圖系列
    const amountSeries = amountMetrics.map(metric => ({
      name: metric.name,
      type: 'bar',
      yAxisIndex: 1,
      data: filteredData.map(e => e.metrics[metric.key]),
      tooltip: {
        valueFormatter: metric.render
      }
    }));

    return {
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross'
        }
      },
      legend: {
        data: [...ratioMetrics.map(m => m.name), ...amountMetrics.map(m => m.name)],
        type: 'scroll',
        top: 0
      },
      grid: {
        top: '15%',
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      dataZoom: [
        {
          type: 'inside',
          start: 0,
          end: 100
        },
        {
          type: 'slider',
          start: 0,
          end: 100
        }
      ],
      xAxis: {
        type: 'category',
        data: episodes,
        name: '回合數'
      },
      yAxis: [
        {
          type: 'value',
          name: '比率',
          position: 'left',
          axisLabel: {
            formatter: '{value}'
          }
        },
        {
          type: 'value',
          name: '金額',
          position: 'right',
          axisLabel: {
            formatter: value => value.toLocaleString('zh-TW')
          }
        }
      ],
      series: [...ratioSeries, ...amountSeries]
    };
  };

  return (
    <Card loading={loading}>
      <Space direction="vertical" style={{ width: '100%', marginBottom: '20px' }}>
        <Space>
          <Radio.Group value={viewMode} onChange={handleViewModeChange}>
            <Radio.Button value="chart">图表视图</Radio.Button>
            <Radio.Button value="table">表格视图</Radio.Button>
          </Radio.Group>
          <Radio.Group value={filterMode} onChange={handleFilterModeChange}>
            <Radio.Button value="all">全部</Radio.Button>
            {getUniqueTickers().map(ticker => (
              <Radio.Button key={ticker} value={ticker}>{ticker}</Radio.Button>
            ))}
          </Radio.Group>
        </Space>
      </Space>
      
      {viewMode === 'chart' ? (
        <ReactECharts
          option={getChartOption()}
          style={{ height: '600px' }}
          opts={{ renderer: 'svg' }}
        />
      ) : (
        <Table
          dataSource={getFilteredData()}
          columns={[
            { 
              title: '股票', 
              dataIndex: 'ticker', 
              key: 'ticker',
              width: 80,
              fixed: 'left'
            },
            { 
              title: '回合', 
              dataIndex: ['metrics', 'episode'], 
              key: 'episode',
              width: 60,
              sorter: (a, b) => a.metrics.episode - b.metrics.episode
            },
            { 
              title: '勝率', 
              dataIndex: ['metrics', 'win_rate'], 
              key: 'win_rate',
              width: 80,
              render: (value) => `${(value * 100).toFixed(2)}%`,
              sorter: (a, b) => a.metrics.win_rate - b.metrics.win_rate
            },
            { 
              title: '夏普比率', 
              dataIndex: ['metrics', 'sharpe_ratio'], 
              key: 'sharpe_ratio',
              width: 100,
              render: (value) => value.toFixed(4),
              sorter: (a, b) => a.metrics.sharpe_ratio - b.metrics.sharpe_ratio
            },
            { 
              title: '索提諾比率', 
              dataIndex: ['metrics', 'sortino_ratio'], 
              key: 'sortino_ratio',
              width: 100,
              render: (value) => value.toFixed(4),
              sorter: (a, b) => a.metrics.sortino_ratio - b.metrics.sortino_ratio
            },
            { 
              title: '波動率', 
              dataIndex: ['metrics', 'volatility'], 
              key: 'volatility',
              width: 100,
              render: (value) => `${value.toFixed(2)}%`,
              sorter: (a, b) => a.metrics.volatility - b.metrics.volatility
            },
            { 
              title: '最大回撤', 
              dataIndex: ['metrics', 'max_drawdown'], 
              key: 'max_drawdown',
              width: 100,
              render: (value) => `${(value * 100).toFixed(2)}%`,
              sorter: (a, b) => a.metrics.max_drawdown - b.metrics.max_drawdown
            },
            { 
              title: '95% VaR', 
              dataIndex: ['metrics', 'var_95'], 
              key: 'var_95',
              width: 100,
              render: (value) => `${(value * 100).toFixed(2)}%`,
              sorter: (a, b) => a.metrics.var_95 - b.metrics.var_95
            },
            { 
              title: '95% CVaR', 
              dataIndex: ['metrics', 'cvar_95'], 
              key: 'cvar_95',
              width: 100,
              render: (value) => `${(value * 100).toFixed(2)}%`,
              sorter: (a, b) => a.metrics.cvar_95 - b.metrics.cvar_95
            },
            { 
              title: '總獎勵', 
              dataIndex: ['metrics', 'total_reward'], 
              key: 'total_reward',
              width: 100,
              render: (value) => value.toLocaleString('zh-TW', { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
              sorter: (a, b) => a.metrics.total_reward - b.metrics.total_reward
            },
            { 
              title: '交易次數', 
              dataIndex: ['metrics', 'total_trades'], 
              key: 'total_trades',
              width: 100,
              sorter: (a, b) => a.metrics.total_trades - b.metrics.total_trades
            },
            { 
              title: '累計損益', 
              dataIndex: ['metrics', 'ttl_pl'], 
              key: 'ttl_pl',
              width: 100,
              render: (value) => value.toLocaleString('zh-TW', { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
              sorter: (a, b) => a.metrics.ttl_pl - b.metrics.ttl_pl
            },
            { 
              title: '已實現損益', 
              dataIndex: ['metrics', 'total_pl_realized'], 
              key: 'total_pl_realized',
              width: 100,
              render: (value) => value.toLocaleString('zh-TW', { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
              sorter: (a, b) => a.metrics.total_pl_realized - b.metrics.total_pl_realized
            },
            { 
              title: '持倉價值', 
              dataIndex: ['metrics', 'qoh_value'], 
              key: 'qoh_value',
              width: 100,
              render: (value) => value.toLocaleString('zh-TW', { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
              sorter: (a, b) => a.metrics.qoh_value - b.metrics.qoh_value
            },
            { 
              title: '現金餘額', 
              dataIndex: ['metrics', 'cash_balance'], 
              key: 'cash_balance',
              width: 100,
              render: (value) => value.toLocaleString('zh-TW', { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
              sorter: (a, b) => a.metrics.cash_balance - b.metrics.cash_balance
            },
            { 
              title: '資產總額', 
              dataIndex: ['metrics', 'assets_amt'], 
              key: 'assets_amt',
              width: 100,
              render: (value) => value.toLocaleString('zh-TW', { minimumFractionDigits: 2, maximumFractionDigits: 2 }),
              sorter: (a, b) => a.metrics.assets_amt - b.metrics.assets_amt
            },
            { 
              title: '回合時間', 
              dataIndex: ['metrics', 'episode_time'], 
              key: 'episode_time',
              width: 100,
              render: (value) => `${value.toFixed(2)}秒`,
              sorter: (a, b) => a.metrics.episode_time - b.metrics.episode_time
            },
            { 
              title: '創建時間', 
              dataIndex: 'created_at', 
              key: 'created_at',
              width: 160,
              render: (date) => {
                if (!date) return '-';
                const d = new Date(date);
                return d.toISOString().split('T')[0];
              },
              sorter: (a, b) => new Date(a.created_at) - new Date(b.created_at)
            }
          ]}
          scroll={{ x: 2000 }}
          size="small"
        />
      )}
    </Card>
  );
});

RLModelEvalueTab.propTypes = {
  taskId: PropTypes.string.isRequired
};

export default RLModelEvalueTab;
