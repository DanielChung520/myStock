import {
  Box,
  Button,
  Card,
  CardContent,
  FormControl,
  IconButton,
  Option,
  Select,
  Sheet,
  Typography,
  Stack
} from '@mui/joy';
import { useState } from 'react';
import MenuIcon from '@mui/icons-material/Menu';
import MenuOpenIcon from '@mui/icons-material/MenuOpen';
import BarLine from '@component/Charts/BarLine';
import OpenWithOutlinedIcon from '@mui/icons-material/OpenWithOutlined';
import CardHeader from '@component/CardHeader.jsx';
import { useTheme } from '@mui/joy/styles';
import DailyPowerChart from '@component/Charts/DailyPowerChart';
import PowerRatioChart from '@component/Charts/PowerRatioChart';
import CarbonEmissionChart from '@component/Charts/CarbonEmissionChart';
import HeatMap from '@component/Charts/HeatMap.jsx';

function Dashboard() {
  const [isSidebarExpanded, setIsSidebarExpanded] = useState(true);
  const theme = useTheme();

  // 定義通用的卡片樣式
  const cardStyle = {
    height: '100%',
    display: 'flex',
    flexDirection: 'column',
    position: 'relative',
    overflow: 'hidden',
    bgcolor: 'background.surface',
    backdropFilter: 'blur(20px)',
    border: '1px solid',                   // Joy UI 使用简化边框
    borderColor: 'neutral.outlinedBorder', // 使用主题色
    boxShadow: 'md',
    '&:hover': {
      bgcolor: 'background.level1',
      transition: 'background-color 0.3s ease'
    }
  };

  const carbonData = [
    { 
      name: '風能',
      type: 'wind',
      value: 38.2
    },
    { 
      name: '太陽能',
      type: 'solar',
      value: 45.6
    },
    { 
      name: '生質能',
      type: 'biomass',
      value: 21.5
    }
  ];
  
  const totalCarbon = carbonData.reduce((sum, item) => sum + item.value, 0);

  // 計算月排碳量（年度的約 1/12）
  const monthCarbonData = [
    { 
      name: '風能',
      type: 'wind',
      value: 3.2
    },
    { 
      name: '太陽能',
      type: 'solar',
      value: 3.8
    },
    { 
      name: '生質能',
      type: 'biomass',
      value: 1.8
    }
  ];
  
  // 計算日排碳量（月度的約 1/30）
  const dayCarbonData = [
    { 
      name: '風能',
      type: 'wind',
      value: 0.11
    },
    { 
      name: '太陽能',
      type: 'solar',
      value: 0.13
    },
    { 
      name: '生質能',
      type: 'biomass',
      value: 0.06
    }
  ];
  
  const monthTotalCarbon = monthCarbonData.reduce((sum, item) => sum + item.value, 0);
  const dayTotalCarbon = dayCarbonData.reduce((sum, item) => sum + item.value, 0);

  // 在組件內添加模擬數據
  const heatMapData = [
    { name: '部門A', value: 95 },
    { name: '部門B', value: 80 },
    { name: '部門C', value: 65 },
    { name: '部門D', value: 50 },
    { name: '部門E', value: 45 },
    { name: '部門F', value: 30 },
    { name: '部門G', value: 25 },
    { name: '部門H', value: 15 },
    { name: '部門I', value: 10 }
  ].map(item => ({
    ...item,
    itemStyle: {
      opacity: item.value / 100 * 0.8 + 0.2
    }
  }));

  return (
    <Box sx={{ display: 'flex', gap: 1.5 , height: 'calc(100vh - 70px)'}}>
      {/* 側邊欄 */}
      <Sheet 
        variant="outlined"
        sx={{
          width: isSidebarExpanded ? 240 : 56,
          overflow: 'hidden',
          transition: 'all 0.3s ease',
          position: 'relative',
          flexShrink: 0,
          bgcolor: 'background.surface',
          borderRadius: 'sm',
          boxShadow: 'md',
        }}>
        {/* 标题区域 */}
        <Box sx={{ 
          display: 'flex',
          alignItems: 'center',
          bgcolor: 'primary.main', 
          color: 'white',
          p: 1,
          height: 48,
          position: 'relative'
        }}>
          <IconButton 
            color="inherit"
            onClick={() => setIsSidebarExpanded(!isSidebarExpanded)}
            sx={{ 
              position: 'absolute',
              left: 8,
              zIndex: 1
            }}
          >
            {isSidebarExpanded ? <MenuOpenIcon /> : <MenuIcon />}
          </IconButton>
          {isSidebarExpanded && (
            <Typography 
              variant="subtitle1" 
              sx={{ 
                width: '100%',
                textAlign: 'center',
                pl: 4
              }}
            >
              條件設置
            </Typography>
          )}
        </Box>

        {/* 筛选条件内容 */}
        <Box sx={{ 
          height: 'calc(100% - 48px)',
          overflow: 'auto',
          transition: 'opacity 0.2s',
          opacity: isSidebarExpanded ? 1 : 0,
          pointerEvents: isSidebarExpanded ? 'auto' : 'none',
          p: 2
        }}>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
            {/* 年份选择 */}
            <FormControl>
              <Select 
                defaultValue="2023"
                variant="outlined"
                sx={{ 
                  '& .MuiSelect-select': {
                    padding: '8px 32px 8px 12px'
                  }
                }}
              >
                <Option value="2023">2023</Option>
                <Option value="2022">2022</Option>
              </Select>
            </FormControl>

            {/* 月份选择 */}
            <FormControl>
              <Select defaultValue="all">
                <Option value="all">全部</Option>
                {[...Array(12)].map((_, i) => (
                  <Option key={i + 1} value={i + 1}>{i + 1}月</Option>
                ))}
              </Select>
            </FormControl>

            {/* 优先级 */}
            <FormControl
              sx={{ 
                width: '100%',
                '--Select-minHeight': '32px'
              }}
            >
              <Select defaultValue="all">
                <Option value="all">全部</Option>
                <Option value="high">高</Option>
                <Option value="medium">中</Option>
                <Option value="low">低</Option>
              </Select>
            </FormControl>

            {/* 严重程度 */}
            <FormControl
              sx={{ 
                width: '100%',
                '--Select-minHeight': '32px'
              }}
            >
              <Select defaultValue="all">
                <Option value="all">全部</Option>
                <Option value="critical">严重</Option>
                <Option value="major">重要</Option>
                <Option value="minor">次要</Option>
              </Select>
            </FormControl>

            {/* 工作类型 */}
            <FormControl
              sx={{ 
                width: '100%',
                '--Select-minHeight': '32px'
              }}
            >
              <Select defaultValue="all">
                <Option value="all">全部</Option>
                <Option value="incident">故障</Option>
                <Option value="request">请求</Option>
              </Select>
            </FormControl>

            {/* 请求类别 */}
            <FormControl
              sx={{ 
                width: '100%',
                '--Select-minHeight': '32px'
              }}
            >
              <Select defaultValue="all">
                <Option value="all">全部</Option>
              </Select>
            </FormControl>

            {/* 重置按钮 */}
            <Button variant="contained" color="primary" fullWidth>
              重置筛选
            </Button>
          </Box>
        </Box>
      </Sheet>

      {/* 主要內容 */}
      <Stack spacing={1} sx={{ flex: 1 }}>
        {/* 頂部卡片 */}
        <Box sx={{ 
          display: 'flex', 
          gap: 2,
          '& .MuiCard-root': { // 針對 Material UI 卡片樣式
            borderRadius: '4px',
            overflow: 'visible'
          }
        }}>
          <Card sx={{ flex: 1 ,padding: 0}}>
            <CardHeader 
              title="年碳排量"
              bgColor="primary.500"
              onExpand={() => console.log('Expand work order')}
            />
            <CardContent sx={{ 
              flexGrow: 1,
              p: 1,
              display: 'flex',
              alignItems: 'flex-end',
              justifyContent: 'center',
              // pb: 1,
              height: '100%',
              overflow: 'visible',
              mt: 5
            }}>
              <CarbonEmissionChart 
                data={carbonData}
                total={totalCarbon}
                width="100%"
                height="100%"
              />
            </CardContent>
          </Card>
          <Card sx={{ flex: 1  ,padding: 0}}>
            <CardHeader 
              title="月排碳量"
              bgColor="primary.500"
              onExpand={() => console.log('Expand closure')}
            />
            <CardContent sx={{ 
              flexGrow: 1,
              p: 1,
              display: 'flex',
              alignItems: 'flex-end',
              justifyContent: 'center',
              // pb: 3,
              height: '100%',
              overflow: 'visible',
              mt: 5
            }}>
              <CarbonEmissionChart 
                data={monthCarbonData}
                total={monthTotalCarbon}
                width="100%"
                height="100%"
              />
            </CardContent>
          </Card>
          <Card sx={{ flex: 1  ,padding: 0}}>
            <CardHeader 
              title="日排碳量"
              bgColor="primary.500"
              onExpand={() => console.log('Expand rate')}
            />
            <CardContent sx={{ 
              flexGrow: 1,
              p: 1,
              display: 'flex',
              alignItems: 'flex-end',
              justifyContent: 'center',
              // pb: 3,
              height: '100%',
              overflow: 'visible',
              mt: 5
            }}>
              <CarbonEmissionChart 
                data={dayCarbonData}
                total={dayTotalCarbon}
                width="100%"
                height="100%"
              />
            </CardContent>
          </Card>
          <Card sx={{ flex: 1  ,padding: 0}}>
            <CardHeader 
              title="發電熱力圖"
              bgColor="primary.500"
              onExpand={() => console.log('Expand SLA')}
            />
            <CardContent sx={{ 
              flexGrow: 1,
              mt: 1.5,
              height: 'calc(100% - 35px)',
              backgroundColor: 'transparent'
            }}>
              <HeatMap 
                data={heatMapData}
                style={{ height: 200, backgroundColor: 'transparent' }}
              />
            </CardContent>
          </Card>
        </Box>

        {/* 圖表區域 */}
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Card sx={{ flex: 1  ,padding: 0}}>
            <CardHeader 
              title="年出貨量"
            />
            <CardContent sx={{ 
              flexGrow: 1,
              p: 0,
              '&:last-child': { pb: 0 },
              position: 'relative',
              display: 'flex',
              flexDirection: 'column',
              height: 'calc(100% - 35px)',
              mb: '1px',
              mt: '30px',
            }}>
              <Box sx={{ 
                height: '100%',
                width: '100%',
                position: 'relative',
                pt: 5,
                display: 'flex',          // 添加 flex 佈局
                flexDirection: 'column', // 垂直排列
                gap: 1                   // 元素間距
              }}>
                {/* 效率指標 */}
                <Box sx={{ 
                  display: 'flex',
                  alignItems: 'baseline',
                  gap: 0.5,
                  pr: 2,
                  position: 'absolute',
                  top: 2,
                  right: 10,
                  zIndex: 1,
                  justifyContent: 'flex-end'
                }}>
                  <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                    發電效率
                  </Typography>
                  <Typography variant="h3" sx={{ 
                    fontWeight: 'bold',
                    color: 'red',
                    fontStyle: 'italic'
                  }}>
                    52.3
                  </Typography>
                  <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                    %
                  </Typography>
                </Box>
                
                <BarLine
                  dataScope="all"
                  timeRange="year"
                  width="100%"
                  height="100%"
                />
              </Box>
            </CardContent>
          </Card>
          <Card sx={{ flex: 1  ,padding: 0}}>
            <CardHeader 
              title="季出貨量"
              onExpand={() => console.log('Expand quarterly')}
            />
            <CardContent sx={{ 
              flexGrow: 1,
              p: 0,
              '&:last-child': { pb: 0 },
              position: 'relative',
              display: 'flex',
              flexDirection: 'column',
              height: 'calc(100% - 35px)',
              mb: '1px',
              mt: '30px'
            }}>
              {/* 效率显示区块 - 与年度卡片完全一致 */}
              <Box sx={{ 
                display: 'flex',
                alignItems: 'baseline',
                gap: 0.5,
                pr: 2,
                position: 'absolute',
                top: 2,
                right: 10,
                zIndex: 1,
                justifyContent: 'flex-end'
              }}>
                <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                  發電效率
                </Typography>
                <Typography variant="h3" sx={{ 
                  fontWeight: 'bold',
                  color: 'red',
                  fontStyle: 'italic'
                }}>
                  48.9
                </Typography>
                <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                  %
                </Typography>
              </Box>

              {/* 图表容器 - 与年度卡片相同结构 */}
              <Box sx={{ 
                height: '100%',
                width: '100%',
                position: 'relative',
                pt: 5,
                display: 'flex',
                flexDirection: 'column',
                gap: 1
              }}>
                <BarLine
                  dataScope="all"
                  timeRange="quarter"
                  width="100%"
                  height="100%"
                />
              </Box>
            </CardContent>
          </Card>
          <Card sx={{ flex: 1  ,padding: 0}}>
            <CardHeader 
              title="月出貨量"
              onExpand={() => console.log('Expand monthly')}
            />
            <CardContent sx={{ 
              flexGrow: 1,
              p: 0,
              '&:last-child': { pb: 0 },
              position: 'relative',
              display: 'flex',
              flexDirection: 'column',
              height: 'calc(100% - 35px)',
              mb: '1px',
              mt: '30px'
            }}>
              {/* 效率显示区块 */}
              <Box sx={{ 
                display: 'flex',
                alignItems: 'baseline',
                gap: 0.5,
                pr: 2,
                position: 'absolute',
                top: 2,
                right: 10,
                zIndex: 1,
                justifyContent: 'flex-end'
              }}>
                <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                  發電效率
                </Typography>
                <Typography variant="h3" sx={{ 
                  fontWeight: 'bold',
                  color: 'red',
                  fontStyle: 'italic'
                }}>
                  50.1
                </Typography>
                <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                  %
                </Typography>
              </Box>

              {/* 图表容器 */}
              <Box sx={{ 
                height: '100%',
                width: '100%',
                position: 'relative',
                pt: 5,
                display: 'flex',
                flexDirection: 'column',
                gap: 1
              }}>
                <BarLine
                  dataScope="all"
                  timeRange="month"
                  year="2024"
                  month="12"
                  width="100%"
                  height="100%"
                />
              </Box>
            </CardContent>
          </Card>
        </Box>

        {/* 底部图表卡片 - 占5份 */}
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Card sx={{ flex: 1  ,padding: 0}}>
            <CardHeader 
              title="日出貨量統計"
              headerWidth="30%"
              onExpand={() => console.log('Expand daily')}
            />
            <CardContent sx={{ 
              flexGrow: 1,
              p: 0,
              '&:last-child': { pb: 0 },
              position: 'relative',
              display: 'flex',
              flexDirection: 'column',
              height: 'calc(100% - 35px)',
              mb: '1px',
              mt: '30px'
            }}>
              {/* 图表容器 */}
              <Box sx={{ 
                height: '100%',
                width: '100%',
                position: 'relative',
                pt: 5,
                display: 'flex',
                flexDirection: 'column',
                gap: 1
              }}>
                <DailyPowerChart
                  date="2025-01-31"
                  width="100%"
                  height="100%"
                />
              </Box>
            </CardContent>
          </Card>
          <Card sx={{ flex: 1  ,padding: 0}}>
            <CardHeader 
              title="日出貨例"
              bgColor="primary.light"
              onExpand={() => console.log('Expand power ratio')}
            />
            <CardContent sx={{ 
              flexGrow: 1,
              pt: 3,
              '&:last-child': { pb: 0 },
              display: 'flex',
              flexDirection: 'column',
              height: 'calc(100% - 25px)',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <PowerRatioChart
                date="2025-01-31"
                width="85%"
                height="85%"
              />
            </CardContent>
          </Card>
        </Box>
      </Stack>
    </Box>
  );
}

export default Dashboard; 