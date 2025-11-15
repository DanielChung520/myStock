import React, { useEffect, useRef, useState } from 'react';
import { 
  Box, 
  Select, 
  Option, 
  Typography,
  Button,
  Modal,
  ModalDialog,
  ModalClose,
  Sheet,
  Stack,
  Checkbox,
  Input
} from '@mui/joy';
import * as echarts from 'echarts';

const defaultPriceMAs = [
  { period: 8, color: '#FF9800', show: false, showSymbol: false, symbol: 'circle', lineWidth: 0.5 },
  { period: 21, color: '#2196F3', show: false, showSymbol: false, symbol: 'circle', lineWidth: 0.5 },
  { period: 55, color: '#4CAF50', show: false, showSymbol: false, symbol: 'circle', lineWidth: 0.5 },
  { period: 89, color: '#9C27B0', show: false, showSymbol: false, symbol: 'circle', lineWidth: 0.5 },
  { period: 120, color: '#F44336', show: false, showSymbol: false, symbol: 'circle', lineWidth: 0.5 }
];

const defaultVolumeMAs = [
  { period: 5, color: '#FF9800', show: false, showSymbol: false, symbol: 'circle', lineWidth: 0.5 },
  { period: 13, color: '#2196F3', show: false, showSymbol: false, symbol: 'circle', lineWidth: 0.5 },
  { period: 34, color: '#4CAF50', show: false, showSymbol: false, symbol: 'circle', lineWidth: 0.5 }
];

const symbolOptions = [
  { value: 'circle', label: '圓形' },
  { value: 'rect', label: '方形' },
  { value: 'triangle', label: '三角形' },
  { value: 'diamond', label: '菱形' },
  { value: 'pin', label: '針形' },
  { value: 'arrow', label: '箭頭' }
];

const KChart = ({ data, symbol, frequency, visibleBars = 60, onFrequencyChange }) => {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);
  const resizeObserver = useRef(null);
  const [showModal, setShowModal] = useState(false);
  const [priceMAs, setPriceMAs] = useState(() => {
    const saved = localStorage.getItem('priceMAs');
    return saved ? JSON.parse(saved) : defaultPriceMAs;
  });
  const [volumeMAs, setVolumeMAs] = useState(() => {
    const saved = localStorage.getItem('volumeMAs');
    return saved ? JSON.parse(saved) : defaultVolumeMAs;
  });

  const frequencyOptions = [
    { value: 'second', label: '秒' },
    { value: 'minute', label: '分' },
    { value: '5minute', label: '5分' },
    { value: '15minute', label: '15分' },
    { value: '30minute', label: '30分' },
    { value: 'hour', label: '時' },
    { value: 'daily', label: '日' },
    { value: 'weekly', label: '周' },
    { value: 'monthly', label: '月' }
  ];

  // 保存均線設置到 LocalStorage
  const saveMASettings = () => {
    localStorage.setItem('priceMAs', JSON.stringify(priceMAs));
    localStorage.setItem('volumeMAs', JSON.stringify(volumeMAs));
  };

  const handlePriceMASettingsChange = (index, field, value) => {
    const newSettings = [...priceMAs];
    newSettings[index] = { ...newSettings[index], [field]: value };
    setPriceMAs(newSettings);
    localStorage.setItem('priceMAs', JSON.stringify(newSettings));
  };

  const handleVolumeMASettingsChange = (index, field, value) => {
    const newSettings = [...volumeMAs];
    newSettings[index] = { ...newSettings[index], [field]: value };
    setVolumeMAs(newSettings);
    localStorage.setItem('volumeMAs', JSON.stringify(newSettings));
  };

  const handleResetMA = () => {
    setPriceMAs(defaultPriceMAs);
    setVolumeMAs(defaultVolumeMAs);
    localStorage.setItem('priceMAs', JSON.stringify(defaultPriceMAs));
    localStorage.setItem('volumeMAs', JSON.stringify(defaultVolumeMAs));
  };

  const processChartData = (data) => {
    const dates = [...data].reverse().map(item => item.date);
    const values = [...data].reverse().map(item => [
      item.open,
      item.close,
      item.low,
      item.high
    ]);
    const volumes = [...data].reverse().map(item => item.volume);
    return { dates, values, volumes };
  };

  const calculateMA = (data, period, isVolume = false) => {
    const result = [];
    for (let i = 0; i < data.length; i++) {
      if (i < period - 1) {
        result.push(null);
        continue;
      }
      let sum = 0;
      for (let j = 0; j < period; j++) {
        sum += isVolume ? data[i - j] : data[i - j][1];  // 根據類型使用不同的數據
      }
      result.push(parseFloat((sum / period).toFixed(2)));
    }
    return result;
  };

  const handleApplySettings = () => {
    if (!chartInstance.current || !data) return;
    
    const { values, volumes } = processChartData(data);
    const option = chartInstance.current.getOption();
    
    // 移除現有的均線系列
    option.series = option.series.filter(series => 
      series.type === 'candlestick' || series.type === 'bar'
    );
    
    // 添加價格均線
    priceMAs.forEach(ma => {
      if (ma.show) {
        const maData = calculateMA(values, ma.period);
        option.series.push({
          name: `MA${ma.period}`,
          type: 'line',
          data: maData,
          smooth: true,
          showSymbol: ma.showSymbol,
          symbol: ma.symbol,
          symbolSize: 3,
          lineStyle: {
            width: ma.lineWidth,
            color: ma.color
          },
          itemStyle: {
            color: ma.color,
            borderWidth: 0
          }
        });
      }
    });

    // 添加成交量均線
    volumeMAs.forEach(ma => {
      if (ma.show) {
        const maData = calculateMA(volumes, ma.period, true);
        option.series.push({
          name: `VOL MA${ma.period}`,
          type: 'line',
          xAxisIndex: 1,
          yAxisIndex: 1,
          data: maData,
          smooth: true,
          showSymbol: ma.showSymbol,
          symbol: ma.symbol,
          symbolSize: 3,
          lineStyle: {
            width: ma.lineWidth,
            color: ma.color
          },
          itemStyle: {
            color: ma.color,
            borderWidth: 0
          }
        });
      }
    });
    
    chartInstance.current.setOption(option);
    saveMASettings();  // 保存設置
    setShowModal(false);
  };

  useEffect(() => {
    if (!chartRef.current || !data || data.length === 0) return;

    if (!chartInstance.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    if (!resizeObserver.current) {
      resizeObserver.current = new ResizeObserver(() => {
        if (chartInstance.current) {
          chartInstance.current.resize();
        }
      });
      resizeObserver.current.observe(chartRef.current);
    }

    const { dates, values, volumes } = processChartData(data);

    const totalBars = data.length;
    const startValue = Math.max(0, totalBars - visibleBars);
    const endValue = totalBars - 1;

    const option = {
      backgroundColor: 'transparent',
      animation: true,
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross',
          animation: false,
          label: {
            backgroundColor: '#505765'
          }
        },
        backgroundColor: 'rgba(255, 255, 255, 0.9)',
        borderWidth: 1,
        borderColor: '#ccc',
        padding: 10,
        textStyle: {
          color: '#000'
        },
        position: function (pos, params, el, elRect, size) {
          const obj = { top: 10 };
          obj[['left', 'right'][+(pos[0] < size.viewSize[0] / 2)]] = 30;
          return obj;
        },
        formatter: function (params) {
          if (!params || !params[0]) return '';
          
          const date = params[0].axisValue;
          let res = `<div style="font-weight: bold; margin-bottom: 3px;">${date}</div>`;
          
          // K線數據
          const kData = params[0].data;
          if (kData) {
            res += `開盤：${kData[0]}<br/>`;
            res += `收盤：${kData[1]}<br/>`;
            res += `最低：${kData[2]}<br/>`;
            res += `最高：${kData[3]}<br/>`;
          }
          
          // 成交量
          const volume = params[1]?.data?.value || 0;
          res += `成交量：${volume}<br/>`;
          
          // MA 數據
          params.slice(2).forEach(param => {
            if (param.seriesName && param.value !== undefined) {
              res += `${param.seriesName}：${param.value}<br/>`;
            }
          });
          
          return res;
        }
      },
      axisPointer: {
        link: { xAxisIndex: 'all' },
        label: {
          backgroundColor: '#505765'
        }
      },
      toolbox: {
        show: true,
        feature: {
          dataZoom: {
            yAxisIndex: 'none',
            title: {
              zoom: '區域縮放',
              back: '還原'
            }
          },

          saveAsImage: {
            show: true,
            title: '保存為圖片'
          },
          myFullScreen: {
            show: true,
            title: '全螢幕',
            icon: 'path://M432.45,595.444c0,2.177-4.661,6.82-11.305,6.82c-6.475,0-11.306-4.567-11.306-6.82s4.852-6.812,11.306-6.812C427.841,588.632,432.452,593.191,432.45,595.444L432.45,595.444z M421.155,589.876c-3.009,0-5.448,2.495-5.448,5.572s2.439,5.572,5.448,5.572c3.01,0,5.449-2.495,5.449-5.572C426.604,592.371,424.165,589.876,421.155,589.876L421.155,589.876z M421.146,591.891c-1.916,0-3.47,1.589-3.47,3.549c0,1.959,1.554,3.548,3.47,3.548s3.469-1.589,3.469-3.548C424.614,593.479,423.062,591.891,421.146,591.891L421.146,591.891zM421.146,591.891',
            onclick: function() {
              const chartDom = document.querySelector('#k-chart');
              if (chartDom) {
                if (document.fullscreenElement) {
                  document.exitFullscreen();
                } else {
                  chartDom.requestFullscreen();
                }
              }
            }
          }
        },
        top: 0,
        right: 10
      },
      legend: {
        data: ['K線', '成交量', ...priceMAs.filter(ma => ma.show).map(ma => `MA${ma.period}`), ...volumeMAs.filter(ma => ma.show).map(ma => `VOL MA${ma.period}`)],
        top: 0,
        right: 120,
        textStyle: {
          fontSize: 12
        }
      },
      grid: [
        {
          left: '1%',
          right: '2%',
          top: '3%',
          height: '65%',
          containLabel: true,
          z: 4
        },
        {
          left: '0.5%',
          right: '2%',
          top: '70%',
          height: '26%',
          containLabel: true,
          z: 3
        }
      ],
      xAxis: [
        {
          type: 'category',
          data: dates,
          gridIndex: 0,
          axisLine: { lineStyle: { color: '#8392A5' } },
          scale: true,
          boundaryGap: false,
          axisLabel: {
            show: true,
            color: '#8392A5'
          },
          splitLine: { show: false },
          splitNumber: 20,
          min: 'dataMin',
          max: 'dataMax',
          axisPointer: {
            z: 100
          }
        },
        {
          type: 'category',
          gridIndex: 1,
          data: dates,
          boundaryGap: false,
          axisLabel: { show: false },
          axisLine: { lineStyle: { color: '#8392A5' } },
          axisTick: { show: false },
          splitLine: { show: false },
          min: 'dataMin',
          max: 'dataMax',
          axisPointer: {
            z: 100
          }
        }
      ],
      yAxis: [
        {
          scale: true,
          gridIndex: 0,
          splitNumber: 2,
          position: 'left',
          axisLabel: { 
            show: true, 
            color: '#8392A5',
            formatter: function(value) {
              // 统一格式化为固定宽度的字符串
              let formattedValue;
              if (value >= 1000) {
                formattedValue = (value/1000).toFixed(2) + 'K';
              } else {
                formattedValue = value.toFixed(2);
              }
              // 确保宽度一致，使用空格补齐到6个字符
              return formattedValue.padStart(6, ' ');
            },
            margin: 2,
            align: 'left'
          },
          axisLine: { show: false },
          axisTick: { show: false },
          splitLine: { show: true, lineStyle: { color: '#eee' } }
        },
        {
          scale: true,
          gridIndex: 1,
          splitNumber: 2,
          position: 'left',
          axisLabel: { 
            show: true, 
            color: '#8392A5',
            formatter: function(value) {
              // 统一格式化为固定宽度的字符串
              let formattedValue;
              if (value >= 1000000) {
                formattedValue = (value/1000000).toFixed(2) + 'M';
              } else if (value >= 1000) {
                formattedValue = (value/1000).toFixed(0) + 'K';
              } else {
                formattedValue = value.toString();
              }
              // 确保宽度一致，使用空格补齐到6个字符
              return formattedValue.padStart(6, ' ');
            },
            margin: 1,
            align: 'left'
          },
          axisLine: { show: false },
          axisTick: { show: false },
          splitLine: { show: false }
        }
      ],
      dataZoom: [
        {
          type: 'inside',
          xAxisIndex: [0, 1],
          start: (startValue / totalBars) * 100,
          end: (endValue / totalBars) * 100,
          minValueSpan: 10,
          zoomLock: false
        },
        {
          show: true,
          xAxisIndex: [0, 1],
          type: 'slider',
          bottom: 0,
          start: (startValue / totalBars) * 100,
          end: (endValue / totalBars) * 100,
          minValueSpan: 10
        }
      ],
      series: [
        {
          name: 'K线',
          type: 'candlestick',
          data: values,
          itemStyle: {
            color: '#f56c6c',
            color0: '#67c23a',
            borderColor: '#f56c6c',
            borderColor0: '#67c23a'
          }
        },
        {
          name: '成交量',
          type: 'bar',
          xAxisIndex: 1,
          yAxisIndex: 1,
          data: volumes.map((volume, index) => ({
            value: volume,
            itemStyle: {
              color: values[index][1] >= values[index][0] 
                ? '#f56c6c' 
                : '#67c23a'
            }
          }))
        },
        ...priceMAs.filter(ma => ma.show).map(ma => ({
          name: `MA${ma.period}`,
          type: 'line',
          data: calculateMA(values, ma.period),
          smooth: true,
          showSymbol: ma.showSymbol,
          symbol: ma.symbol,
          symbolSize: 3,
          lineStyle: {
            width: ma.lineWidth,
            color: ma.color
          },
          itemStyle: {
            color: ma.color,
            borderWidth: 0
          }
        })),
        ...volumeMAs.filter(ma => ma.show).map(ma => ({
          name: `VOL MA${ma.period}`,
          type: 'line',
          xAxisIndex: 1,
          yAxisIndex: 1,
          data: calculateMA(volumes, ma.period, true),
          smooth: true,
          showSymbol: ma.showSymbol,
          symbol: ma.symbol,
          symbolSize: 3,
          lineStyle: {
            width: ma.lineWidth,
            color: ma.color
          },
          itemStyle: {
            color: ma.color,
            borderWidth: 0
          }
        }))
      ]
    };

    chartInstance.current.setOption(option);

    return () => {
      if (resizeObserver.current) {
        resizeObserver.current.disconnect();
        resizeObserver.current = null;
      }
      if (chartInstance.current) {
        chartInstance.current.dispose();
        chartInstance.current = null;
      }
    };
  }, [data, frequency, visibleBars, priceMAs, volumeMAs]);

  if (!data || data.length === 0) {
    return (
      <Box sx={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <p>請先選擇股票代號</p>
      </Box>
    );
  }

  return (
    <Box sx={{ width: '100%', height: '100%', display: 'flex', flexDirection: 'column' }}>
      <Box sx={{ 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'space-between',
        gap: 1, 
        p: 1,
        borderBottom: '1px solid',
        borderColor: 'divider'
      }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <Typography level="body-sm">頻率：</Typography>
          <Select
            value={frequency}
            onChange={(event, newValue) => onFrequencyChange(newValue)}
            size="sm"
            sx={{ minWidth: 100 }}
          >
            {frequencyOptions.map(option => (
              <Option key={option.value} value={option.value}>
                {option.label}
              </Option>
            ))}
          </Select>
          <Button
            size="sm"
            variant="outlined"
            onClick={() => setShowModal(true)}
          >
            均線設置
          </Button>
        </Box>
        <Box sx={{ flex: 1 }} />
        <Box id="echarts-legend-container" sx={{ display: 'flex', alignItems: 'center', mr: 2 }} />
      </Box>
      <Box id="k-chart" sx={{ flex: 1 }} ref={chartRef} />

      <Modal open={showModal} onClose={() => setShowModal(false)}>
        <ModalDialog>
          <ModalClose />
          <Typography level="h4">均線設置</Typography>
          <Sheet sx={{ mt: 2, maxHeight: '60vh', overflow: 'auto' }}>
            <Typography level="h5" sx={{ mb: 2 }}>價格均線</Typography>
            {priceMAs.map((ma, index) => (
              <Stack 
                key={index} 
                direction="row" 
                spacing={1} 
                sx={{ 
                  mb: 1,
                  p: 1,
                  alignItems: 'center',
                  backgroundColor: 'background.level1',
                  borderRadius: 'sm'
                }}
              >
                <Checkbox
                  checked={ma.show}
                  onChange={(event) => handlePriceMASettingsChange(index, 'show', event.target.checked)}
                />
                <Typography level="body-sm">MA</Typography>
                <Input
                  size="sm"
                  value={ma.period}
                  onChange={(event) => handlePriceMASettingsChange(index, 'period', parseInt(event.target.value) || 0)}
                  sx={{ width: 60 }}
                />
                <Input
                  size="sm"
                  type="color"
                  value={ma.color}
                  onChange={(event) => handlePriceMASettingsChange(index, 'color', event.target.value)}
                  sx={{ width: 45, p: 0.5 }}
                />
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Checkbox
                    size="sm"
                    checked={ma.showSymbol}
                    onChange={(event) => handlePriceMASettingsChange(index, 'showSymbol', event.target.checked)}
                  />
                  <Typography level="body-sm">節點</Typography>
                  <Select
                    size="sm"
                    value={ma.symbol}
                    onChange={(event, newValue) => handlePriceMASettingsChange(index, 'symbol', newValue)}
                    sx={{ width: 80 }}
                    disabled={!ma.showSymbol}
                  >
                    {symbolOptions.map(option => (
                      <Option key={option.value} value={option.value}>
                        {option.label}
                      </Option>
                    ))}
                  </Select>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Typography level="body-sm">線寬</Typography>
                  <Input
                    size="sm"
                    type="number"
                    value={ma.lineWidth}
                    onChange={(event) => handlePriceMASettingsChange(index, 'lineWidth', parseFloat(event.target.value) || 0.5)}
                    sx={{ width: 60 }}
                    slotProps={{
                      input: {
                        min: 0.5,
                        max: 5,
                        step: 0.5
                      }
                    }}
                  />
                </Box>
              </Stack>
            ))}

            <Typography level="h5" sx={{ mb: 1, mt: 3 }}>成交量均線</Typography>
            {volumeMAs.map((ma, index) => (
              <Stack 
                key={index} 
                direction="row" 
                spacing={1} 
                sx={{ 
                  mb: 1,
                  p: 1,
                  alignItems: 'center',
                  backgroundColor: 'background.level1',
                  borderRadius: 'sm'
                }}
              >
                <Checkbox
                  checked={ma.show}
                  onChange={(event) => handleVolumeMASettingsChange(index, 'show', event.target.checked)}
                />
                <Typography level="body-sm">VOL MA</Typography>
                <Input
                  size="sm"
                  value={ma.period}
                  onChange={(event) => handleVolumeMASettingsChange(index, 'period', parseInt(event.target.value) || 0)}
                  sx={{ width: 60 }}
                />
                <Input
                  size="sm"
                  type="color"
                  value={ma.color}
                  onChange={(event) => handleVolumeMASettingsChange(index, 'color', event.target.value)}
                  sx={{ width: 45, p: 0.5 }}
                />
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Checkbox
                    size="sm"
                    checked={ma.showSymbol}
                    onChange={(event) => handleVolumeMASettingsChange(index, 'showSymbol', event.target.checked)}
                  />
                  <Typography level="body-sm">節點</Typography>
                  <Select
                    size="sm"
                    value={ma.symbol}
                    onChange={(event, newValue) => handleVolumeMASettingsChange(index, 'symbol', newValue)}
                    sx={{ width: 80 }}
                    disabled={!ma.showSymbol}
                  >
                    {symbolOptions.map(option => (
                      <Option key={option.value} value={option.value}>
                        {option.label}
                      </Option>
                    ))}
                  </Select>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Typography level="body-sm">線寬</Typography>
                  <Input
                    size="sm"
                    type="number"
                    value={ma.lineWidth}
                    onChange={(event) => handleVolumeMASettingsChange(index, 'lineWidth', parseFloat(event.target.value) || 0.5)}
                    sx={{ width: 60 }}
                    slotProps={{
                      input: {
                        min: 0.5,
                        max: 5,
                        step: 0.5
                      }
                    }}
                  />
                </Box>
              </Stack>
            ))}
          </Sheet>
          <Box sx={{ mt: 2, display: 'flex', justifyContent: 'flex-end', gap: 1 }}>
            <Button 
              variant="outlined" 
              color="neutral" 
              onClick={handleResetMA}
            >
              重置
            </Button>
            <Button variant="outlined" onClick={() => setShowModal(false)}>
              取消
            </Button>
            <Button onClick={handleApplySettings}>
              確定
            </Button>
          </Box>
        </ModalDialog>
      </Modal>
    </Box>
  );
};

export default KChart; 