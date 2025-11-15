import { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Card,
  Button,
  CircularProgress,
  Typography,
  IconButton,
  Select,
  Option,
  Divider,
  Checkbox,
  List,
  ListItem,
  ListItemButton,
  ListItemDecorator,
  Tabs,
  TabList,
  Tab,
  TabPanel
} from '@mui/joy';
import { Collapse } from '@mui/material';
import { Menu, Close, ExpandMore, ChevronRight } from '@mui/icons-material';
import TextField from '../component/TextField';
import modelList from '../../data/modelList.json';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { useColorScheme } from '@mui/joy/styles';

// 模拟订单数据
const mockOrderData = [
  { date: '2024-01', actual: 2400, forecast: 2200 },
  { date: '2024-02', actual: 2100, forecast: 2300 },
  { date: '2024-03', actual: 2800, forecast: 2500 },
  { date: '2024-04', actual: 3000, forecast: 2700 },
  { date: '2024-05', actual: 3200, forecast: 2900 },
];

const mockProducts = [
  {
    id: 'P-1001',
    name: '生物质颗粒燃料',
    forecasts: {
      week: { predicted: 1200, actual: 1150, accuracy: 0.92, std: 45 },
      month: { predicted: 5200, actual: 4800, accuracy: 0.88, std: 120 },
      quarter: { predicted: 15600, actual: 14200, accuracy: 0.85, std: 300 }
    }
  },
  {
    id: 'P-1002',
    name: '有机肥料',
    forecasts: {
      week: { predicted: 800, actual: 750, accuracy: 0.89, std: 35 },
      month: { predicted: 3500, actual: 3200, accuracy: 0.84, std: 90 },
      quarter: { predicted: 10500, actual: 9800, accuracy: 0.82, std: 220 }
    }
  },
  {
    id: 'P-1003',
    name: '生物柴油',
    forecasts: {
      week: { predicted: 1800, actual: 1750, accuracy: 0.92, std: 65 },
      month: { predicted: 7800, actual: 8100, accuracy: 0.89, std: 150 },
      quarter: { predicted: 23400, actual: 24500, accuracy: 0.87, std: 400 }
    }
  },
  {
    id: 'P-1004',
    name: '沼气发电设备',
    forecasts: {
      week: { predicted: 25, actual: 28, accuracy: 0.85, std: 3 },
      month: { predicted: 110, actual: 105, accuracy: 0.82, std: 8 },
      quarter: { predicted: 330, actual: 315, accuracy: 0.80, std: 20 }
    }
  },
  {
    id: 'P-1005',
    name: '生物质锅炉',
    forecasts: {
      week: { predicted: 15, actual: 14, accuracy: 0.88, std: 2 },
      month: { predicted: 65, actual: 62, accuracy: 0.85, std: 5 },
      quarter: { predicted: 195, actual: 185, accuracy: 0.83, std: 15 }
    }
  },
  {
    id: 'P-1006',
    name: '生物质气化炉',
    forecasts: {
      week: { predicted: 8, actual: 7, accuracy: 0.78, std: 1.5 },
      month: { predicted: 35, actual: 32, accuracy: 0.75, std: 4 },
      quarter: { predicted: 105, actual: 98, accuracy: 0.72, std: 12 }
    }
  },
  {
    id: 'P-1007',
    name: '有机废弃物处理设备',
    forecasts: {
      week: { predicted: 3, actual: 3, accuracy: 0.95, std: 0.5 },
      month: { predicted: 15, actual: 14, accuracy: 0.90, std: 2 },
      quarter: { predicted: 45, actual: 42, accuracy: 0.88, std: 6 }
    }
  }
];

const mockOrderDetails = [
  {
    orderId: 'SO-202405-001',
    product: '生物质颗粒燃料',
    shipDate: '2024-05-15',
    region: '華北',
    location: '北京市朝陽區',
    quantity: 1200
  },
  {
    orderId: 'SO-202405-002',
    product: '有机肥料',
    shipDate: '2024-05-18',
    region: '華南',
    location: '廣州市天河區',
    quantity: 800
  },
  {
    orderId: 'SO-202405-003',
    product: '生物质颗粒燃料',
    shipDate: '2024-05-20',
    region: '華東',
    location: '上海市浦東新區',
    quantity: 1500
  },
  {
    orderId: 'SO-202405-004',
    product: '生物柴油',
    shipDate: '2024-05-22',
    region: '華中',
    location: '武漢市江岸區',
    quantity: 2000
  },
  {
    orderId: 'SO-202405-005',
    product: '沼气发电设备',
    shipDate: '2024-05-25',
    region: '西南',
    location: '成都市高新區',
    quantity: 30
  },
  {
    orderId: 'SO-202405-006',
    product: '生物质锅炉',
    shipDate: '2024-05-28',
    region: '東北',
    location: '瀋陽市和平區',
    quantity: 18
  },
  {
    orderId: 'SO-202405-007',
    product: '生物质颗粒燃料',
    shipDate: '2024-05-30',
    region: '華南',
    location: '深圳市福田區',
    quantity: 1800
  },
  {
    orderId: 'SO-202406-001',
    product: '有机肥料',
    shipDate: '2024-06-02',
    region: '華東',
    location: '南京市鼓樓區',
    quantity: 950
  },
  {
    orderId: 'SO-202406-002',
    product: '生物质气化炉',
    shipDate: '2024-06-05',
    region: '華北',
    location: '天津市濱海新區',
    quantity: 5
  },
  {
    orderId: 'SO-202406-003',
    product: '有机废弃物处理设备',
    shipDate: '2024-06-08',
    region: '華南',
    location: '珠海市香洲區',
    quantity: 2
  }
];

// 获取周期标签
const getPeriodLabel = (period) => {
  const labels = {
    week: '周',
    month: '月',
    quarter: '季'
  };
  return labels[period] || '';
};

// 生成图表数据（示例）
const generateChartData = (period) => {
  const baseData = {
    week: [
      { date: '第1周', predicted: 1200, actual: 1150 },
      { date: '第2周', predicted: 1250, actual: 1300 },
      { date: '第3周', predicted: 1180, actual: 1220 },
      { date: '第4周', predicted: 1300, actual: 1280 },
      { date: '第5周', predicted: 1350, actual: 1400 }
    ],
    month: [
      { date: '1月', predicted: 5200, actual: 4800 },
      { date: '2月', predicted: 5500, actual: 5100 },
      { date: '3月', predicted: 5800, actual: 5600 },
      { date: '4月', predicted: 6000, actual: 6200 },
      { date: '5月', predicted: 6500, actual: 6800 }
    ],
    quarter: [
      { date: 'Q1', predicted: 15600, actual: 14200 },
      { date: 'Q2', predicted: 16500, actual: 15800 },
      { date: 'Q3', predicted: 17200, actual: 16800 },
      { date: 'Q4', predicted: 19000, actual: 20500 }
    ]
  };
  return baseData[period] || [];
};

// 在组件顶部定义颜色变量
const chartColors = {
  actual: '#FFA726', // 亮橙色
  forecast: '#4DD0E1', // 青蓝色
  predicted: '#FF8A65', // 珊瑚红
  trend: '#81C784' // 草绿色
};

export default function SalesForecast() {
  const { mode } = useColorScheme();
  const isDark = mode === 'dark';

  // 动态颜色配置
  const dynamicColors = {
    actual: isDark ? '#FFA726' : '#1976d2',
    forecast: isDark ? '#4DD0E1' : '#4caf50'
  };

  const [loading, setLoading] = useState(false);
  //
  const [selectedModel, setSelectedModel] = useState(
    modelList.length > 0 ? modelList[modelList.length - 1].id : ''
  );
  const [formData, setFormData] = useState({
    modelName: '',
    trainingDate: '',
    paramStart: '',
    paramEnd: '',
    businessUnit: '',
    forecastPeriod: ['month'],
    score: '',
    stdDev: '',
    direction: 'improving'
  });
  const [orgTree, setOrgTree] = useState([]);

  // 加载模型列表（反序）
  const sortedModels = [...modelList].reverse();

  // 当选择模型时自动填充表单
  useEffect(() => {
    if (selectedModel) {
      const model = modelList.find(m => m.id === selectedModel);
      if (model) {
        setFormData({
          modelName: model.name,
          trainingDate: model.trainingDate,
          paramStart: '2023-01-01', // 示例数据
          paramEnd: '2023-12-31',
          businessUnit: 'Sales Dept',
          forecastPeriod: ['month'],
          score: model.evaluation.score.toFixed(2),
          stdDev: model.evaluation.std_dev.toFixed(2),
          direction: model.evaluation.direction
        });
      }
    }
  }, [selectedModel]);

  // 获取组织架构数据
  useEffect(() => {
    const fetchOrganization = async () => {
      try {
        const response = await axios.get('/api/bu/organization/full');
        const addTreeState = (dept, level = 0) => ({
          ...dept,
          level,
          expanded: false,
          children: dept.children?.map(child => addTreeState(child, level + 1))
        });
        setOrgTree(addTreeState(response.data));
      } catch (error) {
        console.error('获取组织架构失败:', error);
      }
    };
    fetchOrganization();
  }, []);

  // 处理多选逻辑
  const handleForecastChange = (period) => {
    const newPeriods = formData.forecastPeriod.includes(period)
      ? formData.forecastPeriod.filter(p => p !== period)
      : [...formData.forecastPeriod, period];
    setFormData({...formData, forecastPeriod: newPeriods});
  };

  const trainModel = async () => {
    try {
      const response = await fetch('/api/ai/train_model', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${userToken}`
        },
        body: JSON.stringify({
          start_date: '2023-01-01',
          end_date: '2023-12-31',
          dept_id: 'A101'
        })
      });
      
      const result = await response.json();
      if (response.ok) {
        console.log('训练成功:', result);
      } else {
        console.error('训练失败:', result.error);
      }
    } catch (error) {
      console.error('请求失败:', error);
    }
  };

  return (
    <Box sx={{ 
      flex: 1, 
      p: 1, 
      height: '98vh',
      backgroundColor: 'background.level1',
      overflow: 'hidden'
    }}>
      <Grid container 
        spacing={1} 
        sx={{ 
          height: '95%',
          '& > .MuiGrid-item': {
            display: 'flex',
            flexDirection: 'column'
          }
        }}
      >
        {/* 左侧配置区域 (3/12) */}
        <Grid xs={12} md={4} lg={3} xl={3}>
          <Card
            variant="outlined"
            sx={{
              height: '100%',
              minHeight: 300,
              backgroundColor: 'background.surface',
              boxShadow: 'md',
              borderRadius: 'lg',
              overflow: 'auto'
            }}
          >
            <Typography level="h4" component="h2" mb={2} sx={{ color: 'primary.600' }}>
              模型列表及參數配置
            </Typography>
            
            {/* 模型选择列表 */}
            <Box sx={{ display: 'flex', gap: 1, mb: 2, alignItems: 'center' }}>
              <Select
                value={selectedModel}
                onChange={(e, value) => setSelectedModel(value)}
                placeholder="選擇模型..."
                variant="outlined"
                size="sm"
                sx={{ flex: 1 }}
              >
                {sortedModels.map(model => (
                  <Option key={model.id} value={model.id}>
                    {model.name} ({new Date(model.trainingDate).toLocaleDateString()})
                  </Option>
                ))}
              </Select>
              <Button 
                variant="solid" 
                color="primary"
                size="sm"
                onClick={() => console.log('新增模型')}
              >
                新增
              </Button>
            </Box>

            <Divider sx={{ my: 1 }} />

            {/* 基本参数配置 */}
            <Box sx={{ mb: 2 }}>
              <Typography 
                level="body-sm" 
                component="label" 
                sx={{ color: 'text.secondary', mb: 0.5 }}
              >
                模型名称
              </Typography>
              <TextField
                placeholder="输入模型名称..."
                value={formData.modelName}
                onChange={(e) => setFormData({...formData, modelName: e.target.value})}
              />
            </Box>
            
            <TextField
              label="Training date"
              type="datetime-local"
              value={formData.trainingDate}
              onChange={(e) => setFormData({...formData, trainingDate: e.target.value})}
              slotProps={{ input: { shrink: true } }}
              disabled
            />

            <Divider sx={{ my: 1 }} />

            {/* 训练参数 */}
            <Typography level="title-sm" mb={1}>訓練參數</Typography>
            <Grid container spacing={1}>
              <Grid xs={6}>
                <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
                  <Box sx={{ flex: 1 }}>
                    <Typography 
                      level="body-sm" 
                      component="label" 
                      sx={{ color: 'text.secondary' }}
                    >
                      开始日期
                    </Typography>
                    <TextField
                      type="date"
                      value={formData.paramStart}
                      onChange={(e) => setFormData({...formData, paramStart: e.target.value})}
                      slotProps={{ input: { shrink: true } }}
                    />
                  </Box>
                  <Box sx={{ flex: 1 }}>
                    <Typography 
                      level="body-sm" 
                      component="label" 
                      sx={{ color: 'text.secondary' }}
                    >
                      结束日期
                    </Typography>
                    <TextField
                      type="date"
                      value={formData.paramEnd}
                      onChange={(e) => setFormData({...formData, paramEnd: e.target.value})}
                      slotProps={{ input: { shrink: true } }}
                    />
                  </Box>
                </Box>
              </Grid>
            </Grid>

            <Box sx={{ mt: 1 }}>
              <Typography level="body-sm" component="label" sx={{ color: 'text.secondary', mb: 0.5 }}>
                業務部門
              </Typography>
              <Select
                value={formData.businessUnit}
                onChange={(e, value) => setFormData({...formData, businessUnit: value})}
                placeholder="選擇業務部門"
                variant="outlined"
                size="sm"
              >
                {orgTree.length > 0 && orgTree.map((dept, index) => (
                  <Option key={index} value={dept.dept_name}>
                    {dept.dept_name}
                  </Option>
                ))}
              </Select>
            </Box>

            <Box sx={{ 
              display: 'flex', 
              gap: 2, 
              mt: 1,
              '& .MuiCheckbox-root': {
                borderRadius: 'sm',
                padding: '4px 8px',
                border: '1px solid',
                borderColor: 'neutral.outlinedBorder',
                '&.Mui-checked': {
                  borderColor: 'primary.500',
                  backgroundColor: 'primary.50'
                }
              }
            }}>
              <Checkbox
                label="周預測"
                variant="outlined"
                checked={formData.forecastPeriod === 'week'}
                onChange={() => setFormData({...formData, forecastPeriod: 'week'})}
              />
              <Checkbox
                label="月預測"
                variant="outlined"
                checked={formData.forecastPeriod === 'month'}
                onChange={() => setFormData({...formData, forecastPeriod: 'month'})}
              />
              <Checkbox
                label="季預測"
                variant="outlined"
                checked={formData.forecastPeriod === 'quarter'}
                onChange={() => setFormData({...formData, forecastPeriod: 'quarter'})}
              />
            </Box>

            <Divider sx={{ my: 1 }} />

            {/* 模型評估 */}
            <Typography level="title-sm" mb={1}>模型評估 (XGBoost)</Typography>
            <Grid container spacing={1}>
              <Grid xs={6}>
                <TextField
                  label="Score (R²)"
                  type="number"
                  value={formData.score}
                  inputProps={{ step: "0.01" }}
                  disabled
                />
              </Grid>
              <Grid xs={6}>
                <TextField
                  label="Std Dev"
                  type="number"
                  value={formData.stdDev}
                  inputProps={{ step: "0.01" }}
                  disabled
                />
              </Grid>
            </Grid>

            <Select
              value={formData.direction}
              onChange={(e, value) => setFormData({...formData, direction: value})}
              variant="outlined"
              size="sm"
              sx={{ mt: 1 }}
            >
              <Option value="improving">趨勢向上 ↑</Option>
              <Option value="stable">趨勢平穩 →</Option>
              <Option value="declining">趨勢向下 ↓</Option>
            </Select>
          </Card>
        </Grid>

        {/* 右侧结果区域 (9/12) */}
        <Grid xs={12} md={8} lg={9} xl={9}>
          <Card
            variant="outlined"
            sx={{
              height: '100%',
              minHeight: 300,
              backgroundColor: 'background.body',
              boxShadow: 'md',
              borderRadius: 'lg',
              position: 'relative',
              overflow: 'auto'
            }}
          >
            <Tabs defaultValue="details" sx={{ 
              height: '100%',
              '& > div:first-of-type': {
                position: 'sticky',
                top: 0,
                backgroundColor: 'background.body',
                zIndex: 2
              }
            }}>
              <TabList>
                <Tab value="details">訂單詳細數據</Tab>
                <Tab value="week">周預測</Tab>
                <Tab value="month">月預測</Tab>
                <Tab value="quarter">季預測</Tab>
              </TabList>

              <TabPanel value="details" sx={{ 
                p: 0, 
                height: 'calc(100% - 48px)',
                overflow: 'auto' 
              }}>
                <Box sx={{ 
                  display: 'flex', 
                  flexDirection: 'column', 
                  height: '100%',
                  gap: 2
                }}>
                  {/* 图表区域 */}
                  <Box sx={{ 
                    flex: 1, 
                    minHeight: 300,
                    p: 2,
                    borderBottom: '1px solid',
                    borderColor: 'divider'
                  }}>
                    <Typography level="h4" component="h3" mb={2}>
                      銷售趨勢分析
                    </Typography>
                    <ResponsiveContainer width="100%" height="80%">
                      <LineChart
                        data={mockOrderData}
                        margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
                      >
                        <CartesianGrid 
                          strokeDasharray="3 3" 
                          stroke="var(--joy-palette-neutral-700)"
                        />
                        <XAxis 
                          dataKey="date" 
                          tick={{ fill: 'var(--joy-palette-text-secondary)', fontSize: 12, stroke: 'var(--joy-palette-neutral-500)' }}
                        />
                        <YAxis 
                          tick={{ fill: 'var(--joy-palette-text-secondary)', stroke: 'var(--joy-palette-neutral-500)' }}
                        />
                        <Tooltip 
                          contentStyle={{
                            backgroundColor: 'var(--joy-palette-background-surface)',
                            borderColor: 'var(--joy-palette-neutral-700)'
                          }}
                        />
                        <Line 
                          type="monotone" 
                          dataKey="actual" 
                          stroke={dynamicColors.actual}
                          strokeWidth={2}
                          name="實際銷售額"
                        />
                        <Line 
                          type="monotone" 
                          dataKey="forecast" 
                          stroke={dynamicColors.forecast}
                          strokeWidth={2}
                          name="預測銷售額"
                          strokeDasharray="5 5"
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </Box>

                  {/* 訂單詳細數據表格 */}
                  <Box sx={{ 
                    flex: 1,
                    overflow: 'auto',
                    p: 2
                  }}>
                    <Typography level="h4" component="h3" mb={2}>
                      近期訂單明細
                    </Typography>
                    <Box component="table" sx={{ width: '100%', borderCollapse: 'collapse' }}>
                      <thead>
                        <tr>
                          <th style={{ textAlign: 'left', padding: '8px', borderBottom: '1px solid' }}>訂單號碼</th>
                          <th style={{ textAlign: 'left', padding: '8px', borderBottom: '1px solid' }}>產品型號</th>
                          <th style={{ textAlign: 'left', padding: '8px', borderBottom: '1px solid' }}>出貨日期</th>
                          <th style={{ textAlign: 'left', padding: '8px', borderBottom: '1px solid' }}>出貨區域</th>
                          <th style={{ textAlign: 'left', padding: '8px', borderBottom: '1px solid' }}>送貨地點</th>
                          <th style={{ textAlign: 'right', padding: '8px', borderBottom: '1px solid' }}>出貨數量</th>
                        </tr>
                      </thead>
                      <tbody>
                        {mockOrderDetails.map((order, index) => (
                          <tr key={index}>
                            <td style={{ padding: '8px', borderBottom: '1px solid', borderColor: 'divider' }}>
                              {order.orderId}
                            </td>
                            <td style={{ padding: '8px' }}>{order.product}</td>
                            <td style={{ padding: '8px' }}>{order.shipDate}</td>
                            <td style={{ padding: '8px' }}>{order.region}</td>
                            <td style={{ padding: '8px' }}>{order.location}</td>
                            <td style={{ textAlign: 'right', padding: '8px' }}>
                              {order.quantity.toLocaleString()} 公噸
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </Box>
                  </Box>
                </Box>
              </TabPanel>

              {['week', 'month', 'quarter'].map((period) => (
                <TabPanel key={period} value={period} sx={{ p: 0, height: 'calc(100% - 40px)' }}>
                  <Box sx={{ 
                    display: 'flex',
                    flexDirection: 'column',
                    height: '100%',
                    gap: 2
                  }}>
                    {/* 图表区域 */}
                    <Box sx={{ 
                      flex: 1, 
                      minHeight: 300,
                      p: 2,
                      borderBottom: '1px solid',
                      borderColor: 'divider'
                    }}>
                      <Typography level="h4" component="h3" mb={2}>
                        {getPeriodLabel(period)}銷售趨勢
                      </Typography>
                      <ResponsiveContainer width="100%" height="80%">
                        <LineChart
                          data={generateChartData(period)}
                          margin={{ top: 6, right: 30, left: 20, bottom: 1 }}
                        >
                          <CartesianGrid 
                            strokeDasharray="3 3" 
                            stroke="var(--joy-palette-neutral-700)"
                          />
                          <XAxis 
                            dataKey="date" 
                            tick={{ fill: 'var(--joy-palette-text-secondary)', fontSize: 12, stroke: 'var(--joy-palette-neutral-500)' }}
                          />
                          <YAxis 
                            tick={{ fill: 'var(--joy-palette-text-secondary)', stroke: 'var(--joy-palette-neutral-500)' }}
                          />
                          <Tooltip 
                            contentStyle={{
                              backgroundColor: 'var(--joy-palette-background-surface)',
                              borderColor: 'var(--joy-palette-neutral-700)'
                            }}
                          />
                          <Line 
                            type="monotone" 
                            dataKey="predicted" 
                            stroke={dynamicColors.predicted}
                            strokeWidth={2}
                            name="預測銷售額"
                          />
                          <Line 
                            type="monotone" 
                            dataKey="actual" 
                            stroke={dynamicColors.trend}
                            strokeWidth={2}
                            name="實際銷售額"
                            strokeDasharray="5 5"
                          />
                          <Line 
                            type="monotone" 
                            dataKey="forecast" 
                            stroke={dynamicColors.forecast}
                            strokeWidth={2}
                            name="預測銷售額"
                          />
                        </LineChart>
                      </ResponsiveContainer>
                    </Box>

                    {/* 数据表格区域 */}
                    <Box sx={{ 
                      flex: 1,
                      overflow: 'auto',
                      p: 2
                    }}>
                      <Box component="table" sx={{ width: '100%', borderCollapse: 'collapse' }}>
                        <thead>
                          <tr>
                            <th style={{ textAlign: 'left', padding: '8px', borderBottom: '1px solid' }}>產品型號</th>
                            <th style={{ textAlign: 'right', padding: '8px', borderBottom: '1px solid' }}>預測數據</th>
                            <th style={{ textAlign: 'right', padding: '8px', borderBottom: '1px solid' }}>實際數據</th>
                            <th style={{ textAlign: 'right', padding: '8px', borderBottom: '1px solid' }}>准確率</th>
                            <th style={{ textAlign: 'right', padding: '8px', borderBottom: '1px solid' }}>標準差</th>
                            <th style={{ textAlign: 'right', padding: '8px', borderBottom: '1px solid' }}>差異率</th>
                          </tr>
                        </thead>
                        <tbody>
                          {mockProducts.map((product) => {
                            const data = product.forecasts[period];
                            return (
                              <tr key={product.id}>
                                <td style={{ padding: '8px', borderBottom: '1px solid', borderColor: 'divider' }}>
                                  {product.name}
                                </td>
                                <td style={{ textAlign: 'right', padding: '8px' }}>
                                  ${data.predicted.toLocaleString()}
                                </td>
                                <td style={{ textAlign: 'right', padding: '8px' }}>
                                  ${data.actual.toLocaleString()}
                                </td>
                                <td style={{ textAlign: 'right', padding: '8px', color: data.accuracy >= 0.85 ? 'success.500' : 'danger.500' }}>
                                  {(data.accuracy * 100).toFixed(1)}%
                                </td>
                                <td style={{ textAlign: 'right', padding: '8px' }}>
                                  ±{data.std.toLocaleString()}
                                </td>
                                <td style={{ 
                                  textAlign: 'right', 
                                  padding: '8px',
                                  color: data.actual >= data.predicted ? 'success.500' : 'danger.500'
                                }}>
                                  {((data.actual - data.predicted) / data.predicted * 100).toFixed(1)}%
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </Box>
                    </Box>
                  </Box>
                </TabPanel>
              ))}
            </Tabs>

            {loading && (
              <CircularProgress
                size="lg"
                sx={{
                  position: 'absolute',
                  top: '50%',
                  left: '50%',
                  transform: 'translate(-50%, -50%)'
                }}
              />
            )}
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}
