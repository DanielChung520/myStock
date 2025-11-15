import React, { useState, useEffect } from 'react';
import {
  Box,
  Input,
  Button, 
  Stack,
  Table,
  Sheet,
  Typography,
  CircularProgress,
  IconButton,
  Dropdown,
  Menu,
  MenuButton,
  MenuItem,
  Divider,
  Select,
  Option,
  Chip,
  Modal,
  ModalDialog,
  ModalClose,
  FormControl,
  FormLabel,
  Textarea,
  Alert
} from '@mui/joy';
import SearchRoundedIcon from '@mui/icons-material/SearchRounded';
import ArrowUpwardIcon from '@mui/icons-material/ArrowUpward';
import ArrowDownwardIcon from '@mui/icons-material/ArrowDownward';
import FilterListIcon from '@mui/icons-material/FilterList';
import FilterAltIcon from '@mui/icons-material/FilterAlt';
import FilterAltOffIcon from '@mui/icons-material/FilterAltOff';
import EditIcon from '@mui/icons-material/Edit';
import ClearIcon from '@mui/icons-material/Clear';
import RefreshIcon from '@mui/icons-material/Refresh';
import axios from 'axios';
import moment from 'moment';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5505';

// 定義可排序的列
const SORTABLE_COLUMNS = {
  stk_no: '股票代碼',
  ticker: 'Ticker',
  region: '地區',
  name: '名稱',
  industry: '產業',
  isin: 'ISIN',
  market_date: '上市日期',
  cfi: 'CFI',
  remark: '備註'
};

// 定義過濾選項
const FILTER_OPTIONS = {
  region: ['TW', 'US', 'HK', 'CN'],
  type: ['上市', '上櫃', '興櫃'],
  status: ['1', '0'],
  industry: ['半導體產業', '電子產業', '金融業', '傳統產業', '生技醫療', '電信服務', '零售業']
};

// 狀態映射
const STATUS_MAP = {
  '1': '已上市',
  '0': '下市'
};

const StockList = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [stocks, setStocks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [sortConfig, setSortConfig] = useState({
    key: null,
    direction: 'asc'
  });
  const [filters, setFilters] = useState({
    region: '',
    type: '',
    status: '',
    industry: '',
  });
  const [uniqueIndustries, setUniqueIndustries] = useState(new Set());
  const [editModalOpen, setEditModalOpen] = useState(false);
  const [editingStock, setEditingStock] = useState(null);
  const [editForm, setEditForm] = useState({
    status: '',
    remark: ''
  });
  const [updateLoading, setUpdateLoading] = useState(false);
  const [updateMessage, setUpdateMessage] = useState(null);

  // 獲取股票列表
  const fetchStocks = async (keyword = '') => {
    setLoading(true);
    setError(null);
    try {
      let url;
      if (keyword) {
        const params = new URLSearchParams();
        params.append('keyword', keyword);
        url = `${API_BASE_URL}/api/stock/search?${params.toString()}`;
        console.log('搜索 URL:', url);
      } else {
        url = `${API_BASE_URL}/api/stock/list`;
      }
      
      const response = await axios.get(url);
      console.log('API 響應:', response.data);
      
      if (response.data.success) {
        const stocksData = response.data.data || [];
        setStocks(stocksData);
        // 更新唯一產業列表
        const industries = new Set(stocksData.map(stock => stock.industry).filter(Boolean));
        setUniqueIndustries(industries);
        console.log(`找到 ${stocksData.length} 條記錄`);
      } else {
        setError(response.data.message || '獲取數據失敗');
      }
    } catch (error) {
      console.error('獲取股票列表失敗:', error);
      setError('獲取數據失敗，請稍後再試');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStocks();
  }, []);

  const handleSearch = () => {
    if (searchTerm.trim()) {
      console.log('執行搜索，關鍵字:', searchTerm);
      fetchStocks(searchTerm.trim());
    }
  };

  const handleInputChange = (e) => {
    const value = e.target.value;
    setSearchTerm(value);
    
    if (!value.trim()) {
      fetchStocks();
    }
  };

  const handleClearSearch = () => {
    setSearchTerm('');
    fetchStocks();
  };

  const formatIndustry = (industry) => {
    return industry || '-';
  };

  // 處理排序
  const handleSort = (key) => {
    let direction = 'asc';
    if (sortConfig.key === key && sortConfig.direction === 'asc') {
      direction = 'desc';
    }
    setSortConfig({ key, direction });
  };

  // 處理過濾
  const handleFilterChange = (key, value) => {
    setFilters(prev => ({
      ...prev,
      [key]: value
    }));
  };

  // 清除特定過濾器
  const clearFilter = (key) => {
    setFilters(prev => ({
      ...prev,
      [key]: ''
    }));
  };

  // 應用排序和過濾
  const getSortedAndFilteredStocks = () => {
    let filteredStocks = [...stocks];

    // 應用過濾
    Object.entries(filters).forEach(([key, value]) => {
      if (value) {
        filteredStocks = filteredStocks.filter(stock => stock[key] === value);
      }
    });

    // 應用排序
    if (sortConfig.key) {
      filteredStocks.sort((a, b) => {
        let aValue = a[sortConfig.key];
        let bValue = b[sortConfig.key];

        // 特殊處理日期
        if (sortConfig.key === 'market_date') {
          aValue = aValue ? new Date(aValue) : new Date(0);
          bValue = bValue ? new Date(bValue) : new Date(0);
        }

        if (aValue < bValue) {
          return sortConfig.direction === 'asc' ? -1 : 1;
        }
        if (aValue > bValue) {
          return sortConfig.direction === 'asc' ? 1 : -1;
        }
        return 0;
      });
    }

    return filteredStocks;
  };

  // 渲染排序圖標
  const renderSortIcon = (columnKey) => {
    if (sortConfig.key !== columnKey) {
      return <FilterListIcon sx={{ fontSize: 16, opacity: 0.5 }} />;
    }
    return sortConfig.direction === 'asc' ? 
      <ArrowUpwardIcon sx={{ fontSize: 16 }} /> : 
      <ArrowDownwardIcon sx={{ fontSize: 16 }} />;
  };

  // 渲染表頭過濾器
  const renderHeaderFilter = (columnKey, options) => {
    const currentFilter = filters[columnKey];
    
    return (
      <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between">
        <Stack direction="row" spacing={1} alignItems="center">
          {columnKey === 'industry' ? '產業' : 
           columnKey === 'type' ? '類型' : 
           columnKey === 'status' ? '狀態' : 
           SORTABLE_COLUMNS[columnKey]}
          
          {currentFilter && (
            <Chip 
              size="sm" 
              variant="soft" 
              color="primary"
              endDecorator={
                <FilterAltOffIcon 
                  onClick={(e) => {
                    e.stopPropagation();
                    clearFilter(columnKey);
                  }}
                  sx={{ fontSize: 14, cursor: 'pointer' }}
                />
              }
            >
              {columnKey === 'status' ? STATUS_MAP[currentFilter] : currentFilter}
            </Chip>
          )}
        </Stack>
        
        <Dropdown>
          <MenuButton
            slots={{ root: IconButton }}
            slotProps={{ root: { variant: 'plain', color: 'neutral', size: 'sm' } }}
            sx={{ ml: 'auto' }}
            onClick={(e) => e.stopPropagation()}
          >
            <FilterAltIcon sx={{ fontSize: 16 }} />
          </MenuButton>
          <Menu placement="bottom-end" sx={{ minWidth: 140 }}>
            <MenuItem onClick={() => handleFilterChange(columnKey, '')}>
              全部
            </MenuItem>
            <Divider />
            {(columnKey === 'industry' ? Array.from(uniqueIndustries) : FILTER_OPTIONS[columnKey]).map((option) => (
              <MenuItem 
                key={option} 
                selected={filters[columnKey] === option}
                onClick={() => handleFilterChange(columnKey, option)}
              >
                {columnKey === 'status' ? STATUS_MAP[option] : option}
              </MenuItem>
            ))}
          </Menu>
        </Dropdown>
      </Stack>
    );
  };

  // 處理編輯按鈕點擊
  const handleEditClick = (stock) => {
    setEditingStock(stock);
    setEditForm({
      status: stock.status || '',
      remark: stock.remark || ''
    });
    setEditModalOpen(true);
  };

  // 處理表單變更
  const handleFormChange = (field, value) => {
    setEditForm(prev => ({
      ...prev,
      [field]: value
    }));
  };

  // 處理保存
  const handleSave = async () => {
    try {
      setLoading(true);
      const response = await axios.put(`${API_BASE_URL}/api/stock/${editingStock.id}`, {
        status: editForm.status,
        remark: editForm.remark
      });

      if (response.data.success) {
        // 更新本地數據
        setStocks(prevStocks => 
          prevStocks.map(stock => 
            stock.id === editingStock.id 
              ? { ...stock, ...editForm }
              : stock
          )
        );
        setEditModalOpen(false);
      } else {
        setError(response.data.message || '更新失敗');
      }
    } catch (error) {
      console.error('更新股票信息失敗:', error);
      setError('更新失敗，請稍後再試');
    } finally {
      setLoading(false);
    }
  };

  // 處理更新股票清單
  const handleUpdateStockList = async () => {
    setUpdateLoading(true);
    setUpdateMessage(null);
    try {
      // 依序執行更新操作
      const responses = await Promise.all([
        // 更新上市股票
        axios.post(`${API_BASE_URL}/api/stock/import/2`),
        // 更新上櫃股票
        axios.post(`${API_BASE_URL}/api/stock/import/4`),
        // 更新興櫃股票
        axios.post(`${API_BASE_URL}/api/stock/import/5`)
      ]);

      // 計算總更新數量
      const importCount = responses.reduce((sum, response) => {
        return sum + (response.data.success ? response.data.count : 0);
      }, 0);

      // 更新狀態
      const statusResponse = await axios.post(`${API_BASE_URL}/api/stock/update-status`);
      const statusResult = statusResponse.data.data;

      // 重新獲取股票列表
      await fetchStocks();

      setUpdateMessage({
        type: 'success',
        content: `成功更新股票清單！新增 ${importCount} 支股票，更新 ${statusResult.update_count} 支股票資料`
      });
    } catch (error) {
      console.error('更新股票清單失敗:', error);
      setUpdateMessage({
        type: 'error',
        content: '更新股票清單失敗，請稍後再試'
      });
    } finally {
      setUpdateLoading(false);
    }
  };

  const sortedAndFilteredStocks = getSortedAndFilteredStocks();

  return (
    <Box 
      sx={{ 
        display: 'flex',
        flexDirection: 'column',
        height: 'calc(100vh - 60px)',
        p: 2,
      }}
    >
      <Stack 
        spacing={2} 
        sx={{ 
          flex: 1,
          minHeight: 0,
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        {/* 搜索和更新區域 */}
        <Stack 
          direction="row" 
          spacing={2} 
          sx={{ 
            flexShrink: 0,
            mb: 2,
            alignItems: 'center'
          }}
        >
          <Input
            placeholder="輸入關鍵字搜索 (股票代碼、名稱、產業...)"
            value={searchTerm}
            onChange={handleInputChange}
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                handleSearch();
              }
            }}
            startDecorator={<SearchRoundedIcon />}
            endDecorator={
              searchTerm && (
                <IconButton 
                  variant="plain" 
                  color="neutral" 
                  size="sm"
                  onClick={handleClearSearch}
                >
                  <ClearIcon />
                </IconButton>
              )
            }
            sx={{
              width: '400px',
              '--Input-decoratorChildHeight': '45px',
            }}
          />
          <Button
            startDecorator={<SearchRoundedIcon />}
            onClick={handleSearch}
            disabled={loading}
            sx={{
              height: '45px',
            }}
          >
            {loading ? <CircularProgress size="sm" variant="soft" /> : '搜尋'}
          </Button>
          <Button
            startDecorator={<RefreshIcon />}
            onClick={handleUpdateStockList}
            loading={updateLoading}
            loadingPosition="start"
            variant="outlined"
            color="neutral"
            sx={{
              height: '45px',
            }}
          >
            更新股票清單
          </Button>
          {updateMessage && (
            <Alert
              variant="soft"
              color={updateMessage.type === 'success' ? 'success' : 'danger'}
              endDecorator={
                <IconButton 
                  variant="soft" 
                  size="sm"
                  color={updateMessage.type === 'success' ? 'success' : 'danger'}
                  onClick={() => setUpdateMessage(null)}
                >
                  <ClearIcon />
                </IconButton>
              }
              sx={{ flex: 1 }}
            >
              {updateMessage.content}
            </Alert>
          )}
        </Stack>

        {error && (
          <Typography 
            color="danger" 
            sx={{ 
              p: 2,
              flexShrink: 0
            }}
          >
            {error}
          </Typography>
        )}

        <Sheet 
          variant="outlined" 
          sx={{ 
            flex: 1,
            minHeight: 0,
            overflow: 'hidden',
            display: 'flex',
            flexDirection: 'column'
          }}
        >
          <Box 
            sx={{ 
              overflow: 'auto',
              flex: 1,
              minHeight: 0
            }}
          >
            <Table 
              stickyHeader 
              hoverRow
              sx={{
                '--TableCell-height': '40px',
                '--TableHeader-height': '48px',
                '& thead th': {
                  backgroundColor: 'var(--joy-palette-background-level1)',
                  boxShadow: 'inset 0 -1px 0 var(--joy-palette-divider)',
                  cursor: 'pointer',
                  '&:hover': {
                    backgroundColor: 'var(--joy-palette-background-level2)',
                  }
                },
              }}
            >
              <thead>
                <tr>
                  <th style={{ width: '50px' }} onClick={() => handleSort('stk_no')}>
                    <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between">
                      代碼
                      {renderSortIcon('stk_no')}
                    </Stack>
                  </th>
                  <th style={{ width: '80px' }} onClick={() => handleSort('ticker')}>
                    <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between">
                      Ticker
                      {renderSortIcon('ticker')}
                    </Stack>
                  </th>
                  <th style={{ width: '80px' }} onClick={() => handleSort('region')}>
                    <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between">
                      地區
                      {renderSortIcon('region')}
                    </Stack>
                  </th>
                  <th style={{ width: '120px' }} onClick={() => handleSort('name')}>
                    <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between">
                      名稱
                      {renderSortIcon('name')}
                    </Stack>
                  </th>
                  <th style={{ width: '120px' }}>
                    {renderHeaderFilter('industry')}
                  </th>
                  <th style={{ width: '100px' }} onClick={() => handleSort('isin')}>
                    <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between">
                      ISIN
                      {renderSortIcon('isin')}
                    </Stack>
                  </th>
                  <th style={{ width: '90px' }} onClick={() => handleSort('market_date')}>
                    <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between">
                      上市日期
                      {renderSortIcon('market_date')}
                    </Stack>
                  </th>
                  <th style={{ width: '80px' }}>
                    {renderHeaderFilter('type')}
                  </th>
                  <th style={{ width: '60px' }} onClick={() => handleSort('cfi')}>
                    <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between">
                      CFI
                      {renderSortIcon('cfi')}
                    </Stack>
                  </th>
                  <th style={{ width: '60px' }}>
                    {renderHeaderFilter('status')}
                  </th>
                  <th style={{ width: '180px' }} onClick={() => handleSort('remark')}>
                    <Stack direction="row" spacing={1} alignItems="center" justifyContent="space-between">
                      備註
                      {renderSortIcon('remark')}
                    </Stack>
                  </th>
                  <th style={{ width: '60px' }}>
                    操作
                  </th>
                </tr>
              </thead>
              <tbody>
                {sortedAndFilteredStocks.map((stock) => (
                  <tr key={stock.id}>
                    <td>{stock.stk_no || '-'}</td>
                    <td>{stock.ticker || '-'}</td>
                    <td>{stock.region || '-'}</td>
                    <td>{stock.name || '-'}</td>
                    <td>{formatIndustry(stock.industry)}</td>
                    <td>{stock.isin || '-'}</td>
                    <td>{stock.market_date ? moment(stock.market_date).format('YYYY-MM-DD') : '-'}</td>
                    <td>{stock.type || '-'}</td>
                    <td>{stock.cfi || '-'}</td>
                    <td>{stock.status ? STATUS_MAP[stock.status] : '-'}</td>
                    <td>{stock.remark || '-'}</td>
                    <td>
                      <IconButton
                        variant="plain"
                        color="neutral"
                        size="sm"
                        onClick={() => handleEditClick(stock)}
                      >
                        <EditIcon />
                      </IconButton>
                    </td>
                  </tr>
                ))}
                {sortedAndFilteredStocks.length === 0 && !loading && (
                  <tr>
                    <td colSpan={12} style={{ textAlign: 'center', padding: '20px' }}>
                      {searchTerm || Object.values(filters).some(Boolean) ? '無符合條件的資料' : '無資料'}
                    </td>
                  </tr>
                )}
              </tbody>
            </Table>
          </Box>
        </Sheet>
      </Stack>

      {/* 編輯對話框 */}
      <Modal open={editModalOpen} onClose={() => setEditModalOpen(false)}>
        <ModalDialog>
          <ModalClose />
          <Typography level="h4" mb={2}>
            編輯股票信息
          </Typography>
          <Stack spacing={2}>
            <FormControl>
              <FormLabel>狀態</FormLabel>
              <Select
                value={editForm.status}
                onChange={(_, value) => handleFormChange('status', value)}
              >
                <Option value="1">已上市</Option>
                <Option value="0">下市</Option>
              </Select>
            </FormControl>
            <FormControl>
              <FormLabel>備註</FormLabel>
              <Textarea
                minRows={3}
                value={editForm.remark}
                onChange={(e) => handleFormChange('remark', e.target.value)}
              />
            </FormControl>
            <Button 
              loading={loading}
              onClick={handleSave}
            >
              保存
            </Button>
          </Stack>
        </ModalDialog>
      </Modal>
    </Box>
  );
};

export default StockList;