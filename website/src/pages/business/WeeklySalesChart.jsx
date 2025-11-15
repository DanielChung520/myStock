import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { useTheme } from '@mui/joy/styles';

const WeeklySalesChart = ({ data = [], colors }) => {
  const theme = useTheme();
  const regions = ['台灣', '上海', '深圳', '紐約', '洛杉磯'];

  // 添加数据处理
  const processedData = React.useMemo(() => {
    return data.map((item, index) => ({
      ...item,
      id: `week-${index}`,
      // 确保所有数值都是数字类型
      '台灣': Number(item['台灣']),
      '上海': Number(item['上海']),
      '深圳': Number(item['深圳']),
      '紐約': Number(item['紐約']),
      '洛杉磯': Number(item['洛杉磯'])
    }));
  }, [data]);

  const CustomTooltip = ({ active, payload, label }) => {
    const theme = useTheme();
    
    if (active && payload && payload.length) {
      const total = payload.reduce((sum, entry) => sum + entry.value, 0);
      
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
          <div style={{
            borderTop: `1px solid ${theme.vars.palette.divider}`,
            marginTop: '8px',
            paddingTop: '8px',
            color: theme.vars.palette.text.secondary
          }}>
            總計: {total.toLocaleString()} 萬
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart
        data={processedData}
        margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
      >
        <CartesianGrid 
          strokeDasharray="3 3" 
          stroke={theme.vars.palette.divider}
        />
        <XAxis 
          dataKey="week"
          tick={{ 
            fill: theme.vars.palette.text.primary,
            fontSize: 12 
          }}
          axisLine={{ stroke: theme.vars.palette.divider }}
        />
        <YAxis 
          tick={{ 
            fill: theme.vars.palette.text.primary,
            fontSize: 12 
          }}
          label={{ 
            value: '銷售額 (萬)', 
            angle: -90, 
            position: 'insideLeft',
            style: { 
              fill: theme.vars.palette.text.primary,
              fontSize: 12 
            }
          }}
          axisLine={{ stroke: theme.vars.palette.divider }}
        />
        <Tooltip 
          content={<CustomTooltip />}
          contentStyle={{
            backgroundColor: theme.vars.palette.background.surface,
            border: `1px solid ${theme.vars.palette.divider}`
          }}
        />
        <Legend 
          wrapperStyle={{
            paddingTop: '20px'
          }}
          formatter={(value) => (
            <span style={{ color: theme.vars.palette.text.primary }}>{value}</span>
          )}
        />
        {regions.map(region => (
          <Bar 
            key={region}
            dataKey={region}
            name={region}
            fill={colors[region]}
            stackId="a"
            radius={[4, 4, 0, 0]}
          />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
};

export default WeeklySalesChart; 