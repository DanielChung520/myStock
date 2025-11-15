import React, { useState, useEffect } from 'react';
import {
  Card,
  Box,
  Grid,
  Stack,
  Typography,
  Select,
  Option,
  Input,
  Button,
  Divider,
  Sheet,
  Chip,
  Switch,
  Modal,
  ModalDialog,
  ModalClose,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemContent,
  ListItemButton,
  CircularProgress,
  Alert,
  FormControl,
  FormLabel,
  FormHelperText,
  Table,
  LinearProgress,
  Tabs,
  TabList,
  Tab,
  TabPanel,
  Textarea,
  Radio
} from '@mui/joy';
import Avatar from '@mui/joy/Avatar';
import ListItemDecorator from '@mui/joy/ListItemDecorator';
import IconButton from '@mui/joy/IconButton';
import Menu from '@mui/joy/Menu';
import MenuItem from '@mui/joy/MenuItem';
import MenuButton from '@mui/joy/MenuButton';
import Dropdown from '@mui/joy/Dropdown';
import Apps from '@mui/icons-material/Apps';
import SendIcon from '@mui/icons-material/Send';
import SettingsIcon from '@mui/icons-material/Settings';

const FeatureAnalysis = () => {
  // 狀態管理
  const [maSettings, setMaSettings] = useState([
    { period: 8, enabled: true },
    { period: 13, enabled: true },
    { period: 31, enabled: true }
  ]);

  const [mvSettings, setMvSettings] = useState([
    { period: 5, enabled: true },
    { period: 13, enabled: true },
    { period: 21, enabled: true }
  ]);

  const [includeSlope, setIncludeSlope] = useState({
    ma: true,
    mv: true
  });
  
  const [selectedFeatures, setSelectedFeatures] = useState({
    kdj: true,
    macd: true
  });

  // 修改過濾器狀態
  const [filters, setFilters] = useState({
    industry: '',
    stock: '',
    analysisDays: 365  // 預設分析365天
  });

  // 新增產業列表狀態
  const [industries, setIndustries] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [analysisResults, setAnalysisResults] = useState(null);
  const [savedAnalyses, setSavedAnalyses] = useState([]);
  const [saveModalOpen, setSaveModalOpen] = useState(false);
  const [saveForm, setSaveForm] = useState({
    name: '',
    version: '1.0',
    description: ''
  });

  // 在 return 語句前添加新的狀態
  const [selectedVersion, setSelectedVersion] = useState(null);
  const [chatMessages, setChatMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');

  // 在狀態定義部分修改默認標籤頁
  const [activeTab, setActiveTab] = useState(0); // 默認為 AI 討論

  // 在狀態定義部分添加新的狀態
  const [selectedLLM, setSelectedLLM] = useState('openai');

  // 在狀態定義部分添加新的狀態
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [settings, setSettings] = useState({
    openai: {
      model: 'gpt-3.5-turbo',
      apiKey: ''
    },
    grok: {
      model: 'grok-1',
      apiKey: ''
    },
    deepseek: {
      model: 'deepseek-chat',
      apiKey: ''
    },
    gemini: {
      model: 'gemini-pro',
      apiKey: ''
    },
    claude: {
      model: 'claude-3-opus',
      apiKey: ''
    },
    qwen: {
      model: 'qwen-max',
      apiKey: ''
    }
  });

  // 在狀態定義部分添加新的狀態
  const [llmModels, setLlmModels] = useState(null);

  // 獲取產業列表
  useEffect(() => {
    const fetchIndustries = async () => {
      try {
        const response = await fetch('/api/stock/list');
        const data = await response.json();
        if (data.success) {
          // 從股票列表中提取產業並去重
          const uniqueIndustries = [...new Set(data.data.map(stock => stock.industry))].filter(Boolean);
          setIndustries(uniqueIndustries);
        }
      } catch (err) {
        console.error('獲取產業列表失敗:', err);
        setError('獲取產業列表失敗');
      }
    };
    fetchIndustries();
  }, []);

  // 添加獲取歷史分析列表的函數
  const fetchSavedAnalyses = async () => {
    try {
      const response = await fetch('/api/feature/versions');
      const data = await response.json();
      if (data.success) {
        setSavedAnalyses(data.data);
        // 如果有歷史記錄，自動選擇第一個版本
        if (data.data.length > 0) {
          setSelectedVersion(data.data[0]);
        }
      }
    } catch (err) {
      console.error('獲取歷史分析列表失敗:', err);
    }
  };

  // 在 useEffect 中添加初始數據加載
  useEffect(() => {
    fetchSavedAnalyses();
  }, []);

  // 修改分析函數
  const handleAnalyze = async () => {
    if (!filters.industry) {
      setError('請選擇產業');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // 計算日期範圍
      const endDate = new Date();
      const startDate = new Date();
      startDate.setDate(endDate.getDate() - filters.analysisDays);

      const response = await fetch('/api/feature/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          industry: filters.industry,
          stock: filters.stock || null,  // 如果沒有輸入股票代號，傳送 null
          startDate: startDate.toISOString().split('T')[0],
          endDate: endDate.toISOString().split('T')[0],
          maSettings: maSettings.filter(ma => ma.enabled).map(ma => ma.period),
          mvSettings: mvSettings.filter(mv => mv.enabled).map(mv => mv.period),
          selectedFeatures,
          includeSlope
        })
      });

      const data = await response.json();
      if (data.success) {
        setAnalysisResults(data.data);
      } else {
        setError(data.error || '分析失敗');
      }
    } catch (err) {
      setError('分析請求失敗');
      console.error('分析錯誤:', err);
    } finally {
      setLoading(false);
    }
  };

  // 修改保存分析結果的處理函數
  const handleSave = async () => {
    if (!saveForm.name) {
      setError('請輸入分析名稱');
      return;
    }

    try {
      // 準備要保存的數據
      const saveData = {
        name: saveForm.name,
        version: saveForm.version,
        description: saveForm.description,
        parameters: {
          industry: filters.industry,
          stock: filters.stock,
          days: filters.analysisDays,
          ma_periods: maSettings.filter(ma => ma.enabled).map(ma => ma.period),
          mv_periods: mvSettings.filter(mv => mv.enabled).map(mv => mv.period),
          include_kdj: selectedFeatures.kdj,
          include_macd: selectedFeatures.macd,
          include_slope: includeSlope
        },
        results: {
          feature_importance: analysisResults.analysis.feature_importance,
          correlation_matrix: analysisResults.analysis.correlation_matrix,
          stocks: analysisResults.stocks
        }
      };

      // 發送保存請求
      const response = await fetch('/api/feature/save', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(saveData)
      });

      const data = await response.json();
      if (data.success) {
        // 更新已保存分析列表
        const listResponse = await fetch('/api/feature/versions');
        const listData = await listResponse.json();
        if (listData.success) {
          setSavedAnalyses(listData.data);
        }
        setSaveModalOpen(false);
        setSaveForm({
          name: '',
          version: '1.0',
          description: ''
        });
      } else {
        setError(data.error || '保存失敗');
      }
    } catch (err) {
      setError('保存請求失敗');
      console.error('保存錯誤:', err);
    }
  };

  // 在 useEffect 中添加獲取 LLM 模型的函數
  useEffect(() => {
    const fetchLlmModels = async () => {
      try {
        const response = await fetch('/api/models/llm');
        const data = await response.json();
        console.log('LLM Models Data:', data);
        if (data.success) {
          setLlmModels(data.data);
          console.log('LLM Models State:', data.data);
        }
      } catch (err) {
        console.error('獲取 LLM 模型失敗:', err);
      }
    };
    fetchLlmModels();
  }, []);

  // 修改設置變更處理函數
  const handleSettingsChange = (llm, field, value) => {
    if (!value) return; // 添加空值檢查
    setSettings(prev => ({
      ...prev,
      [llm]: {
        ...prev[llm],
        [field]: value
      }
    }));
  };

  // 在設置窗口打開時添加調試日誌
  const handleSettingsOpen = () => {
    console.log('Current llmModels:', llmModels); // 添加調試日誌
    setSettingsOpen(true);
  };

  return (
    <Card sx={{ p: 1, height: 'calc(100vh - 60px)' }}>
      <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
        <Tabs
          value={activeTab}
          onChange={(event, newValue) => setActiveTab(newValue)}
          sx={{ 
            height: '100%',
            display: 'flex',
            flexDirection: 'column',
            minHeight: 0
          }}
        >
          <TabList 
            sx={{ 
              flexShrink: 0,
              borderBottom: '1px solid',
              borderColor: 'divider',
              minHeight: '48px',
              '& .MuiTab-root': {
                minHeight: '48px',
                py: 1,
                px: 2,
                fontSize: '0.875rem',
                fontWeight: 500
              }
            }}
          >
            <Tab>特徵/目標值</Tab>
            <Tab>AI 討論</Tab>
            <Tab>特徵重要性</Tab>
            <Tab>相關性矩陣</Tab>
            <Tab>股票列表</Tab>
          </TabList>

          <Box sx={{ 
            flex: 1, 
            overflow: 'auto',
            position: 'relative',
            backgroundColor: 'background.level1',
            minHeight: 0
          }}>
            {/* 特徵/目標值 Tab */}
            <TabPanel value={0} sx={{ p: 2, height: '100%' }}>
              <Stack spacing={2}>
                <Typography level="h4">特徵分析參數設置</Typography>
                <Grid container spacing={2}>
                  {/* 產業選擇 */}
                  <Grid xs={4}>
                    <FormControl required>
                      <FormLabel>產業別</FormLabel>
                      <Select
                        placeholder="選擇產業"
                        value={filters.industry}
                        onChange={(e, newValue) => setFilters(prev => ({
                          ...prev,
                          industry: newValue
                        }))}
                      >
                        {industries.map((industry) => (
                          <Option key={industry} value={industry}>
                            {industry}
                          </Option>
                        ))}
                      </Select>
                      <FormHelperText>必填</FormHelperText>
                    </FormControl>
                  </Grid>

                  {/* 股票代號 */}
                  <Grid xs={4}>
                    <FormControl>
                      <FormLabel>個股代號</FormLabel>
                      <Input
                        placeholder="輸入股票代號（選填）"
                        value={filters.stock}
                        onChange={(e) => setFilters(prev => ({
                          ...prev,
                          stock: e.target.value
                        }))}
                      />
                      <FormHelperText>選填，不填則分析整個產業</FormHelperText>
                    </FormControl>
                  </Grid>

                  {/* 分析天數 */}
                  <Grid xs={4}>
                    <FormControl>
                      <FormLabel>分析天數</FormLabel>
                      <Input
                        type="number"
                        value={filters.analysisDays}
                        onChange={(e) => setFilters(prev => ({
                          ...prev,
                          analysisDays: parseInt(e.target.value) || 365
                        }))}
                        slotProps={{
                          input: {
                            min: 1,
                            max: 3650
                          }
                        }}
                      />
                      <FormHelperText>預設365天</FormHelperText>
                    </FormControl>
                  </Grid>

                  {/* 技術指標 */}
                  <Grid xs={4}>
                    <Typography level="title-md" sx={{ mb: 1 }}>技術指標</Typography>
                    <Stack direction="row" spacing={2}>
                      <Chip
                        variant={selectedFeatures.kdj ? "solid" : "outlined"}
                        onClick={() => setSelectedFeatures(prev => ({
                          ...prev,
                          kdj: !prev.kdj
                        }))}
                      >
                        KDJ
                      </Chip>
                      <Chip
                        variant={selectedFeatures.macd ? "solid" : "outlined"}
                        onClick={() => setSelectedFeatures(prev => ({
                          ...prev,
                          macd: !prev.macd
                        }))}
                      >
                        MACD
                      </Chip>
                    </Stack>
                  </Grid>

                  {/* 價格均線 */}
                  <Grid xs={4}>
                    <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
                      <Typography level="title-md">價格均線</Typography>
                      <Switch
                        size="sm"
                        checked={includeSlope.ma}
                        onChange={(event) => setIncludeSlope(prev => ({
                          ...prev,
                          ma: event.target.checked
                        }))}
                        endDecorator="包含斜率"
                      />
                    </Stack>
                    <Stack direction="row" spacing={2}>
                      {maSettings.map((ma, index) => (
                        <Box key={index}>
                          <Input
                            type="number"
                            value={ma.period}
                            onChange={(e) => {
                              const newSettings = [...maSettings];
                              newSettings[index].period = parseInt(e.target.value);
                              setMaSettings(newSettings);
                            }}
                            slotProps={{
                              input: {
                                min: 1,
                                max: 200
                              }
                            }}
                            endDecorator={
                              <Chip
                                variant={ma.enabled ? "solid" : "outlined"}
                                size="sm"
                                onClick={() => {
                                  const newSettings = [...maSettings];
                                  newSettings[index].enabled = !newSettings[index].enabled;
                                  setMaSettings(newSettings);
                                }}
                              >
                                MA
                              </Chip>
                            }
                          />
                        </Box>
                      ))}
                    </Stack>
                  </Grid>

                  {/* 量均線 */}
                  <Grid xs={4}>
                    <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
                      <Typography level="title-md">量均線</Typography>
                      <Switch
                        size="sm"
                        checked={includeSlope.mv}
                        onChange={(event) => setIncludeSlope(prev => ({
                          ...prev,
                          mv: event.target.checked
                        }))}
                        endDecorator="包含斜率"
                      />
                    </Stack>
                    <Stack direction="row" spacing={2}>
                      {mvSettings.map((mv, index) => (
                        <Box key={index}>
                          <Input
                            type="number"
                            value={mv.period}
                            onChange={(e) => {
                              const newSettings = [...mvSettings];
                              newSettings[index].period = parseInt(e.target.value);
                              setMvSettings(newSettings);
                            }}
                            slotProps={{
                              input: {
                                min: 1,
                                max: 200
                              }
                            }}
                            endDecorator={
                              <Chip
                                variant={mv.enabled ? "solid" : "outlined"}
                                size="sm"
                                onClick={() => {
                                  const newSettings = [...mvSettings];
                                  newSettings[index].enabled = !newSettings[index].enabled;
                                  setMvSettings(newSettings);
                                }}
                              >
                                MV
                              </Chip>
                            }
                          />
                        </Box>
                      ))}
                    </Stack>
                  </Grid>

                  {/* 分析按鈕 */}
                  <Grid xs={12}>
                    <Button 
                      size="lg"
                      fullWidth
                      onClick={handleAnalyze}
                      disabled={loading}
                      startDecorator={loading ? <CircularProgress size="sm" /> : null}
                    >
                      {loading ? '分析中...' : '開始分析'}
                    </Button>
                  </Grid>
                </Grid>
              </Stack>
            </TabPanel>

            {/* AI 討論 Tab */}
            <TabPanel value={1} sx={{ p: 0, height: '100%' }}>
              <Box sx={{ display: 'flex', height: '100%', gap: 1 }}>
                {/* 左側版本列表 */}
                <Sheet variant="outlined" sx={{ width: '20%', p: 1, borderRadius: 'sm', height: '100%' }}>
                  <Typography level="title-lg" sx={{ mb: 2 }}>已儲存的分析</Typography>
                  <List
                    sx={{
                      '--ListItem-radius': '8px',
                      '--List-gap': '4px',
                      height: 'calc(100% - 40px)',
                      overflow: 'auto'
                    }}
                  >
                    {savedAnalyses.map((analysis) => (
                      <ListItem key={analysis.id}>
                        <ListItemButton
                          selected={selectedVersion?.id === analysis.id}
                          onClick={() => setSelectedVersion(analysis)}
                        >
                          <ListItemContent>
                            <Typography level="title-sm">
                              {analysis.name} (v{analysis.version})
                            </Typography>
                            <Typography level="body-xs" color="neutral">
                              {new Date(analysis.timestamp).toLocaleString()}
                            </Typography>
                          </ListItemContent>
                        </ListItemButton>
                      </ListItem>
                    ))}
                  </List>
                </Sheet>

                {/* 右側聊天區域 */}
                <Sheet variant="outlined" sx={{ width: '80%', p: 1, borderRadius: 'sm', height: '100%', display: 'flex', flexDirection: 'column' }}>
                  {selectedVersion ? (
                    <>
                      <Typography level="title-lg" sx={{ mb: 1 }}>
                        AI 討論 - {selectedVersion.name}
                      </Typography>
                      
                      {/* 聊天記錄區域 */}
                      <Box sx={{ 
                        flex: 1, 
                        overflow: 'auto', 
                        mb: 1,
                        p: 1,
                        backgroundColor: 'background.level1',
                        borderRadius: 'sm'
                      }}>
                        {chatMessages.map((message, index) => (
                          <Box
                            key={index}
                            sx={{
                              mb: 1,
                              display: 'flex',
                              flexDirection: message.isUser ? 'row-reverse' : 'row',
                              gap: 1
                            }}
                          >
                            <Chip
                              variant="soft"
                              color={message.isUser ? 'primary' : 'neutral'}
                              sx={{ 
                                maxWidth: '80%',
                                whiteSpace: 'normal',
                                wordBreak: 'break-word'
                              }}
                            >
                              {message.text}
                            </Chip>
                          </Box>
                        ))}
                      </Box>

                      {/* 輸入區域 */}
                      <Box sx={{ height: '20%', display: 'flex', flexDirection: 'column' }}>
                        <Box sx={{ 
                          position: 'relative',
                          flex: 1,
                          display: 'flex',
                          flexDirection: 'column'
                        }}>
                          <Textarea
                            placeholder="輸入您的問題..."
                            value={newMessage}
                            onChange={(e) => setNewMessage(e.target.value)}
                            minRows={3}
                            maxRows={3}
                            sx={{ 
                              flex: 1,
                              pr: 8,
                              '& textarea': {
                                resize: 'none'
                              }
                            }}
                          />
                          <Box sx={{ 
                            position: 'absolute',
                            bottom: 0,
                            right: 0,
                            display: 'flex',
                            gap: 1,
                            p: 1
                          }}>
                            <Dropdown>
                              <MenuButton
                                slots={{ root: IconButton }}
                                slotProps={{ root: { variant: 'plain', color: 'neutral' } }}
                                sx={{ borderRadius: 40 }}
                              >
                                <Apps />
                              </MenuButton>
                              <Menu
                                variant="solid"
                                invertedColors
                                aria-labelledby="apps-menu-demo"
                                sx={{
                                  '--List-padding': '0.5rem',
                                  '--ListItemDecorator-size': '3rem',
                                  minWidth: 200
                                }}
                              >
                                <MenuItem>
                                  <Radio
                                    checked={selectedLLM === 'openai'}
                                    onChange={() => setSelectedLLM('openai')}
                                    name="llm-radio"
                                    sx={{ mr: 1 }}
                                  />
                                  OpenAI
                                </MenuItem>
                                <MenuItem>
                                  <Radio
                                    checked={selectedLLM === 'grok'}
                                    onChange={() => setSelectedLLM('grok')}
                                    name="llm-radio"
                                    sx={{ mr: 1 }}
                                  />
                                  Grok
                                </MenuItem>
                                <MenuItem>
                                  <Radio
                                    checked={selectedLLM === 'deepseek'}
                                    onChange={() => setSelectedLLM('deepseek')}
                                    name="llm-radio"
                                    sx={{ mr: 1 }}
                                  />
                                  DeepSeek
                                </MenuItem>
                                <MenuItem>
                                  <Radio
                                    checked={selectedLLM === 'gemini'}
                                    onChange={() => setSelectedLLM('gemini')}
                                    name="llm-radio"
                                    sx={{ mr: 1 }}
                                  />
                                  Gemini
                                </MenuItem>
                                <MenuItem>
                                  <Radio
                                    checked={selectedLLM === 'claude'}
                                    onChange={() => setSelectedLLM('claude')}
                                    name="llm-radio"
                                    sx={{ mr: 1 }}
                                  />
                                  Claude
                                </MenuItem>
                                <Divider />
                                <MenuItem onClick={handleSettingsOpen}>
                                  <ListItemDecorator>
                                    <SettingsIcon />
                                  </ListItemDecorator>
                                  Settings
                                </MenuItem>
                              </Menu>
                            </Dropdown>
                            <IconButton
                              variant="solid"
                              color="primary"
                              onClick={() => {
                                if (newMessage.trim()) {
                                  setChatMessages([
                                    ...chatMessages,
                                    { text: newMessage, isUser: true },
                                    { text: '正在思考中...', isUser: false }
                                  ]);
                                  setNewMessage('');
                                }
                              }}
                              sx={{ borderRadius: 40 }}
                            >
                              <SendIcon />
                            </IconButton>
                          </Box>
                        </Box>
                      </Box>
                    </>
                  ) : (
                    <Box sx={{ 
                      display: 'flex', 
                      alignItems: 'center', 
                      justifyContent: 'center', 
                      height: '100%' 
                    }}>
                      <Typography level="body-lg" color="neutral">
                        {savedAnalyses.length === 0 ? '暫無歷史分析記錄' : '請選擇一個分析版本開始討論'}
                      </Typography>
                    </Box>
                  )}
                </Sheet>
              </Box>
            </TabPanel>

            {/* 特徵重要性 Tab */}
            <TabPanel value={2} sx={{ p: 0, height: '100%' }}>
              {analysisResults ? (
                <Sheet variant="outlined" sx={{ p: 2, borderRadius: 'sm', height: '100%' }}>
                  <Typography level="title-lg" sx={{ mb: 2 }}>
                    {analysisResults.stock ? '個股' : '產業'}特徵重要性
                  </Typography>
                  <Box sx={{ overflow: 'auto', height: 'calc(100% - 40px)' }}>
                    <Table
                      aria-label="特徵重要性表格"
                      borderAxis="both"
                      size="sm"
                      stickyHeader
                    >
                      <thead>
                        <tr>
                          <th style={{ width: '60%' }}>特徵名稱</th>
                          <th style={{ width: '40%' }}>重要性</th>
                        </tr>
                      </thead>
                      <tbody>
                        {analysisResults.analysis.feature_importance.map((item, index) => (
                          <tr key={index}>
                            <td>{item.feature}</td>
                            <td>
                              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                <Box sx={{ flex: 1 }}>
                                  <LinearProgress
                                    determinate
                                    value={item.importance * 100}
                                    color="primary"
                                    sx={{ height: 8, borderRadius: 4 }}
                                  />
                                </Box>
                                <Typography level="body-xs" sx={{ minWidth: 40 }}>
                                  {(item.importance * 100).toFixed(2)}%
                                </Typography>
                              </Box>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </Table>
                  </Box>
                </Sheet>
              ) : (
                <Box sx={{ 
                  display: 'flex', 
                  alignItems: 'center', 
                  justifyContent: 'center', 
                  height: '100%' 
                }}>
                  <Typography level="body-lg" color="neutral">
                    請先進行分析
                  </Typography>
                </Box>
              )}
            </TabPanel>

            {/* 相關性矩陣 Tab */}
            <TabPanel value={3} sx={{ p: 0, height: '100%' }}>
              {analysisResults ? (
                <Sheet variant="outlined" sx={{ p: 2, borderRadius: 'sm', height: '100%' }}>
                  <Typography level="title-lg" sx={{ mb: 2 }}>
                    {analysisResults.stock ? '個股' : '產業'}相關性矩陣
                  </Typography>
                  <Box sx={{ 
                    overflow: 'auto',
                    height: 'calc(100% - 40px)',
                    position: 'relative'
                  }}>
                    <Table
                      aria-label="相關性矩陣表格"
                      borderAxis="both"
                      size="sm"
                      stickyHeader
                      sx={{
                        '& th': {
                          position: 'sticky',
                          top: 0,
                          zIndex: 1,
                          backgroundColor: 'background.level1'
                        },
                        '& td:first-child': {
                          position: 'sticky',
                          left: 0,
                          zIndex: 1,
                          backgroundColor: 'background.level1'
                        },
                        '& th:first-child': {
                          position: 'sticky',
                          left: 0,
                          zIndex: 2,
                          backgroundColor: 'background.level1'
                        }
                      }}
                    >
                      <thead>
                        <tr>
                          <th style={{ width: '120px', minWidth: '120px' }}>特徵</th>
                          {Object.keys(analysisResults.analysis.correlation_matrix).map((feature) => (
                            <th key={feature} style={{ width: '80px', minWidth: '80px' }}>
                              <Typography level="body-xs" sx={{ 
                                writingMode: 'vertical-rl',
                                transform: 'rotate(180deg)',
                                textAlign: 'center',
                                whiteSpace: 'nowrap'
                              }}>
                                {feature}
                              </Typography>
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {Object.entries(analysisResults.analysis.correlation_matrix).map(([feature, correlations]) => (
                          <tr key={feature}>
                            <td>
                              <Typography level="body-xs" sx={{ whiteSpace: 'nowrap' }}>
                                {feature}
                              </Typography>
                            </td>
                            {Object.values(correlations).map((value, index) => (
                              <td key={index}>
                                <Chip
                                  size="sm"
                                  variant="soft"
                                  color={
                                    value > 0.7 ? 'danger' :
                                    value > 0.3 ? 'warning' :
                                    value < -0.7 ? 'success' :
                                    value < -0.3 ? 'info' :
                                    'neutral'
                                  }
                                  sx={{ 
                                    width: '100%',
                                    justifyContent: 'center',
                                    '& .MuiChip-label': {
                                      px: 0.5
                                    }
                                  }}
                                >
                                  {value.toFixed(2)}
                                </Chip>
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </Table>
                  </Box>
                </Sheet>
              ) : (
                <Box sx={{ 
                  display: 'flex', 
                  alignItems: 'center', 
                  justifyContent: 'center', 
                  height: '100%' 
                }}>
                  <Typography level="body-lg" color="neutral">
                    請先進行分析
                  </Typography>
                </Box>
              )}
            </TabPanel>

            {/* 股票列表 Tab */}
            <TabPanel value={4} sx={{ p: 0, height: '100%' }}>
              {analysisResults ? (
                <Sheet variant="outlined" sx={{ p: 2, borderRadius: 'sm', height: '100%' }}>
                  <Typography level="title-lg" sx={{ mb: 2 }}>
                    參與分析的股票 ({analysisResults.stocks.length}支)
                  </Typography>
                  <List
                    sx={{
                      '--ListItem-radius': '8px',
                      '--List-gap': '4px',
                      height: 'calc(100% - 40px)',
                      overflow: 'auto'
                    }}
                  >
                    {analysisResults.stocks.map((stock) => (
                      <ListItem key={stock.ticker}>
                        <ListItemContent>
                          <Typography level="title-sm">
                            {stock.ticker} - {stock.name}
                          </Typography>
                        </ListItemContent>
                      </ListItem>
                    ))}
                  </List>
                </Sheet>
              ) : (
                <Box sx={{ 
                  display: 'flex', 
                  alignItems: 'center', 
                  justifyContent: 'center', 
                  height: '100%' 
                }}>
                  <Typography level="body-lg" color="neutral">
                    請先進行分析
                  </Typography>
                </Box>
              )}
            </TabPanel>
          </Box>
        </Tabs>
      </Box>

      {/* 保存分析結果的對話框 */}
      <Modal open={saveModalOpen} onClose={() => setSaveModalOpen(false)}>
        <ModalDialog>
          <ModalClose />
          <DialogTitle>儲存分析結果</DialogTitle>
          <DialogContent>
            <Stack spacing={2}>
              <FormControl>
                <FormLabel>分析名稱</FormLabel>
                <Input
                  placeholder="輸入分析名稱"
                  value={saveForm.name}
                  onChange={(e) => setSaveForm(prev => ({
                    ...prev,
                    name: e.target.value
                  }))}
                />
              </FormControl>
              <FormControl>
                <FormLabel>版本號</FormLabel>
                <Input
                  type="number"
                  placeholder="版本號"
                  value={saveForm.version}
                  onChange={(e) => setSaveForm(prev => ({
                    ...prev,
                    version: e.target.value
                  }))}
                  slotProps={{
                    input: {
                      min: 0,
                      step: 0.1
                    }
                  }}
                />
              </FormControl>
              <FormControl>
                <FormLabel>描述</FormLabel>
                <Textarea
                  placeholder="輸入分析描述"
                  value={saveForm.description}
                  onChange={(e) => setSaveForm(prev => ({
                    ...prev,
                    description: e.target.value
                  }))}
                  minRows={2}
                />
              </FormControl>
            </Stack>
          </DialogContent>
          <DialogActions>
            <Button variant="plain" onClick={() => setSaveModalOpen(false)}>
              取消
            </Button>
            <Button onClick={handleSave}>
              儲存
            </Button>
          </DialogActions>
        </ModalDialog>
      </Modal>

      {/* Settings 視窗 */}
      <Modal open={settingsOpen} onClose={() => setSettingsOpen(false)}>
        <ModalDialog
          aria-labelledby="settings-modal-title"
          aria-describedby="settings-modal-description"
          sx={{ maxWidth: 800 }}
        >
          <ModalClose />
          <DialogTitle>LLM Settings</DialogTitle>
          <DialogContent>
            <Stack spacing={3}>
              {/* 添加調試信息 */}
              {!llmModels && (
                <Alert color="warning">
                  正在加載模型列表...
                </Alert>
              )}
              {llmModels && (
                <Alert color="success">
                  已加載 {Object.keys(llmModels.providers).length} 個模型提供商
                </Alert>
              )}
              {/* OpenAI Settings */}
              <Box>
                <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 1 }}>
                  <Typography level="title-md">OpenAI</Typography>
                  <FormControl size="sm" sx={{ width: 400 }}>
                    <Select
                      value={settings.openai.model}
                      onChange={(event, newValue) => handleSettingsChange('openai', 'model', newValue)}
                    >
                      {llmModels?.providers?.openai?.models ? (
                        llmModels.providers.openai.models.map(model => (
                          <Option key={model.id} value={model.id}>
                            {model.name} (v{model.version})
                          </Option>
                        ))
                      ) : (
                        <Option value="" disabled>加載中...</Option>
                      )}
                    </Select>
                  </FormControl>
                </Stack>
                <FormControl>
                  <FormLabel>API Key</FormLabel>
                  <Input
                    type="password"
                    value={settings.openai.apiKey}
                    onChange={(e) => handleSettingsChange('openai', 'apiKey', e.target.value)}
                    placeholder="Enter OpenAI API Key"
                  />
                </FormControl>
              </Box>

              <Divider />

              {/* Grok Settings */}
              <Box>
                <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 1 }}>
                  <Typography level="title-md">Grok</Typography>
                  <FormControl size="sm" sx={{ width: 400 }}>
                    <Select
                      value={settings.grok.model}
                      onChange={(event, newValue) => handleSettingsChange('grok', 'model', newValue)}
                    >
                      {llmModels?.providers?.grok?.models.map(model => (
                        <Option key={model.id} value={model.id}>
                          {model.name} (v{model.version})
                        </Option>
                      ))}
                    </Select>
                  </FormControl>
                </Stack>
                <FormControl>
                  <FormLabel>API Key</FormLabel>
                  <Input
                    type="password"
                    value={settings.grok.apiKey}
                    onChange={(e) => handleSettingsChange('grok', 'apiKey', e.target.value)}
                    placeholder="Enter Grok API Key"
                  />
                </FormControl>
              </Box>

              <Divider />

              {/* Claude Settings */}
              <Box>
                <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 1 }}>
                  <Typography level="title-md">Claude</Typography>
                  <FormControl size="sm" sx={{ width: 400 }}>
                    <Select
                      value={settings.claude.model}
                      onChange={(event, newValue) => handleSettingsChange('claude', 'model', newValue)}
                    >
                      {llmModels?.providers?.claude?.models.map(model => (
                        <Option key={model.id} value={model.id}>
                          {model.name} (v{model.version})
                        </Option>
                      ))}
                    </Select>
                  </FormControl>
                </Stack>
                <FormControl>
                  <FormLabel>API Key</FormLabel>
                  <Input
                    type="password"
                    value={settings.claude.apiKey}
                    onChange={(e) => handleSettingsChange('claude', 'apiKey', e.target.value)}
                    placeholder="Enter Claude API Key"
                  />
                </FormControl>
              </Box>

              <Divider />

              {/* Gemini Settings */}
              <Box>
                <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 1 }}>
                  <Typography level="title-md">Gemini</Typography>
                  <FormControl size="sm" sx={{ width: 400 }}>
                    <Select
                      value={settings.gemini.model}
                      onChange={(event, newValue) => handleSettingsChange('gemini', 'model', newValue)}
                    >
                      {llmModels?.providers?.gemini?.models.map(model => (
                        <Option key={model.id} value={model.id}>
                          {model.name} (v{model.version})
                        </Option>
                      ))}
                    </Select>
                  </FormControl>
                </Stack>
                <FormControl>
                  <FormLabel>API Key</FormLabel>
                  <Input
                    type="password"
                    value={settings.gemini.apiKey}
                    onChange={(e) => handleSettingsChange('gemini', 'apiKey', e.target.value)}
                    placeholder="Enter Gemini API Key"
                  />
                </FormControl>
              </Box>

              <Divider />

              {/* DeepSeek Settings */}
              <Box>
                <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 1 }}>
                  <Typography level="title-md">DeepSeek</Typography>
                  <FormControl size="sm" sx={{ width: 400 }}>
                    <Select
                      value={settings.deepseek.model}
                      onChange={(event, newValue) => handleSettingsChange('deepseek', 'model', newValue)}
                    >
                      {llmModels?.providers?.deepseek?.models.map(model => (
                        <Option key={model.id} value={model.id}>
                          {model.name} (v{model.version})
                        </Option>
                      ))}
                    </Select>
                  </FormControl>
                </Stack>
                <FormControl>
                  <FormLabel>API Key</FormLabel>
                  <Input
                    type="password"
                    value={settings.deepseek.apiKey}
                    onChange={(e) => handleSettingsChange('deepseek', 'apiKey', e.target.value)}
                    placeholder="Enter DeepSeek API Key"
                  />
                </FormControl>
              </Box>

              <Divider />

              {/* Qwen Settings */}
              <Box>
                <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 1 }}>
                  <Typography level="title-md">通義千問</Typography>
                  <FormControl size="sm" sx={{ width: 400 }}>
                    <Select
                      value={settings.qwen.model}
                      onChange={(event, newValue) => handleSettingsChange('qwen', 'model', newValue)}
                    >
                      {llmModels?.providers?.qwen?.models.map(model => (
                        <Option key={model.id} value={model.id}>
                          {model.name} (v{model.version})
                        </Option>
                      ))}
                    </Select>
                  </FormControl>
                </Stack>
                <FormControl>
                  <FormLabel>API Key</FormLabel>
                  <Input
                    type="password"
                    value={settings.qwen.apiKey}
                    onChange={(e) => handleSettingsChange('qwen', 'apiKey', e.target.value)}
                    placeholder="Enter Qwen API Key"
                  />
                </FormControl>
              </Box>
            </Stack>
          </DialogContent>
          <DialogActions>
            <Button variant="plain" onClick={() => setSettingsOpen(false)}>
              Cancel
            </Button>
            <Button onClick={() => {
              // TODO: 實現保存設置到後端的邏輯
              setSettingsOpen(false);
            }}>
              Save
            </Button>
          </DialogActions>
        </ModalDialog>
      </Modal>
    </Card>
  );
};

export default FeatureAnalysis;
