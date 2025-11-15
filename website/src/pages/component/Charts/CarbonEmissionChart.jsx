import React, { useState, useEffect } from 'react';
import { useTheme } from '@mui/joy/styles';
import { PieChart, Pie, Cell, ResponsiveContainer, Text, Label } from 'recharts';
import { useColorScheme } from '@mui/joy/styles';

// 定義 PropTypes
const CarbonEmissionChart = ({ 
  data = [], 
  total = 0,
  width = '100%', 
  height = '100%',
  colors = {
    wind: 'var(--joy-palette-primary-500)',  
    biomass: 'var(--joy-palette-success-500)',
    solar: 'var(--joy-palette-warning-500)'
  }
}) => {
  const theme = useTheme();
  const { mode } = useColorScheme();
  
  // 計算百分比
  const dataWithPercentage = data.map(item => ({
    ...item,
    color: colors[item.type] || theme.palette.neutral[500],
    percentage: ((item.value / total) * 100).toFixed(1)
  }));

  // 修改容器樣式
  const containerStyle = {
    width,
    height,
    borderRadius: 'var(--joy-radius-md)',
    backgroundColor: 'var(--joy-palette-background-surface)',
    border: '1px solid var(--joy-palette-neutral-700)',
    transition: 'all 0.3s ease' // 添加過渡效果
  };

  // 修改中央文字樣式
  const centerTextStyle = {
    mainValue: {
      fill: 'var(--joy-palette-text-primary)',
      fontSize: 20,
      fontWeight: 600,
      filter: mode === 'dark' ? 'drop-shadow(0 2px 2px rgba(0,0,0,0.5))' : 'none'
    },
    subText: {
      fill: 'var(--joy-palette-text-tertiary)',
      fontSize: 12
    }
  };

  return (
    <div style={containerStyle}>
      <ResponsiveContainer width="100%" height="100%" debounce={1}>
        <PieChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
          <defs>
            <filter id="textBackground" x="-50%" y="-50%" width="200%" height="200%">
              <feFlood floodColor="#fff" result="bg" />
              <feComposite in="bg" in2="SourceGraphic" operator="behind" />
            </filter>
          </defs>

          <Pie
            data={dataWithPercentage}
            cx="50%"
            cy="65%"
            innerRadius="65%"
            outerRadius="100%"
            paddingAngle={2}
            dataKey="value"
            labelLine={{ 
              stroke: theme.palette.neutral[400], // 使用中性色
              strokeWidth: 1,
              strokeDasharray: '2 2'
            }}
            label={({
              cx,
              cy,
              midAngle,
              innerRadius,
              outerRadius,
              value,
              index,
              percentage,
              name
            }) => {
              const RADIAN = Math.PI / 180;
              const radius = outerRadius + 20;
              const x = cx + radius * Math.cos(-midAngle * RADIAN);
              const y = cy + radius * Math.sin(-midAngle * RADIAN);
              
              return (
                <g>
                  <text
                    x={x}
                    y={y - 6}
                    fill={theme.palette.text.primary}
                    textAnchor={x > cx ? 'start' : 'end'}
                    style={{
                      fontSize: '10px',
                      opacity: mode === 'dark' ? 0.9 : 0.8, // 深色模式提高透明度
                      fontFamily: theme.typography.fontFamily,
                      textShadow: '0 1px 2px rgba(0,0,0,0.05)'
                    }}
                  >
                    {name}
                  </text>
                  <text
                    x={x}
                    y={y + 8}
                    fill={theme.palette.text.primary}
                    textAnchor={x > cx ? 'start' : 'end'}
                    style={{
                      fontSize: '12px',
                      fontWeight: 600,
                      fontFamily: theme.typography.fontFamily,
                    }}
                  >
                    {`${value.toFixed(1)}t `}
                    <tspan
                      dx={2}
                      fill={theme.palette.neutral[600]}
                      style={{
                        fontSize: '10px',
                        fontStyle: 'italic',
                        fontWeight: 400
                      }}
                    >
                      ({percentage}%)
                    </tspan>
                  </text>
                </g>
              );
            }}
          >
            {dataWithPercentage.map((entry, index) => (
              <Cell key={index} fill={entry.color} />
            ))}
          </Pie>
          
          {/* 中央文字 */}
          <g>
            <text 
              x="50%"
              y="48%"
              textAnchor="middle"
              fill={theme.palette.neutral[600]}
              fontSize={12}
              style={{
                fontFamily: theme.typography.fontFamily,
                fontWeight: 500
              }}
            >
              總計
            </text>
            <text 
              x="50%"
              y="65%"
              textAnchor="middle"
              style={centerTextStyle.mainValue}
            >
              {total.toFixed(1)}
            </text>
            <text 
              x="50%"
              y="76%"
              textAnchor="middle"
              style={centerTextStyle.subText}
            >
              CO₂ 當量
            </text>
          </g>
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
};

export default CarbonEmissionChart; 