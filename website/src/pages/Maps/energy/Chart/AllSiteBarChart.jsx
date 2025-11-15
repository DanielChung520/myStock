import { Box, useTheme } from '@mui/joy';
import { ChartContainer, BarPlot, LinePlot, ChartsXAxis, ChartsYAxis, ChartsLegend } from '@mui/x-charts';
import CardHeader from '../../../component/CardHeader';

const AllSiteBarChart = () => {
  const theme = useTheme();
  const isDarkMode = theme.palette.mode === 'dark';

  // 模擬數據
  const monthlyOutput = [1560.3, 1420.8, 1870.5, 1980.4, 2250.6, 2450.2, 2670.8, 2780.4, 2340.5, 1890.3, 1670.2, 1450.6];
  const accumulated = [1560.3, 2990.1, 4860.6, 6850.0, 9100.6, 11550.8, 14230.6, 17020.0, 19360.5, 21250.8, 22930.0, 24380.6];
  const xLabels = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'];

  return (
    <Box
      sx={{
        height: '100%',
        backgroundColor: 'background.surface',
        borderRadius: '10px',
        boxShadow: 'md',
        overflow: 'hidden',
        display: 'flex',
        flexDirection: 'column'
      }}
    >
      <CardHeader
        title="本月銷售統計"
        headerWidth="45%"
        headerHeight={40}
        borderRadius="0px 0 10px 0"
        showExpand={false}
        bgColor={isDarkMode ? theme.palette.primary[800] : theme.palette.primary[500]}
        sx={{
          '& .MuiTypography-root': {
            color: '#FFFFFF',
          }
        }}
      />
      
      <Box sx={{ 
        width: '100%',
        flex: 1,
        display: 'flex',
        alignItems: 'center',
        p: 2
      }}>
        <ChartContainer
          width={600}
          height={250}
          series={[
            {
              data: monthlyOutput,
              label: '月銷售額',
              type: 'bar',
              yAxisKey: 'leftAxisId',
              color: isDarkMode ? theme.palette.primary[300] : theme.palette.primary[500],
              valueFormatter: (value) => `${value}萬`,
            },
            {
              data: accumulated,
              label: '年度累計',
              type: 'line',
              yAxisKey: 'rightAxisId',
              color: isDarkMode ? theme.palette.warning[300] : theme.palette.warning[500],
              valueFormatter: (value) => `${value}萬`,
            },
          ]}
          xAxis={[{
            data: xLabels,
            scaleType: 'band',
            tickLabelStyle: {
              fill: isDarkMode ? '#fff' : '#2D3436',
              fontSize: 11,
            },
          }]}
          yAxis={[
            {
              id: 'leftAxisId',
              scaleType: 'linear',
              label: '月銷售額 (萬)',
              labelStyle: {
                fill: isDarkMode ? '#fff' : '#2D3436',
              },
              tickLabelStyle: {
                fill: isDarkMode ? '#fff' : '#2D3436',
              },
            },
            {
              id: 'rightAxisId',
              scaleType: 'linear',
              label: '年度累計 (萬)',
              position: 'right',  // 指定位置為右側
              labelStyle: {
                fill: isDarkMode ? '#fff' : '#2D3436',
              },
              tickLabelStyle: {
                fill: isDarkMode ? '#fff' : '#2D3436',
              },
            },
          ]}
          legend={{
            direction: 'row',
            position: { vertical: 'top', horizontal: 'middle' },
            padding: 0,
            itemMarkWidth: 10,
            itemMarkHeight: 10,
            labelStyle: {
              fill: isDarkMode ? '#fff' : '#2D3436',
              fontSize: 11,
            },
          }}
          sx={{
            '.MuiChartsAxis-line': {
              stroke: isDarkMode ? '#fff' : '#2D3436',
            },
            '.MuiChartsAxis-tick': {
              stroke: isDarkMode ? '#fff' : '#2D3436',
            },
            '.MuiChartsAxis-grid': {
              stroke: isDarkMode ? 'rgba(255, 255, 255, 0.65)' : 'rgba(0, 0, 0, 0.1)',
            },
            '.MuiLineElement-root': {
              strokeWidth: 2,
            },
          }}
        >
          <BarPlot />
          <LinePlot />
          <ChartsXAxis />
          <ChartsYAxis position="left" />
          <ChartsYAxis position="right" />
          <ChartsLegend />
        </ChartContainer>
      </Box>
    </Box>
  );
};

export default AllSiteBarChart;
