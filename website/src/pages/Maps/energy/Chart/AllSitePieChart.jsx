import { Box, useTheme } from '@mui/joy';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Label, Tooltip } from 'recharts';
import CardHeader from '../../../component/CardHeader';

const AllSitePieChart = () => {
  const theme = useTheme();

  // 模擬數據
  const data = [
    { name: '北部銷售處', value: 35.8 },
    { name: '中部銷售處', value: 42.3 },
    { name: '南部銷售處', value: 15.4 },
    { name: '東部銷售處', value: 6.5 }
  ];

  // 使用 Joy UI 主題顏色，但轉換為實際的顏色值
  const COLORS = [
    theme.palette.primary[500],
    theme.palette.success[500],
    theme.palette.warning[500],
    theme.palette.neutral[500]
  ];

  return (
    <Box
      sx={{
        height: '100%',
        backgroundColor: 'background.surface',
        borderRadius: '10px',
        boxShadow: 'md',
        overflow: 'hidden'  // 移除 borderTopLeftRadius，讓 CardHeader 控制圓角
      }}
    >
      <CardHeader
        title="本月銷售比例"
        headerWidth="45%"
        headerHeight={40}
        borderRadius="0px 0 10px 0"  // 設置左上和右下圓角
        showExpand={false}
        bgColor={theme.palette.primary[500]}
        sx={{
          '& .MuiTypography-root': {
            color: theme.palette.text.primary,
          }
        }}
      />
      
      <Box sx={{ 
        width: '100%', 
        height: 250,
        overflow: 'hidden'
      }}>
        <ResponsiveContainer>
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="68%"
              innerRadius={40}
              outerRadius={80}
              paddingAngle={2}
              dataKey="value"
              label={({ name, value }) => `${name} ${value}%`}
              labelLine={true}
            >
              {data.map((entry, index) => (
                <Cell 
                  key={`cell-${index}`} 
                  fill={COLORS[index % COLORS.length]} 
                />
              ))}
            </Pie>
            <Tooltip 
              formatter={(value) => `${value}%`}
              contentStyle={{ 
                backgroundColor: theme.palette.background.surface,
                border: `1px solid ${theme.palette.divider}`,
                fontSize: 11
              }}
              labelStyle={{ 
                color: theme.palette.text.primary,
                fontSize: 11 
              }}
            />
            <Legend 
              layout="vertical"
              verticalAlign="middle"
              align="left"
              wrapperStyle={{ 
                fontSize: 12,
                color: theme.palette.text.primary,
                paddingLeft: 10,
                paddingTop: 10,
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </Box>
    </Box>
  );
};

export default AllSitePieChart;
