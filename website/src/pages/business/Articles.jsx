import React, { useState, useRef, useEffect } from 'react';
import { Grid, Typography, List, ListItem, ListItemButton, Checkbox, Divider, Radio, RadioGroup, Input, FormControl, FormLabel, Button } from '@mui/joy';
import { CssVarsProvider } from '@mui/joy/styles';
import Textarea from '@mui/joy/Textarea';
import MenuIcon from '@mui/icons-material/Menu';
import IconButton from '@mui/joy/IconButton';
import ReactMarkdown from 'react-markdown';
import Select from '@mui/joy/Select';
import Option from '@mui/joy/Option';
import SendIcon from '@mui/icons-material/Send';
import NewsBarLine from './NewsBarLine';
import newsData from '../../data/news.json';
import Table from '@mui/joy/Table';
import { format } from 'date-fns';

const Articles = () => {
  const [isSettingExpanded, setIsSettingExpanded] = useState(true);
  const [isAiAssistExpanded, setIsAiAssistExpanded] = useState(true);
  const [selectedSources, setSelectedSources] = useState([]);
  const [frequency, setFrequency] = useState('daily');
  const [scheduleTime, setScheduleTime] = useState('09:00');
  const [selectedDays, setSelectedDays] = useState([]);
  const [aiModel, setAiModel] = useState('ChatGPT');
  const [editorContent, setEditorContent] = useState('');
  const [aiResponse, setAiResponse] = useState(`
  # AI Assistant Response
  分析結果將在此顯示...
  
  - 熱門話題分析
  - 情感分析
  - 關鍵字統計
  `);
  const [selectedPrompt, setSelectedPrompt] = useState('');
  const [sidebarWidth, setSidebarWidth] = useState(0);
  const mainContentRef = useRef(null);
  const [chartPeriod, setChartPeriod] = useState('monthly');
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(false);

  // 移除 newsSources 相關的 state 和 handlers
  const [carBrands, setCarBrands] = useState('');
  const [carParts, setCarParts] = useState('Window Regular，汽車電動窗升降機');
  const [partBrands, setPartBrands] = useState('');

  const promptOptions = [
    {
      value: '1',
      label: '分析最近的市場趨勢',
    },
    {
      value: '2',
      label: '總結主要競爭對手動態',
    },
    {
      value: '3',
      label: '生成本週新聞摘要報告',
    }
  ];

  const handleToggle = (source) => () => {
    const currentIndex = selectedSources.indexOf(source);
    const newSelected = [...selectedSources];

    if (currentIndex === -1) {
      newSelected.push(source);
    } else {
      newSelected.splice(currentIndex, 1);
    }

    setSelectedSources(newSelected);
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

  // 獲取文章列表
  const fetchArticles = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/ai/news/history');
      const data = await response.json();
      if (data.status === 'success') {
        setArticles(data.data);
      }
    } catch (error) {
      console.error('獲取文章列表失敗:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchArticles();
  }, []);

  return (
    <CssVarsProvider>
      {/* 左側展開按鈕 */}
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
        onClick={() => setIsSettingExpanded(true)}
      >
        <MenuIcon />
      </IconButton>

      {/* 右側展開按鈕 */}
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
        onClick={() => setIsAiAssistExpanded(true)}
      >
        <MenuIcon sx={{ transform: 'rotate(180deg)' }} />
      </IconButton>

      <Grid container spacing={1} sx={{ height: 'calc(100vh - 60px)', p: 0 }} ref={mainContentRef}>
        {/* 左側參數設置區域 */}
        <Grid item sx={{
          transition: 'all 0.3s ease-in-out',
          overflow: 'hidden',
          position: 'relative',
          width: isSettingExpanded ? '20%' : '0',
          minWidth: isSettingExpanded ? '20%' : '0',
          maxWidth: isSettingExpanded ? '20%' : '0',
          flexShrink: 0,
          height: '100%',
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
            {/* 參數設置Header */}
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
              margin: '-12px -12px 8px -12px'
            }}>
              <Typography level="title-md" sx={{ fontWeight: 600 }}>
                關鍵詞設置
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
              {/* 汽車品牌輸入 */}
              <ListItem sx={{ p: 0.5, pt: 1 }}>
                <Typography level="body2" sx={{ fontWeight: 'lg' }}>
                  汽車品牌
                </Typography>
              </ListItem>
              <ListItem sx={{ px: 2, pb: 1.5 }}>
                <Textarea
                  placeholder="請輸入汽車品牌..."
                  value={carBrands}
                  onChange={(e) => setCarBrands(e.target.value)}
                  minRows={3}
                  maxRows={3}
                  sx={{
                    width: '100%',
                    '--Textarea-radius': '6px',
                    '--Textarea-borderWidth': '1px',
                  }}
                />
              </ListItem>

              {/* 汽車零件輸入 */}
              <ListItem sx={{ p: 0.5, pt: 1 }}>
                <Typography level="body2" sx={{ fontWeight: 'lg' }}>
                  汽車零件
                </Typography>
              </ListItem>
              <ListItem sx={{ px: 2, pb: 1.5 }}>
                <Textarea
                  value={carParts}
                  disabled
                  minRows={3}
                  maxRows={3}
                  sx={{ 
                    width: '100%',
                    '--Textarea-radius': '6px',
                    '--Textarea-borderWidth': '1px',
                    cursor: 'not-allowed',
                    backgroundColor: 'background.level2',
                    '&:hover': {
                      backgroundColor: 'background.level2',
                    },
                    '& textarea': {
                      cursor: 'not-allowed',
                    }
                  }}
                />
              </ListItem>

              {/* 零件品牌輸入 */}
              <ListItem sx={{ p: 0.5, pt: 1 }}>
                <Typography level="body2" sx={{ fontWeight: 'lg' }}>
                  零件品牌
                </Typography>
              </ListItem>
              <ListItem sx={{ px: 2, pb: 1.5 }}>
                <Textarea
                  placeholder="請輸入零件品牌..."
                  value={partBrands}
                  onChange={(e) => setPartBrands(e.target.value)}
                  minRows={3}
                  maxRows={3}
                  sx={{
                    width: '100%',
                    '--Textarea-radius': '6px',
                    '--Textarea-borderWidth': '1px',
                  }}
                />
              </ListItem>

              {/* 操作提示 */}
              <ListItem sx={{ p: 0.5 }}>
                <Typography level="body3" sx={{ 
                  color: 'orange',
                  fontSize: '0.75rem',
                  textAlign: 'left',
                  width: '100%',
                  px: 2
                }}>
                  * 可輸入多個品牌，多個品牌之間請以"，"分隔
                </Typography>
              </ListItem>
              <Divider sx={{ my: 1 }}/>

              {/* 收集時間設置 */}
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
                <Radio value="daily" label="每天" />
                <Radio value="weekly" label="每周" />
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

              {/* 排定收集時間 */}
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
                >
                  立即收集
                </Button>
              </ListItem>
              <Divider sx={{ my: 1 }} />

              {/* AI 模型設置 */}
              <ListItem sx={{ p: 0.5, pt: 1 }}>
                <Typography level="body2" sx={{ fontWeight: 'lg' }}>
                  AI 模型選擇
                </Typography>
              </ListItem>
              <RadioGroup
                value={aiModel}
                onChange={(e) => setAiModel(e.target.value)}
                sx={{ gap: 1, px: 2, pb: 1.5 }}
              >
                {['ChatGPT', 'Gemini', 'Claude', 'DeepSeek'].map((model) => (
                  <Radio 
                    key={model}
                    value={model}
                    label={model}
                    size="sm"
                  />
                ))}
              </RadioGroup>
            </List>
          </Typography>
        </Grid>

        {/* 中間區域 */}
        <Grid item sx={{
          transition: 'all 0.3s ease-in-out',
          flex: 1,
          minWidth: 0,
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          gap: 1,
          bgcolor: 'background.surface',
          p: 1,
        }}>
          {/* 上半部分為圖表區域 */}
          <div style={{ 
            flex: 1,
            height: '50%',
            display: 'flex',
            flexDirection: 'column',
            bgcolor: 'background.level1',
            borderRadius: 'md',
            boxShadow: 'sm',
          }}>
            {/* 標題區域 */}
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
            }}>
              <Typography level="title-md" sx={{ fontWeight: 600 }}>
                監測統計圖表
              </Typography>
              <RadioGroup
                orientation="horizontal"
                value={chartPeriod}
                onChange={(e) => setChartPeriod(e.target.value)}
                sx={{
                  gap: 2,
                  '--RadioGroup-gap': '0px',
                  '--Radio-gap': '0px',
                  '--Radio-size': '14px',
                }}
              >
                <Radio
                  value="weekly"
                  label="Weekly"
                  size="sm"
                  variant="soft"
                  sx={{
                    px: 1,
                    fontSize: '0.875rem',
                  }}
                />
                <Radio
                  value="monthly"
                  label="Monthly"
                  size="sm"
                  variant="soft"
                  sx={{
                    px: 1,
                    fontSize: '0.875rem',
                  }}
                />
                <Radio
                  value="quarterly"
                  label="Quarterly"
                  size="sm"
                  variant="soft"
                  sx={{
                    px: 1,
                    fontSize: '0.875rem',
                  }}
                />
              </RadioGroup>
            </div>
            {/* 圖表區域 */}
            <div style={{ flex: 1, padding: '8px' }}>
              <NewsBarLine 
                dataScope="all" 
                timeRange={chartPeriod}
                width="100%" 
                height="100%" 
                data={newsData}
              />
            </div>
          </div>

          {/* 下半部分為文章明細 */}
          <div style={{ 
            flex: 1,
            height: '50%',
            display: 'flex',
            flexDirection: 'column',
            bgcolor: 'background.level1',
            borderRadius: 'md',
            boxShadow: 'sm',
          }}>
            {/* 標題區域 */}
            <div style={{
              display: 'flex',
              alignItems: 'center',
              padding: '2px 16px',
              height: '40px',
              backgroundColor: 'var(--joy-palette-background-level2)',
              borderBottom: '1px solid var(--joy-palette-divider)',
              borderTopLeftRadius: 'var(--joy-radius-md)',
              borderTopRightRadius: 'var(--joy-radius-md)',
            }}>
              <Typography level="title-md" sx={{ fontWeight: 600 }}>
                文章列表
              </Typography>
            </div>
            {/* 內容區域 */}
            <div style={{ 
              flex: 1,
              overflow: 'auto',
              padding: '16px',
            }}>
              <Table
                aria-label="articles table"
                stickyHeader
                stripe="odd"
                hoverRow
                sx={{
                  '--TableCell-headBackground': 'var(--joy-palette-background-level2)',
                  '--Table-headerUnderlineThickness': '1px',
                  '--TableRow-hoverBackground': 'var(--joy-palette-background-level1)',
                  '--TableCell-paddingY': '8px',
                  '--TableCell-paddingX': '8px',
                }}
              >
                <thead>
                  <tr>
                    <th style={{ width: 120 }}>關鍵字</th>
                    <th style={{ width: 80 }}>類型</th>
                    <th style={{ width: 200 }}>來源</th>
                    <th>標題</th>
                    <th style={{ width: 160 }}>文章時間</th>
                  </tr>
                </thead>
                <tbody>
                  {articles.map((article) => (
                    <tr key={article.id}>
                      <td>{article.key_word}</td>
                      <td>
                        {article.type === 'c' ? '汽車品牌' :
                         article.type === 'p' ? '零件' :
                         article.type === 'pb' ? '零件品牌' : article.type}
                      </td>
                      <td>
                        <a 
                          href={article.source}
                          target="_blank"
                          rel="noopener noreferrer"
                          style={{
                            color: 'var(--joy-palette-primary-500)',
                            textDecoration: 'none',
                          }}
                        >
                          {new URL(article.source).hostname}
                        </a>
                      </td>
                      <td>{article.title}</td>
                      <td>{format(new Date(article.articles_time), 'yyyy-MM-dd HH:mm')}</td>
                    </tr>
                  ))}
                </tbody>
              </Table>
            </div>
          </div>
        </Grid>

        {/* 右側 AI 輔助區域 - 直接複製 WebStore 的實現 */}
        <Grid item sx={{
          transition: 'all 0.3s ease-in-out',
          overflow: 'hidden',
          position: 'relative',
          width: isAiAssistExpanded ? '25%' : '0',
          minWidth: isAiAssistExpanded ? '25%' : '0',
          maxWidth: isAiAssistExpanded ? '25%' : '0',
          flexShrink: 0,
          height: '100%',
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
            {/* AI對話區域 */}
            <div style={{ 
              flex: 1,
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
                height: '40px',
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
                <IconButton
                  variant="plain"
                  size="sm"
                  onClick={() => setIsAiAssistExpanded(false)}
                >
                  <MenuIcon />
                </IconButton>
              </div>
              
              {/* AI響應區域 */}
              <div style={{
                flex: 1,
                overflow: 'auto',
                padding: '24px',
                backgroundColor: 'var(--joy-palette-background-surface)'
              }}>
                <ReactMarkdown>
                  {aiResponse}
                </ReactMarkdown>
              </div>
            </div>

            {/* 編輯器區域 */}
            <div style={{
              height: '28%',
              borderTop: '1px solid var(--joy-palette-divider)',
              backgroundColor: 'var(--joy-palette-background-level1)',
              display: 'flex',
              flexDirection: 'column'
            }}>
              {/* 按鈕組 */}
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
                  分析市場趨勢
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
                  生成摘要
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
              
              {/* Textarea區域 */}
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
                      px: 2,
                      fontSize: '14px',
                      lineHeight: 1.5,
                    }
                  }}
                />
              </div>
              
              {/* Select和發送按鈕區域 */}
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

      {/* 監聽 Sidebar 寬度變化 */}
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

export default Articles;
