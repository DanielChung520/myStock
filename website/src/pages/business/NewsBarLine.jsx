import React, { useState, useEffect, useRef } from 'react';
import { useTheme } from '@mui/joy/styles';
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

const NewsBarLine = ({ 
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

  // 定義顏色
  const chartColors = {
    bar: theme.vars.palette.warning[500],
    positiveLine: theme.vars.palette.success[500],
    negativeLine: theme.vars.palette.danger[500]
  };

  useEffect(() => {
    if (data && data.length > 0) {
      const processedData = data.map((item) => ({
        ...item,
        month: item.period.split('-')[1],  // 只顯示月份
        '新聞數量': item.newsCnt,
        '正面評價': item.positive,
        '負面評價': item.negative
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
              top: 40,
              right: 30,
              bottom: 5,
              left: 30
            }}
          >
            <CartesianGrid 
              strokeDasharray="3 3" 
              stroke={theme.vars.palette.divider}
            />
            <XAxis 
              dataKey="month"
              tick={{ 
                fill: theme.vars.palette.text.primary,
                fontSize: 12 
              }}
              axisLine={{ stroke: theme.vars.palette.divider }}
            />
            <YAxis 
              yAxisId="left"
              orientation="left"
              domain={[0, 1000]}
              tick={{ 
                fill: theme.vars.palette.text.primary,
                fontSize: 12 
              }}
              label={{ 
                value: '新聞數量', 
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
              domain={[0, 100]}
              tick={{ 
                fill: theme.vars.palette.text.primary,
                fontSize: 12 
              }}
              label={{ 
                value: '評價百分比', 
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
              verticalAlign="top"
              height={36}
              wrapperStyle={{ 
                paddingTop: '10px',
                paddingBottom: '10px',
              }}
              formatter={(value) => (
                <span style={{ color: theme.vars.palette.text.primary }}>{value}</span>
              )}
            />
            <Bar
              yAxisId="left"
              dataKey="新聞數量"
              fill={chartColors.bar}
              barSize={30}
              radius={[4, 4, 0, 0]}
            />
            <Line
              yAxisId="right"
              dataKey="正面評價"
              stroke={chartColors.positiveLine}
              strokeWidth={2}
              dot={{ fill: chartColors.positiveLine }}
            />
            <Line
              yAxisId="right"
              dataKey="負面評價"
              stroke={chartColors.negativeLine}
              strokeWidth={2}
              dot={{ fill: chartColors.negativeLine }}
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
          {label} 月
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
              {entry.name === '新聞數量' ? 
                entry.value : 
                `${entry.value}%`}
            </span>
          </div>
        ))}
      </div>
    );
  }
  return null;
};

export default NewsBarLine; 