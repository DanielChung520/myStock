import React, { useState, useEffect, useRef } from 'react';
import { useTheme } from '@mui/joy/styles';
import dayjs from 'dayjs';
import isoWeek from 'dayjs/plugin/isoWeek';
import weekOfYear from 'dayjs/plugin/weekOfYear';
import {
  ComposedChart,
  Bar,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';

dayjs.extend(isoWeek);
dayjs.extend(weekOfYear);

/**
 * 组合图表组件
 * @param {string} dataScope - 统计范围: 'all' | 'site' | 'equip' | 'type'
 * @param {string} timeRange - 时间周期: 'year' | 'quarter' | 'month' | 'day'
 * @param {string|number} width - 图表宽度
 * @param {string|number} height - 图表高度
 */
const BarLine = ({ 
  dataScope = 'all',
  timeRange = 'year',
  width = '100%',
  height = '100%',
  data = []
}) => {
  const theme = useTheme();
  const containerRef = useRef(null);
  const [chartData, setChartData] = useState([]);
  const [loading, setLoading] = useState(true);

  // 定義深色模式的顏色
  const chartColors = {
    bar: theme.vars.palette.primary[500],
    line: theme.vars.palette.success[500]
  };

  useEffect(() => {
    if (data && data.length > 0) {
      // 确保数据中的数值都是有效的数字
      const processedData = data.map((item, index) => ({
        ...item,
        month: item.month || `月份${index + 1}`,
        '月度銷售額': Number(item.sales) || 0,
        '年度累計': Number(item.cumulative) || 0,
        // 添加唯一的 key
        key: `data-${index}`
      }));
      setChartData(processedData);
      setLoading(false);
    }
  }, [data]);

  return (
    <div 
      ref={containerRef} 
      style={{ 
        width: width,
        height: height,
        padding: '20px',
        position: 'relative'
      }}
    >
      {loading ? (
        <div style={{
          position: 'absolute',
          top: '50%',
          left: '50%',
          transform: 'translate(-50%, -50%)',
          color: theme.vars.palette.text.secondary
        }}>
          數據加載中...
        </div>
      ) : (
        <ResponsiveContainer>
          <ComposedChart
            data={chartData}
            margin={{
              top: 20,
              right: 20,
              bottom: 20,
              left: 20
            }}
          >
            <CartesianGrid 
              strokeDasharray="3 3" 
              stroke={theme.vars.palette.divider}
            />
            <XAxis 
              dataKey="month"
              scale="point"
              padding={{ left: 15, right: 15 }}
              tick={{ 
                fill: theme.vars.palette.text.primary,
                fontSize: 12 
              }}
              axisLine={{ stroke: theme.vars.palette.divider }}
            />
            <YAxis 
              yAxisId="left"
              orientation="left"
              tick={{ 
                fill: theme.vars.palette.text.primary,
                fontSize: 12 
              }}
              label={{ 
                value: '月度銷售額 (萬)', 
                angle: -90, 
                position: 'insideLeft',
                style: { 
                  fill: theme.vars.palette.text.primary,
                  fontSize: 12 
                }
              }}
              axisLine={{ stroke: theme.vars.palette.divider }}
            />
            <YAxis
              yAxisId="right"
              orientation="right"
              tick={{ 
                fill: theme.vars.palette.text.primary,
                fontSize: 12 
              }}
              label={{ 
                value: '年度累計 (萬)', 
                angle: 90, 
                position: 'insideRight',
                style: { 
                  fill: theme.vars.palette.text.primary,
                  fontSize: 12 
                }
              }}
              axisLine={{ stroke: theme.vars.palette.divider }}
            />
            <Tooltip content={<CustomTooltip />} />
            <Legend 
              wrapperStyle={{ paddingTop: '20px' }}
              formatter={(value) => (
                <span style={{ color: theme.vars.palette.text.primary }}>{value}</span>
              )}
            />
            <Bar
              yAxisId="left"
              dataKey="月度銷售額"
              name="月度銷售額"
              fill={chartColors.bar}
              barSize={20}
              radius={[4, 4, 0, 0]}
            />
            <Line
              yAxisId="right"
              dataKey="年度累計"
              name="年度累計"
              stroke={chartColors.line}
              strokeWidth={2}
              dot={{ fill: chartColors.line }}
            />
          </ComposedChart>
        </ResponsiveContainer>
      )}
    </div>
  );
};

// 自定義提示框
const CustomTooltip = ({ active, payload, label }) => {
  const theme = useTheme();
  
  if (active && payload && payload.length) {
    return (
      <div style={{
        backgroundColor: theme.vars.palette.background.surface,
        padding: '12px',
        border: `1px solid ${theme.vars.palette.divider}`,
        borderRadius: '8px',
        boxShadow: theme.shadow.sm
      }}>
        <div style={{ 
          marginBottom: '8px',
          fontWeight: 'bold',
          color: theme.vars.palette.text.primary 
        }}>
          {label}
        </div>
        {payload.map((entry, index) => (
          <div 
            key={index} 
            style={{ 
              color: entry.color,
              display: 'flex',
              justifyContent: 'space-between',
              padding: '4px 0'
            }}
          >
            <span>{entry.name}:</span>
            <span style={{ marginLeft: '16px' }}>
              {entry.value.toLocaleString()} 萬
            </span>
          </div>
        ))}
      </div>
    );
  }
  return null;
};

export default BarLine;
