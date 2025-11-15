import React, { useState, useRef } from 'react';
import { Grid, Typography, List, ListItem, ListItemButton, Checkbox, Divider, Radio, RadioGroup, Input, FormControl, FormLabel, Button, Table, Sheet } from '@mui/joy';
import { CssVarsProvider } from '@mui/joy/styles';
import Textarea from '@mui/joy/Textarea';
import MenuIcon from '@mui/icons-material/Menu';
import IconButton from '@mui/joy/IconButton';
import ReactMarkdown from 'react-markdown';
import rehypeRaw from 'rehype-raw';
import remarkGfm from 'remark-gfm';
import DraggableWindow from '../component/DraggableWindow';
import Select from '@mui/joy/Select';
import Option from '@mui/joy/Option';
import SendIcon from '@mui/icons-material/Send';

// 导入所有图片
const productImages = Object.values(import.meta.glob('/src/assets/SamplePic/*', {
  eager: true,
  query: '?url',
  import: 'default'
}));

// 模拟数据生成函数
const generateMockSalesData = () => {
  const brands = [
    'A-Premium', 'GM', 'TRQ', 'ACDelco', 'Motorcraft', 'TYC', 'Toyota', 
    'Parts Player', 'Dorman', 'AUTOPA', 'URO Parts', 'Cardone', 'Beck Arnley',
    'Mevotech', 'Genuine Honda', 'Mopar', 'Volkswagen', 'Mercedes-Benz', 'BMW'
  ];
  
  const sources = ['Amazon.com', 'eBay Motors', 'AutoZone', 'RockAuto', 'NAPA Online'];
  const currencies = [
    { symbol: 'USD', rate: 1 },
    { symbol: 'NTD', rate: 31.5 },
    { symbol: 'RMB', rate: 7.2 },
    { symbol: 'JPY', rate: 150 }
  ];
  
  return Array.from({ length: 60 }, (_, index) => ({
    id: index + 1,
    brand: brands[Math.floor(Math.random() * brands.length)],
    monthlySales: Math.floor(Math.random() * 10000) + 100,
    price: {
      value: (Math.random() * 200 + 50),  // 基础价格（USD）
      ...currencies[Math.floor(Math.random() * currencies.length)]  // 随机选择货币
    },
    period: `${Math.floor(Math.random() * 3) + 1} 個月`,
    source: sources[Math.floor(Math.random() * sources.length)],
    notes: Math.random() > 0.7 ? '價格波動較大' : Math.random() > 0.5 ? '銷量穩定上升' : ''
  }));
};

const WebStore = () => {
  const [isSettingExpanded, setIsSettingExpanded] = useState(true);
  const [isAiAssistExpanded, setIsAiAssistExpanded] = useState(true);
  const [selectedPlatforms, setSelectedPlatforms] = useState([]);
  const [frequency, setFrequency] = useState('daily');
  const [scheduleTime, setScheduleTime] = useState('09:00');
  const [selectedDays, setSelectedDays] = useState([]);
  const [selectedBrands, setSelectedBrands] = useState([]);
  const [aiModel, setAiModel] = useState('ChatGPT');
  const [editorContent, setEditorContent] = useState('');
  const [aiResponse, setAiResponse] = useState(`
  # AI Assistant Response
  Here's an example of what I can display:
  
  - Markdown formatting
  - Code blocks
  - Tables
  - Images
  
  \`\`\`javascript
  console.log('Hello from AI!');
  \`\`\`
  `);
  const [salesData] = useState(generateMockSalesData());
  const [sortConfig, setSortConfig] = useState({
    key: null,
    direction: 'asc'
  });
  const [selectedImage, setSelectedImage] = useState(null);
  const [selectedPrompt, setSelectedPrompt] = useState('');
  const [sidebarWidth, setSidebarWidth] = useState(0);
  const mainContentRef = useRef(null);
  
  const promptOptions = [
    {
      value: '1',
      label: '請幫我找出熱銷的產品',
    },
    {
      value: '2',
      label: '最近那個商品價格最高',
    },
    {
      value: '3',
      label: '請幫我產生一個排名前10的產品、價格、銷量的表格',
    }
  ];

  const handleToggle = (platform) => () => {
    const currentIndex = selectedPlatforms.indexOf(platform);
    const newSelected = [...selectedPlatforms];

    if (currentIndex === -1) {
      newSelected.push(platform);
    } else {
      newSelected.splice(currentIndex, 1);
    }

    setSelectedPlatforms(newSelected);
  };

  const handleDayToggle = (day) => () => {
    const currentIndex = selectedDays.indexOf(day);
    const newSelected = [...selectedDays];

    if (currentIndex === -1) {
      newSelected.push(day);
    } else {
      newSelected.splice(currentIndex, 1);
    }
    setSelectedDays(newSelected);
  };

  const handleBrandToggle = (brand) => () => {
    const currentIndex = selectedBrands.indexOf(brand);
    const newSelected = [...selectedBrands];

    if (currentIndex === -1) {
      newSelected.push(brand);
    } else {
      newSelected.splice(currentIndex, 1);
    }
    setSelectedBrands(newSelected);
  };

  // 平台配置数据
  const platforms = [
    { 
      name: 'Amazon.com',
      url: 'https://www.amazon.com/s?k=Window%2BRegulator&rh=n%3A2425148011'
    },
    {
      name: 'eBay Motors',
      url: 'https://www.ebay.com/sch/i.html?_nkw=Window+Regulator&_sacat=0&_from=R40&_trksid=p4439441.m570.l1313'
    },
    {
      name: 'AutoZone',
      url: 'https://www.autozone.com/searchresult?searchText=Window%2BRegulato'
    }
  ];

  // 生成模擬時間數據
  const generateMockTime = () => {
    const randomDay = Math.floor(Math.random() * 30) + 1;
    const randomHour = Math.floor(Math.random() * 24).toString().padStart(2, '0');
    const randomMinute = Math.floor(Math.random() * 60).toString().padStart(2, '0');
    return `${randomDay.toString().padStart(2, '0')} ${randomHour}:${randomMinute}`;
  };

  // 排序处理函数
  const handleSort = (key) => {
    let direction = 'asc';
    if (sortConfig.key === key && sortConfig.direction === 'asc') {
      direction = 'desc';
    }
    setSortConfig({ key, direction });
  };

  // 获取排序后的数据
  const getSortedData = () => {
    if (!sortConfig.key) return salesData;
    
    return [...salesData].sort((a, b) => {
      if (sortConfig.key === 'price') {
        const priceA = a.price.value * (a.price.symbol === 'USD' ? 1 : 1);
        const priceB = b.price.value * (b.price.symbol === 'USD' ? 1 : 1);
        return sortConfig.direction === 'asc' ? priceA - priceB : priceB - priceA;
      }
      if (sortConfig.key === 'monthlySales') {
        return sortConfig.direction === 'asc' ? 
          a.monthlySales - b.monthlySales : 
          b.monthlySales - a.monthlySales;
      }
      if (a[sortConfig.key] < b[sortConfig.key]) {
        return sortConfig.direction === 'asc' ? -1 : 1;
      }
      if (a[sortConfig.key] > b[sortConfig.key]) {
        return sortConfig.direction === 'asc' ? 1 : -1;
      }
      return 0;
    });
  };

  return (
    <CssVarsProvider>
      {/* 参数设置展开按钮 */}
      <IconButton
        variant="soft"
        color="primary"
        size="md"
        sx={{
          position: 'fixed',
          left: isSettingExpanded ? -100 : `calc(${sidebarWidth}px )`,
          top: 60,
          zIndex: 1100,
          transition: 'all 0.1s ease-in-out',
          opacity: isSettingExpanded ? 0 : 1,
          boxShadow: 'md',
          bgcolor: 'background.surface',
          width: '24px',
          minWidth: '24px',
          height: '32px',
          borderRadius: '0 8px 8px 0',
          '&:hover': { 
            bgcolor: 'primary.softHover',
            transform: 'translateX(-2px)'
          }
        }}
        onClick={(e) => {
          e.stopPropagation();
          setIsSettingExpanded(true);
        }}
      >
        <MenuIcon />
      </IconButton>

      {/* AI辅助区展开按钮 */}
      <IconButton
        variant="soft"
        color="primary"
        size="md"
        sx={{
          position: 'fixed',
          right: isAiAssistExpanded ? -100 : 0,
          top: 60,
          zIndex: 1100,
          transition: 'all 0.1s ease-in-out',
          opacity: isAiAssistExpanded ? 0 : 1,
          boxShadow: 'md',
          bgcolor: 'background.surface',
          width: '24px',
          minWidth: '24px',
          height: '32px',
          borderRadius: '8px 0 0 8px',
          '&:hover': { 
            bgcolor: 'primary.softHover',
            transform: 'translateX(2px)'
          }
        }}
        onClick={(e) => {
          e.stopPropagation();
          setIsAiAssistExpanded(true);
        }}
      >
        <MenuIcon sx={{ transform: 'rotate(180deg)' }} />
      </IconButton>

      <Grid container spacing={1} sx={{ 
        height: 'calc(100vh - 60px)',  // 減去頂部導航欄高度
        p: 0 
      }} ref={mainContentRef}>
        {/* 左侧参数设置区域 */}
        <Grid item sx={{
          transition: 'all 0.3s ease-in-out',
          overflow: 'hidden',
          position: 'relative',
          width: isSettingExpanded ? '20%' : '0',
          minWidth: isSettingExpanded ? '20%' : '0',
          maxWidth: isSettingExpanded ? '20%' : '0',
          flexShrink: 0,
          height: '100%',  // 繼承父容器高度
          visibility: isSettingExpanded ? 'visible' : 'hidden'
        }}>
          <Typography level="h5" component="div" sx={{ 
            bgcolor: 'background.level1',
            p: 1.5,
            borderRadius: 'sm',
            height: '100%',
            boxShadow: 'sm',
            position: 'relative',
            display: 'flex',
            flexDirection: 'column'
          }}>
            {/* 参数设置Header */}
            <div style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              padding: '2px 16px',
              height: '40px',
              backgroundColor: 'var(--joy-palette-background-level2)',
              borderBottom: '1px solid var(--joy-palette-divider)',
              borderTopLeftRadius: 'var(--joy-radius-md)',
              borderTopRightRadius: 'var(--joy-radius-md)',
              margin: '-12px -12px 8px -12px'  // 抵消父元素的padding
            }}>
              <Typography level="title-md" sx={{ fontWeight: 600 }}>
                參數設置
              </Typography>
              <IconButton
                variant="plain"
                size="sm"
                onClick={() => setIsSettingExpanded(false)}
              >
                <MenuIcon />
              </IconButton>
            </div>
            <List sx={{ '--List-item-paddingY': '8px' }}>
              {/* 列表表頭 */}
              <ListItem sx={{ 
                p: 0.5, 
                borderBottom: '1px solid',
                borderColor: 'neutral.outlinedBorder'
              }}>
                <Grid container spacing={1} sx={{ width: '100%' }}>
                  <Grid xs sx={{ 
                    pl: 1.5,
                    color: 'text.secondary',
                    fontSize: '0.875rem'
                  }}>
                    網站商城
                  </Grid>
                  <Grid xs={4} sx={{
                    color: 'text.secondary',
                    fontSize: '0.875rem'
                  }}>
                    最新收集時間
                  </Grid>
                </Grid>
              </ListItem>

              {platforms.map((platform) => (
                <ListItem key={platform.name} sx={{ p: 0.5 }}>
                  <ListItemButton
                    onContextMenu={(e) => {
                      e.preventDefault();
                      window.open(platform.url, '_blank', 'noopener,noreferrer');
                    }}
                    sx={{
                      borderRadius: 'sm',
                      '&:hover': { bgcolor: 'background.level2' }
                    }}
                  >
                    <Grid container spacing={1} sx={{ width: '100%', alignItems: 'center' }}>
                      <Grid xs>
                        <Checkbox
                          checked={selectedPlatforms.indexOf(platform.name) !== -1}
                          onChange={handleToggle(platform.name)}
                          onClick={(e) => e.stopPropagation()}
                          variant="outlined"
                          sx={{ mr: 1.5 }}
                        />
                        <Typography level="body2">{platform.name}</Typography>
                      </Grid>
                      <Grid xs={4}>
                        <Typography level="body3" sx={{ color: 'text.tertiary' }}>
                          {generateMockTime()}
                        </Typography>
                      </Grid>
                    </Grid>
                  </ListItemButton>
                </ListItem>
              ))}

              {/* 操作提示 */}
              <ListItem sx={{ p: 0.5 }}>
                <Typography level="body3" sx={{ 
                  color: 'orange',
                  fontSize: '0.75rem',
                  textAlign: 'left',
                  width: '100%'
                }}>
                  * 點擊滑鼠右鍵，可瀏覽網頁
                </Typography>
              </ListItem>
              <Divider sx={{ 
                my: 1, 
                '&::before, &::after': {
                  bgcolor: 'neutral.outlinedBorder'
                }
              }}/>

              {/* 特色品牌 */}
              <ListItem sx={{ 
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'stretch',
                p: 0,
                pt: 1
              }}>
                <div style={{ padding: '4px 8px' }}>
                  <Typography level="body2" sx={{ fontWeight: 'lg' }}>
                    特色品牌
                  </Typography>
                </div>
                <Grid container spacing={1} sx={{ 
                  px: 2, 
                  pb: 1,
                  flexWrap: 'wrap'
                }}>
                  {['A-Premium', 'GM', 'TRQ', 'ACDelco', 'Motorcraft', 'TYC', 'Toyota', 'Parts Player'].map((brand) => (
                    <Grid 
                      key={brand} 
                      xs={6} // 改为每行显示2个（2x4布局）
                      sx={{ 
                        display: 'flex',
                        alignItems: 'center',
                        py: 0.5,
                        minWidth: 120
                      }}
                    >
                      <Checkbox
                        size="sm"
                        label={brand}
                        checked={selectedBrands.includes(brand)}
                        onChange={handleBrandToggle(brand)}
                        sx={{
                          '--Checkbox-gap': '8px',
                          '--Checkbox-size': '20px',
                          width: '100%'
                        }}
                      />
                    </Grid>
                  ))}
                </Grid>
                <Divider sx={{ mt: 1, mb: 2 }} />
              </ListItem>

              {/* 收集时间设置 */}
              <ListItem sx={{ p: 0.5, pt: 1 }}>
                <Typography level="body2" sx={{ fontWeight: 'lg' }}>
                  收集時間頻率
                </Typography>
              </ListItem>
              <RadioGroup
                value={frequency}
                onChange={(e) => setFrequency(e.target.value)}
                sx={{ gap: 1, px: 2, pb: 1.5 }}
              >
                <Radio 
                  value="daily" 
                  label={
                    <div>
                      每天
                      <Typography 
                        level="body3" 
                        sx={{ 
                          color: 'orange',
                          fontSize: '0.75rem',
                          mt: 0.5,
                          ml:3
                        }}
                      >
                        * 請注意，收集時間太頻繁，可能會被封鎖
                      </Typography>
                    </div>
                  }
                />
                <Radio 
                  value="weekly" 
                  label="每周"
                >
                </Radio>
              </RadioGroup>
              {frequency === 'weekly' && (
                <Grid container spacing={1} sx={{ px: 2, py: 1 }}>
                  {['日', '一', '二', '三', '四', '五', '六'].map((day, index) => (
                    <Grid key={day} xs={4} sx={{ 
                      display: 'flex',
                      alignItems: 'center',
                      py: 0.5 
                    }}>
                      <Checkbox
                        size="sm"
                        label={`周${day}`}
                        checked={selectedDays.includes(index)}
                        onChange={handleDayToggle(index)}
                        variant="outlined"
                        sx={{
                          '--Checkbox-gap': '4px',
                          '--Checkbox-size': '20px'
                        }}
                      />
                    </Grid>
                  ))}
                </Grid>
              )}

              {/* 排定收集时间 */}
              <ListItem sx={{ p: 0.5, pt: 1 }}>
                <Typography level="body2" sx={{ fontWeight: 'lg' }}>
                  排定收集時間
                </Typography>
              </ListItem>
              <ListItem sx={{ px: 2, pb: 1.5 }}>
                <Input
                  type="time"
                  value={scheduleTime}
                  onChange={(e) => setScheduleTime(e.target.value)}
                  sx={{ width: 120 }}
                />
                <Button 
                  variant="solid" 
                  color="primary"
                  sx={{ 
                    ml: 8,
                    px: 2,
                    fontWeight: 'md',
                    '&:hover': { boxShadow: 'sm' }
                  }}
                  onClick={() => console.log('立即收集触发')}
                >
                  立即收集
                </Button>
              </ListItem>
              <Divider sx={{ my: 1 }} />

              {/* AI 模型设置 */}
              <ListItem sx={{ p: 0.5, pt: 1 }}>
                <Typography level="body2" sx={{ fontWeight: 'lg' }}>
                  AI 模型選擇
                </Typography>
              </ListItem>
              <Grid container spacing={1} sx={{ px: 2, py: 1 }}>
                {['ChatGPT', 'Gemini', 'Claude', 'DeepSeek'].map((model) => (
                  <Grid key={model} xs={6} sx={{ 
                    display: 'flex',
                    alignItems: 'center',
                    py: 0.5
                  }}>
                    <Radio 
                      value={model}
                      label={model}
                      checked={aiModel === model}
                      onChange={() => setAiModel(model)}
                      size="sm"
                      sx={{
                        '--Radio-gap': '8px',
                        width: '100%'
                      }}
                    />
                  </Grid>
                ))}
              </Grid>
              {/* API Key 提示 */}
              <ListItem sx={{ p: 0.5, pt: 0 }}>
                <Typography level="body3" sx={{ 
                  color: 'orange',
                  fontSize: '0.75rem',
                  textAlign: 'left',
                  width: '100%'
                }}>
                  * AI 模型請註冊設置API key
                </Typography>
              </ListItem>
              <Divider sx={{ my: 1 }} />
            </List>
          </Typography>
        </Grid>

        {/* 中间数据展示区域 */}
        <Grid item sx={{
          transition: 'all 0.3s ease-in-out',
          flex: 1,
          minWidth: 0,
          height: '100%',  // 繼承父容器高度
          overflow: 'hidden'
        }}>
          <div style={{ 
            display: 'flex',
            flexDirection: 'column',
            height: '100%',
            bgcolor: 'background.level1',
            borderRadius: 'md',
            boxShadow: 'md',
            overflow: 'hidden'
          }}>
            {/* 上方数据列表区域 */}
            <div style={{
              display: 'flex',
              flexDirection: 'column',
              height: 'calc(100% - 250px)',  // 减去下方区域高度
              overflow: 'hidden'
            }}>
              {/* 标题区域 */}
              <div style={{
                display: 'flex',
                alignItems: 'center',
                padding: '2px 16px',
                height: '40px',
                backgroundColor: 'var(--joy-palette-background-level2)',
                borderBottom: '1px solid var(--joy-palette-divider)',
                borderTopLeftRadius: 'var(--joy-radius-md)',
                borderTopRightRadius: 'var(--joy-radius-md)'
              }}>
                <Typography level="title-md" sx={{ fontWeight: 600 }}>
                  數據收集列表
                </Typography>
              </div>

              {/* 表格区域 */}
              <div style={{
                flex: 1,
                height: 'calc(100% - 40px)',
                overflow: 'auto'
              }}>
                <Sheet
                  variant="outlined"
                  sx={{
                    width: '100%',
                    borderRadius: 'md',
                    overflow: 'auto',
                    backgroundColor: 'var(--joy-palette-background-level1)',
                    '& tr > *:first-child': { pl: 2 },
                    '& tr > *:last-child': { pr: 2 },
                    height: '100%',  // 确保Sheet占满容器高度
                    display: 'flex',
                    flexDirection: 'column'
                  }}
                >
                  <Table
                    stickyHeader
                    hoverRow
                    sx={{
                      '--TableCell-headBackground': 'var(--joy-palette-background-level2)',
                      '--Table-headerUnderlineThickness': '1px',
                      '--TableRow-hoverBackground': 'var(--joy-palette-background-level2)',
                      '--TableCell-paddingY': '8px',
                      // 固定表头样式
                      '& thead': {
                        position: 'sticky',
                        top: 0,
                        zIndex: 1,
                        backgroundColor: 'var(--TableCell-headBackground)'
                      },
                      // 表格内容区域样式
                      '& tbody': {
                        position: 'relative',
                        overflow: 'auto'
                      },
                      // 确保最后一列右对齐
                      '& th:last-child, & td:last-child': {
                        textAlign: 'right',
                        pr: 2
                      }
                    }}
                  >
                    <thead>
                      <tr>
                        <th style={{ width: 60 }}>序號</th>
                        <th 
                          style={{ 
                            width: 120,
                            cursor: 'pointer',
                            userSelect: 'none'
                          }}
                          onClick={() => handleSort('brand')}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '2px' }}>
                            品牌名稱
                            {sortConfig.key === 'brand' && (
                              <Typography level="body3" sx={{ color: 'primary.main' }}>
                                {sortConfig.direction === 'asc' ? '↑' : '↓'}
                              </Typography>
                            )}
                          </div>
                        </th>
                        <th 
                          style={{ 
                            width: 80,
                            cursor: 'pointer',
                            userSelect: 'none'
                          }}
                          onClick={() => handleSort('monthlySales')}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                            月銷售量
                            {sortConfig.key === 'monthlySales' && (
                              <Typography level="body3" sx={{ color: 'primary.main' }}>
                                {sortConfig.direction === 'asc' ? '↑' : '↓'}
                              </Typography>
                            )}
                          </div>
                        </th>
                        <th 
                          style={{ 
                            width: 100,
                            cursor: 'pointer',
                            userSelect: 'none'
                          }}
                          onClick={() => handleSort('price')}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                            參考售價
                            {sortConfig.key === 'price' && (
                              <Typography level="body3" sx={{ color: 'primary.main' }}>
                                {sortConfig.direction === 'asc' ? '↑' : '↓'}
                              </Typography>
                            )}
                          </div>
                        </th>
                        <th style={{ width: 100 }}>週期</th>
                        <th 
                          style={{ 
                            width: 100,
                            cursor: 'pointer',
                            userSelect: 'none'
                          }}
                          onClick={() => handleSort('source')}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                            資料來源
                            {sortConfig.key === 'source' && (
                              <Typography level="body3" sx={{ color: 'primary.main' }}>
                                {sortConfig.direction === 'asc' ? '↑' : '↓'}
                              </Typography>
                            )}
                          </div>
                        </th>
                        <th>備註</th>
                      </tr>
                    </thead>
                    <tbody>
                      {getSortedData().map((row) => (
                        <tr key={row.id}>
                          <td>{row.id}</td>
                          <td>{row.brand}</td>
                          <td style={{ textAlign: 'right' }}>
                            {row.monthlySales.toLocaleString()}
                          </td>
                          <td style={{ textAlign: 'right' }}>
                            {row.price.symbol} {row.price.value.toFixed(2)}
                          </td>
                          <td style={{ textAlign: 'center' }}>{row.period}</td>
                          <td>{row.source}</td>
                          <td>
                            <Typography level="body2" color={
                              row.notes.includes('價格波動') ? 'warning' :
                              row.notes.includes('上升') ? 'success' : 'neutral'
                            }>
                              {row.notes}
                            </Typography>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </Table>
                </Sheet>
              </div>
            </div>

            {/* 下方区域 */}
            <div style={{
              height: '30%',  // 改為百分比
              borderTop: '1px solid var(--joy-palette-divider)',
              backgroundColor: 'var(--joy-palette-background-level1)',
              display: 'flex',
              flexDirection: 'column'
            }}>
              {/* 下方区域标题 */}
              <div style={{
                display: 'flex',
                alignItems: 'center',
                padding: '2px 16px',
                height: '40px',
                backgroundColor: 'var(--joy-palette-background-level2)',
                borderBottom: '1px solid var(--joy-palette-divider)'
              }}>
                <Typography level="title-md" sx={{ fontWeight: 600 }}>
                  產品參考圖片
                </Typography>
              </div>
              
              {/* 下方区域内容 */}
              <div style={{
                flex: 1,
                overflow: 'auto',
                padding: '8px'
              }}>
                <div style={{
                  display: 'flex',
                  gap: '16px',
                  padding: '16px',
                  overflowX: 'auto',
                  overflowY: 'hidden',
                  whiteSpace: 'nowrap',
                  scrollBehavior: 'smooth',
                  '&::-webkit-scrollbar': {
                    height: '8px',
                  },
                  '&::-webkit-scrollbar-track': {
                    background: 'var(--joy-palette-background-level1)',
                  },
                  '&::-webkit-scrollbar-thumb': {
                    background: 'var(--joy-palette-neutral-400)',
                    borderRadius: '4px',
                  },
                  '&::-webkit-scrollbar-thumb:hover': {
                    background: 'var(--joy-palette-neutral-500)',
                  }
                }}>
                  {productImages.map((image, index) => (
                    <div
                      key={index}
                      style={{
                        flex: '0 0 auto',
                        position: 'relative',
                        width: '200px',
                        height: '160px',
                        borderRadius: '8px',
                        overflow: 'hidden',
                        boxShadow: 'var(--joy-shadow-sm)',
                        transition: 'transform 0.2s',
                        cursor: 'pointer',
                      }}
                      onMouseOver={(e) => {
                        e.currentTarget.style.transform = 'scale(1.02)';
                      }}
                      onMouseOut={(e) => {
                        e.currentTarget.style.transform = 'scale(1)';
                      }}
                    >
                      <img
                        src={image}
                        alt={`Product ${index + 1}`}
                        style={{
                          width: '100%',
                          height: '100%',
                          objectFit: 'cover',
                        }}
                        onClick={() => {
                          setSelectedImage(image);
                        }}
                      />
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </Grid>

        {/* 右侧AI辅助区域 */}
        <Grid item sx={{
          transition: 'all 0.3s ease-in-out',
          overflow: 'hidden',
          position: 'relative',
          width: isAiAssistExpanded ? '25%' : '0',
          minWidth: isAiAssistExpanded ? '25%' : '0',
          maxWidth: isAiAssistExpanded ? '25%' : '0',
          flexShrink: 0,
          height: '100%',  // 繼承父容器高度
          visibility: isAiAssistExpanded ? 'visible' : 'hidden'
        }}>
          <div style={{ 
            height: '100%',
            display: 'flex',
            flexDirection: 'column',
            backgroundColor: 'var(--joy-palette-background-level1)',
            borderRadius: 'md',
            boxShadow: 'md',
          }}>
            {/* AI对话区域 */}
            <div style={{ 
              flex: 1,  // 使用 flex 自動計算高度
              overflow: 'hidden', 
              display: 'flex', 
              flexDirection: 'column' 
            }}>
              {/* AI Header */}
              <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '2px 16px',
                height: '40px',  // Header固定高度
                backgroundColor: 'var(--joy-palette-background-level2)',
                borderBottom: '1px solid var(--joy-palette-divider)',
                borderTopLeftRadius: 'var(--joy-radius-md)',
                borderTopRightRadius: 'var(--joy-radius-md)'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Typography level="title-md" sx={{ fontWeight: 600 }}>
                    AI 互動區
                  </Typography>
                  <Typography level="body-sm" sx={{ color: 'text.secondary' }}>
                    {aiModel}
                  </Typography>
                </div>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <IconButton
                    variant="plain"
                    size="sm"
                    onClick={() => setIsAiAssistExpanded(false)}
                  >
                    <MenuIcon />
                  </IconButton>
                </div>
              </div>
              
              {/* AI响应区域 */}
              <div style={{
                flex: 1,  // 填充剩余空间
                overflow: 'auto',
                padding: '24px',
                backgroundColor: 'var(--joy-palette-background-surface)'
              }}>
                <ReactMarkdown>
                  {aiResponse}
                </ReactMarkdown>
              </div>
            </div>

            {/* 编辑器区域 */}
            <div style={{
              height: '35%',  // 改為百分比
              borderTop: '1px solid var(--joy-palette-divider)',
              backgroundColor: 'var(--joy-palette-background-level1)',
              display: 'flex',
              flexDirection: 'column'
            }}>
              {/* 按钮组 - 32px */}
              <div style={{ 
                display: 'flex',
                gap: '2px',
                padding: '4px 16px',
                height: '32px',
                flexShrink: 0,
                borderBottom: '1px solid var(--joy-palette-divider)',
                backgroundColor: 'var(--joy-palette-background-level1)'
              }}>
                <Button 
                  variant="soft" 
                  size="sm"
                  sx={{ 
                    fontSize: '0.75rem',
                    py: '2px',
                    minHeight: '24px'
                  }}
                >
                  列出產品波動大
                </Button>
                <Button 
                  variant="soft" 
                  size="sm"
                  sx={{ 
                    fontSize: '0.75rem',
                    py: '2px',
                    minHeight: '24px'
                  }}
                >
                  熱銷產品
                </Button>
                <Button 
                  variant="soft" 
                  size="sm"
                  sx={{ 
                    fontSize: '0.75rem',
                    py: '2px',
                    minHeight: '24px'
                  }}
                >
                  新對話
                </Button>
              </div>
              
              {/* Textarea区域 - 170px */}
              <div style={{ 
                height: '170px',
                flexShrink: 0
              }}>
                <Textarea
                  placeholder="請輸入您的指示..."
                  value={editorContent}
                  onChange={(e) => setEditorContent(e.target.value)}
                  minRows={6}
                  maxRows={6}
                  sx={{
                    flex: 1,
                    height: '100%',
                    border: 'none',
                    borderRadius: 0,
                    backgroundColor: 'background.level1',
                    '--Textarea-focusedHighlight': 'none',
                    '&:hover': {
                      backgroundColor: 'background.level2',
                    },
                    '& textarea': {
                      p: 1,
                      px: 2,  // 增加左右内边距
                      fontSize: '14px',
                      lineHeight: 1.5,
                    },
                    '& textarea::placeholder': {
                      color: 'text.tertiary',
                      opacity: 0.8,
                    }
                  }}
                />
              </div>
              
              {/* Select和发送按钮区域 - 48px */}
              <div style={{
                display: 'flex',
                gap: '2px',
                padding: '2px 4px',
                height: '48px',
                flexShrink: 0,
                borderTop: '1px solid var(--joy-palette-divider)'
              }}>
                <Select
                  size="sm"
                  placeholder="選擇常用提示"
                  value={selectedPrompt}
                  onChange={(e, newValue) => {
                    setSelectedPrompt(newValue);
                    const selectedOption = promptOptions.find(opt => opt.value === newValue);
                    if (selectedOption) {
                      setEditorContent(selectedOption.label);
                    }
                  }}
                  sx={{ flex: 1 }}
                >
                  {promptOptions.map((option) => (
                    <Option key={option.value} value={option.value}>
                      {option.label}
                    </Option>
                  ))}
                </Select>
                <IconButton
                  size="sm"
                  variant="solid"
                  color="primary"
                  sx={{ width: '40px' }}
                >
                  <SendIcon />
                </IconButton>
              </div>
            </div>
          </div>
        </Grid>
      </Grid>

      {/* 图片预览窗口 */}
      {selectedImage && (
        <DraggableWindow
          title="產品圖片預覽"
          defaultPosition={{ x: 100, y: 100 }}
          defaultSize={{ width: '600px', height: '500px' }}
          onClose={() => setSelectedImage(null)}
          zIndex={2000}
        >
          <div style={{
            width: '100%',
            height: '100%',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '16px'
          }}>
            <img
              src={selectedImage}
              alt="Product preview"
              style={{
                maxWidth: '100%',
                maxHeight: '100%',
                objectFit: 'contain',
                borderRadius: '4px'
              }}
            />
          </div>
        </DraggableWindow>
      )}

      {/* 添加一个 effect 来监听 Sidebar 宽度变化 */}
      <div
        style={{ 
          position: 'fixed', 
          left: 0, 
          top: 0, 
          width: '1px', 
          height: '1px',
          opacity: 0,
          pointerEvents: 'none'
        }}
        ref={(el) => {
          if (el) {
            const observer = new ResizeObserver((entries) => {
              const rect = mainContentRef.current?.getBoundingClientRect();
              if (rect) {
                setSidebarWidth(rect.left);
              }
            });
            observer.observe(document.body);
            return () => observer.disconnect();
          }
        }}
      />
    </CssVarsProvider>
  );
};

export default WebStore;
