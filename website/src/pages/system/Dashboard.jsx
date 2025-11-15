import { Grid, Box, Sheet, FormControl, Select, Option, Button } from '@mui/joy';
import CardComp from '../../../components/CardComp';

function Dashboard() {
  return (
    <Box 
      sx={{ 
        height: 'calc(100vh - 88px)', // 减去顶部导航栏高度
        p: 2,
        display: 'flex',
        gap: 2,
        overflow: 'hidden' // 防止出现滚动条
      }}
    >
      {/* 左侧筛选区域 */}
      <Sheet 
        variant="outlined"
        sx={{ 
          width: 240,
          p: 2,
          overflow: 'auto',
          borderRadius: 'sm'
        }}
      >
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
          {/* 年份选择 */}
          <FormControl size="sm">
            <Select defaultValue="2023" placeholder="年份">
              <Option value="2023">2023</Option>
              <Option value="2022">2022</Option>
            </Select>
          </FormControl>

          {/* 月份选择 */}
          <FormControl size="sm">
            <Select defaultValue="all" placeholder="月份">
              <Option value="all">全部</Option>
              {[...Array(12)].map((_, i) => (
                <Option key={i + 1} value={String(i + 1)}>{i + 1}月</Option>
              ))}
            </Select>
          </FormControl>

          {/* 优先级 */}
          <FormControl size="sm">
            <Select defaultValue="all" placeholder="优先级">
              <Option value="all">全部</Option>
              <Option value="high">高</Option>
              <Option value="medium">中</Option>
              <Option value="low">低</Option>
            </Select>
          </FormControl>

          {/* 严重程度 */}
          <FormControl size="sm">
            <Select defaultValue="all" placeholder="严重程度">
              <Option value="all">全部</Option>
              <Option value="critical">严重</Option>
              <Option value="major">重要</Option>
              <Option value="minor">次要</Option>
            </Select>
          </FormControl>

          {/* 工作类型 */}
          <FormControl size="sm">
            <Select defaultValue="all" placeholder="工作类型">
              <Option value="all">全部</Option>
              <Option value="incident">故障</Option>
              <Option value="request">请求</Option>
            </Select>
          </FormControl>

          {/* 请求类别 */}
          <FormControl size="sm">
            <Select defaultValue="all" placeholder="请求类别">
              <Option value="all">全部</Option>
            </Select>
          </FormControl>

          {/* 重置按钮 */}
          <Button variant="solid" color="primary" fullWidth>
            重置筛选
          </Button>
        </Box>
      </Sheet>

      {/* 右侧主要内容区域 */}
      <Box 
        sx={{ 
          flex: 1,
          height: '100%',
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column'
        }}
      >
        {/* 顶部统计卡片 */}
        <Grid container spacing={2} sx={{ mb: 2, flexShrink: 0 }}>
          <Grid xs={3}>
            <CardComp
              title="工单创建"
              width="100%"
              height={100}
              contentText="26,935"
              headerWidth="50%"
              headerHeight={35}
            />
          </Grid>
          <Grid xs={3}>
            <CardComp
              title="工单关闭"
              width="100%"
              height={100}
              contentText="26,860"
              headerWidth="50%"
              headerHeight={35}
            />
          </Grid>
          <Grid xs={3}>
            <CardComp
              title="关闭率"
              width="100%"
              height={100}
              contentText="99.72%"
              headerWidth="50%"
              headerHeight={35}
            />
          </Grid>
          <Grid xs={3}>
            <CardComp
              title="SLA达标"
              width="100%"
              height={100}
              contentText="19,539"
              headerWidth="50%"
              headerHeight={35}
            />
          </Grid>
        </Grid>

        {/* 中部图表卡片 */}
        <Grid container spacing={2} sx={{ mb: 2, flex: '1 0 auto' }}>
          <Grid xs={4}>
            <CardComp
              title="工单优先级"
              width="100%"
              height="100%"
              contentText="优先级分布图表"
              headerWidth="50%"
              headerHeight={35}
            />
          </Grid>
          <Grid xs={4}>
            <CardComp
              title="工单类别"
              width="100%"
              height="100%"
              contentText="类别分布图表"
              headerWidth="50%"
              headerHeight={35}
            />
          </Grid>
          <Grid xs={4}>
            <CardComp
              title="工单严重程度"
              width="100%"
              height="100%"
              contentText="严重程度分布图表"
              headerWidth="50%"
              headerHeight={35}
            />
          </Grid>
        </Grid>

        {/* 底部图表卡片 */}
        <Grid container spacing={2} sx={{ flex: '1 0 auto' }}>
          <Grid xs={8}>
            <CardComp
              title="工单趋势"
              width="100%"
              height="100%"
              contentText="工单趋势图表"
              headerWidth="30%"
              headerHeight={35}
            />
          </Grid>
          <Grid xs={4}>
            <CardComp
              title="满意度评分"
              width="100%"
              height="100%"
              contentText="满意度评分统计"
              headerWidth="50%"
              headerHeight={35}
            />
          </Grid>
        </Grid>
      </Box>
    </Box>
  );
}

export default Dashboard;