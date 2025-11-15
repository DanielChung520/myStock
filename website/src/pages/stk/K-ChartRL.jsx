import React, { useEffect, useRef, useMemo, useCallback } from 'react';
import { Box } from '@mui/joy';
import * as echarts from 'echarts';
import PropTypes from 'prop-types';
import debounce from 'lodash/debounce';

const KChartRL = ({ data, trades = [] }) => {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);

  // 記憶化數據處理函數
  const processChartData = useCallback((data) => {
    if (!data || !Array.isArray(data)) {
      console.error('Invalid data format:', data);
      return { dates: [], values: [], volumes: [] };
    }

    try {
      const dates = data.map(item => item.date);
      const values = data.map(item => [
        parseFloat(item.open),
        parseFloat(item.close),
        parseFloat(item.low),
        parseFloat(item.high),
        parseFloat(item.volume) || 0
      ]);
      
      console.log('Processed data:', { dates, values });
      return { dates, values };
    } catch (error) {
      console.error('Error processing data:', error);
      return { dates: [], values: [] };
    }
  }, []);

  // 記憶化均線計算函數
  const calculateMA = useCallback((data, period) => {
    const result = [];
    for (let i = 0; i < data.length; i++) {
      if (i < period - 1) {
        result.push(null);
        continue;
      }
      let sum = 0;
      for (let j = 0; j < period; j++) {
        sum += data[i - j][1]; // 使用收盤價計算均線
      }
      result.push(parseFloat((sum / period).toFixed(2)));
    }
    return result;
  }, []);

  // 記憶化日期格式化函數
  const pad = useCallback((n) => n.toString().padStart(2, '0'), []);
  const normalizeDate = useCallback((dateStr) => {
    if (!dateStr) return '';
    const d = new Date(dateStr);
    if (isNaN(d)) return dateStr.slice(0, 10).replace(/\//g, '-').trim();
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  }, [pad]);

  // 記憶化處理後的數據
  const processedData = useMemo(() => {
    if (!data || data.length === 0) return null;
    
    const sortedData = [...data].sort((a, b) => new Date(a.date) - new Date(b.date));
    const { dates, values } = processChartData(sortedData);
    const ma8Data = calculateMA(values, 8);

    // 優化交易點數據處理
    const tradeScatterData = useMemo(() => {
      if (!trades || trades.length === 0) return [];
      
      // 創建日期索引映射，提高查找效率
      const dateIndexMap = new Map(dates.map((date, index) => [normalizeDate(date), index]));
      
      return trades
        .map(trade => {
          const tradeDate = normalizeDate(trade.trade_date);
          const idx = dateIndexMap.get(tradeDate);
          if (idx === undefined) return null;

          return {
            value: [dates[idx], trade.price_per_share],
            symbol: trade.action === 'buy' ? 'triangle' : 'triangle',
            symbolRotate: trade.action === 'buy' ? 0 : 180,
            symbolSize: 14,
            itemStyle: {
              color: trade.action === 'buy' ? '#FF5722' : '#8e24aa',
              borderColor: '#fff',
              borderWidth: 2,
              opacity: 1,
              shadowBlur: 8,
              shadowColor: 'rgba(0,0,0,0.3)',
            },
            label: {
              show: true,
              position: trade.action === 'buy' ? 'top' : 'bottom',
              color: trade.action === 'buy' ? '#FF5722' : '#8e24aa',
              fontWeight: 'bold',
              fontSize: 12,
              formatter: trade.action === 'buy' ? '買' : '賣',
              backgroundColor: '#fff',
              borderRadius: 4,
              padding: [2, 4],
            },
            z: 100,
            price_per_share: trade.price_per_share,
            txn_pl: trade.txn_pl,
            action: trade.action,
          };
        })
        .filter(Boolean);
    }, [trades, dates, normalizeDate]);

    return { dates, values, ma8Data, tradeScatterData };
  }, [data, trades, processChartData, calculateMA, normalizeDate]);

  // 記憶化圖表配置
  const getChartOption = useCallback((dates, values, ma8Data, tradeScatterData) => ({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
      formatter: function (params) {
        let html = '';
        if (Array.isArray(params)) {
          // 只處理 K 線圖的數據
          const candlestickData = params.find(p => p.seriesType === 'candlestick');
          if (candlestickData) {
            const [index, open, close, low, high, volume] = candlestickData.data;
            if (!isNaN(open) && !isNaN(close) && !isNaN(low) && !isNaN(high)) {
              html = `
                <b>${candlestickData.axisValue}</b><br/>
                開盤價: ${open.toFixed(2)}<br/>
                收盤價: ${close.toFixed(2)}<br/>
                最高價: ${high.toFixed(2)}<br/>
                最低價: ${low.toFixed(2)}<br/>
                成交量: ${volume.toLocaleString()}<br/>
              `;
            }
          }
        }
        return html;
      },
    },
    grid: {
      left: '3%',
      right: '3%',
      top: '3%',
      bottom: '5%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates,
      boundaryGap: false,
      axisLabel: { 
        rotate: 45,
        margin: 8
      },
    },
    yAxis: { 
      scale: true,
      min: (value) => value.min - (value.max - value.min) * 0.1,
      axisLabel: {
        margin: 8
      }
    },
    dataZoom: [
      { 
        type: 'inside', 
        start: 80, 
        end: 100,
        zoomLock: false,
        throttle: 100,
        minSpan: 5,
        maxSpan: 100
      },
      { 
        show: true, 
        type: 'slider', 
        start: 80, 
        end: 100,
        height: 20,
        bottom: 0,
        borderColor: 'transparent',
        backgroundColor: '#f5f5f5',
        fillerColor: 'rgba(0,0,0,0.1)',
        handleStyle: {
          color: '#666',
          borderColor: '#666'
        },
        moveHandleSize: 7,
        selectedDataBackground: {
          lineStyle: {
            color: '#666'
          },
          areaStyle: {
            color: '#666'
          }
        }
      },
    ],
    series: [
      {
        type: 'candlestick',
        data: values,
        itemStyle: {
          color: '#ec0000',
          color0: '#00da3c',
          borderColor: '#8A0000',
          borderColor0: '#008F28'
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0,0,0,0.3)'
          }
        }
      },
      {
        name: 'MA8',
        type: 'line',
        data: ma8Data,
        smooth: true,
        lineStyle: { width: 1, color: '#FF9800' },
        emphasis: {
          lineStyle: {
            width: 2
          }
        }
      },
      {
        name: 'Trade',
        type: 'scatter',
        data: tradeScatterData,
        symbol: 'circle',
        z: 100,
        encode: { x: 0, y: 1 },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0,0,0,0.3)'
          }
        }
      },
    ],
  }), []);

  // 初始化圖表
  useEffect(() => {
    if (!chartRef.current || !processedData) return;

    if (!chartInstance.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    const { dates, values, ma8Data, tradeScatterData } = processedData;
    const option = getChartOption(dates, values, ma8Data, tradeScatterData);
    
    // 使用 requestAnimationFrame 優化渲染
    requestAnimationFrame(() => {
      chartInstance.current.setOption(option, {
        notMerge: true,
        lazyUpdate: true
      });
    });

    // 添加防抖的 resize 處理
    const handleResize = debounce(() => {
      if (chartInstance.current) {
        chartInstance.current.resize();
      }
    }, 100);

    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      if (chartInstance.current) {
        chartInstance.current.dispose();
        chartInstance.current = null;
      }
    };
  }, [processedData, getChartOption]);

  if (!data || data.length === 0) {
    return (
      <Box sx={{ height: '500px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <p>請先選擇股票代號</p>
      </Box>
    );
  }

  return (
    <Box sx={{ 
      width: '100%', 
      height: '100%',
    }}>
      <Box 
        ref={chartRef} 
        style={{ 
          width: '100%', 
          height: '100%',
          minHeight: '750px'
        }} 
      />
    </Box>
  );
};

KChartRL.propTypes = {
  data: PropTypes.array.isRequired,
  trades: PropTypes.array,
};

export default React.memo(KChartRL);