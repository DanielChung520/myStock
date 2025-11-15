import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import { useTheme } from '@mui/joy/styles';

const RegionRatioChart = ({ data = [] }) => {
  const theme = useTheme();

  // 添加数据处理
  const processedData = React.useMemo(() => {
    return data.map((item, index) => ({
      ...item,
      value: Number(item.value),
      id: `region-${index}` // 添加唯一id
    }));
  }, [data]);

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      // 计算总和
      const total = processedData.reduce((sum, item) => sum + item.value, 0);
      const percentage = ((data.value / total) * 100).toFixed(1);
      
      return (
        <div style={{
          backgroundColor: theme.palette.background.surface,
          padding: '12px',
          border: '1px solid',
          borderColor: theme.palette.divider,
          borderRadius: '8px',
          boxShadow: theme.shadow.sm
        }}>
          <div style={{ color: data.color, fontWeight: 'bold', marginBottom: '4px' }}>
            {data.name}
          </div>
          <div style={{ color: theme.palette.text.secondary }}>
            銷售額：{data.value.toLocaleString()} 萬
          </div>
          <div style={{ color: theme.palette.text.secondary }}>
            佔比：{percentage}%
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <ResponsiveContainer width="100%" height="100%">
      <PieChart>
        <Pie
          data={processedData}
          cx="50%"
          cy="50%"
          innerRadius="60%"
          outerRadius="80%"
          paddingAngle={2}
          dataKey="value"
        >
          {processedData.map((entry) => (
            <Cell key={entry.id} fill={entry.color} />
          ))}
        </Pie>
        <Tooltip content={<CustomTooltip />} />
        <Legend 
          verticalAlign="middle" 
          align="right"
          layout="vertical"
        />
      </PieChart>
    </ResponsiveContainer>
  );
};

export default RegionRatioChart; 