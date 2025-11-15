import React, { useState, useEffect, lazy } from 'react';
import { 
  Box,
  Input,
  Table,
  Sheet,
  Button,
  IconButton,
  Typography,
  Chip,
  Dropdown,
  Menu,
  MenuButton,
  MenuItem,
} from '@mui/joy';
import AddIcon from '@mui/icons-material/Add';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import KeyboardArrowDown from '@mui/icons-material/KeyboardArrowDown';
import SearchRoundedIcon from '@mui/icons-material/SearchRounded';
import FunctionOperator from './FunctionOperator';
import '../../styles/tableStyles.css';
import { useFunctions } from '../../contexts/FunctionContext';

const KeyboardArrowDownIcon = lazy(() => import('@mui/icons-material/KeyboardArrowDown'));

const FunctionList = () => {
  const [functions, setFunctions] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [sortDirection, setSortDirection] = useState('asc');
  const [sortBy, setSortBy] = useState('no');
  const [isOperatorOpen, setOperatorOpen] = useState(false);
  const [currentFunction, setCurrentFunction] = useState(null);
  const { refreshFunctions: refreshSidebarFunctions } = useFunctions();

  const fetchFunctions = async () => {
    try {
      const response = await fetch('/api/system/function');
      if (!response.ok) {
        throw new Error('Failed to fetch functions');
      }
      const data = await response.json();
      setFunctions(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error('Error fetching functions:', error);
      setFunctions([]);
    }
  };

  useEffect(() => {
    fetchFunctions();
  }, []);

  const handleSearchChange = (event) => {
    setSearchTerm(event.target.value);
  };

  const handleSortRequest = (property) => {
    const isAsc = sortBy === property && sortDirection === 'asc';
    setSortDirection(isAsc ? 'desc' : 'asc');
    setSortBy(property);
  };

  const filteredFunctions = functions.filter((func) => {
    const searchTermLower = searchTerm.toLowerCase();
    
    return (
      (func.no?.toString() || '').includes(searchTerm) || // 編號
      (func.module?.toLowerCase() || '').includes(searchTermLower) || // 模組
      (func.item_cn?.toLowerCase() || '').includes(searchTermLower) || // 中文名稱
      (func.item_en?.toLowerCase() || '').includes(searchTermLower) || // 英文名稱
      (func.route?.toLowerCase() || '').includes(searchTermLower) || // 路由
      (func.icon?.toLowerCase() || '').includes(searchTermLower) // 圖標
    );
  });

  const sortedFunctions = filteredFunctions.sort((a, b) => {
    if (sortDirection === 'asc') {
      return a[sortBy] < b[sortBy] ? -1 : 1;
    } else {
      return a[sortBy] > b[sortBy] ? -1 : 1;
    }
  });

  const handleEdit = (uid) => {
    const functionToEdit = functions.find(func => func.uid === uid);
    setCurrentFunction(functionToEdit);
    setOperatorOpen(true); // 打開編輯對話框
  };

  const handleDelete = async (uid) => {
    const functionToDelete = functions.find(func => func.uid === uid);
    
    // 檢查是否有路由
    const hasRoute = functionToDelete?.route && functionToDelete.route.trim() !== '';
    
    // 確認對話框的標題和內容
    const title = hasRoute ? 
      `警告：此功能包含路由 "${functionToDelete.route}"` : 
      '確認刪除';
      
    const confirmMessage = `確定要刪除 "${functionToDelete?.item_cn}" 功能嗎？`;

    // 使用自定義確認對話框
    if (window.confirm(`${title}\n${confirmMessage}`)) {
      try {
        const response = await fetch(`/api/system/function/${uid}`, {
          method: 'DELETE',
          headers: {
            'Content-Type': 'application/json'
          }
        });

        if (response.ok) {
          // 刪除成功，更新列表
          setFunctions(functions.filter(func => func.uid !== uid));
          console.log('功能刪除成功');
        } else {
          const errorData = await response.json();
          console.error('刪除功能失敗:', errorData);
          alert('刪除功能失敗: ' + (errorData.message || '未知錯誤'));
        }
      } catch (error) {
        console.error('刪除功能時發生錯誤:', error);
        alert('刪除功能時發生錯誤: ' + error.message);
      }
    }
  };

  const handleAddFunction = () => {
    setCurrentFunction(null); // 清空當前功能資料以便新增
    setOperatorOpen(true); // 打開新增對話框
  };

  const handleOpenOperator = (functionData) => {
    setCurrentFunction(functionData);
    setOperatorOpen(true);
  };

  const handleCloseOperator = () => {
    setCurrentFunction(null);
    setOperatorOpen(false);
  };

  const handleSaveFunction = (functionData) => {
    fetchFunctions(); // 現在可以訪問到 fetchFunctions
    handleCloseOperator();
  };

  const handleSyncFunctions = async () => {
    try {
      localStorage.removeItem('functionList');
      
      await fetchFunctions();
      
      await refreshSidebarFunctions();
      
      alert('功能列表同步成功！');
    } catch (error) {
      console.error('同步功能列表時發生錯誤:', error);
      alert('同步失敗: ' + (error.message || '未知錯誤'));
    }
  };

  const getTypeLabel = (type) => {
    switch (type) {
      case 'f':
        return '功能';
      case 'sf':
        return '附屬功能';
      default:
        return type;
    }
  };

  const SortButton = ({ column, label }) => (
    <MenuButton
      variant="plain"
      size="sm"
      sx={{ 
        gap: 1,
        '&:hover': { bgcolor: 'transparent' }
      }}
    >
      {label}
      <KeyboardArrowDownIcon 
        sx={{ 
          transform: sortBy === column && sortDirection === 'desc' ? 'rotate(180deg)' : 'none',
          transition: '0.2s',
        }}
      />
    </MenuButton>
  );

  return (
    <div className="accounts-table-container">
      <Box sx={{ 
        display: 'flex', 
        alignItems: 'center', 
        gap: 2, 
        mb: 2 
      }}>
        <Input
          size="sm"
          placeholder="搜索功能..."
          startDecorator={<SearchRoundedIcon />}
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          sx={{ width: '50%' }}
        />
        
        <Box sx={{ 
          display: 'flex', 
          gap: 1, 
          ml: 'auto' 
        }}>
          <Button
            size="sm"
            startDecorator={<AddIcon />}
            onClick={handleAddFunction}
          >
            新增功能
          </Button>

          <Button
            size="sm"
            variant="soft"
            color="neutral"
            onClick={handleSyncFunctions}
            startDecorator={
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="20"
                height="20"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38" />
              </svg>
            }
          >
            同步清單
          </Button>
        </Box>
      </Box>

      <div className="accounts-table-wrapper">
        <Table
          stickyHeader
          hoverRow
          className="accounts-table function-list-table"
        >
          <thead>
            <tr>
              <th style={{ width: 80 }}>
                <Dropdown>
                  <SortButton 
                    column="no" 
                    label="編號" 
                    sx={{ color: 'inherit' }}
                  />
                  <Menu placement="bottom-start" size="sm">
                    <MenuItem onClick={() => handleSortRequest('no')}>
                      升序排列
                    </MenuItem>
                    <MenuItem onClick={() => handleSortRequest('no')}>
                      降序排列
                    </MenuItem>
                  </Menu>
                </Dropdown>
              </th>
              <th>
                <Dropdown>
                  <SortButton column="module" label="模組" />
                  <Menu placement="bottom-start" size="sm">
                    <MenuItem onClick={() => handleSortRequest('module')}>
                      升序排列
                    </MenuItem>
                    <MenuItem onClick={() => handleSortRequest('module')}>
                      降序排列
                    </MenuItem>
                  </Menu>
                </Dropdown>
              </th>
              <th>
                <Dropdown>
                  <SortButton column="item_cn" label="名稱-中文" />
                  <Menu placement="bottom-start" size="sm">
                    <MenuItem onClick={() => handleSortRequest('item_cn')}>
                      升序排列
                    </MenuItem>
                    <MenuItem onClick={() => handleSortRequest('item_cn')}>
                      降序排列
                    </MenuItem>
                  </Menu>
                </Dropdown>
              </th>
              <th>
                <Typography level="body-sm">名稱-英文</Typography>
              </th>
              <th>
                <Typography level="body-sm">類型</Typography>
              </th>
              <th>
                <Typography level="body-sm">路由</Typography>
              </th>
              <th>
                <Typography level="body-sm">功能層級</Typography>
              </th>
              <th>
                <Typography level="body-sm">圖標</Typography>
              </th>
              <th>
                <Typography level="body-sm">操作</Typography>
              </th>
            </tr>
          </thead>
          <tbody>
            {sortedFunctions.map((func) => (
              <tr key={func.uid}>
                <td>
                  <Typography level="body-sm">{func.no}</Typography>
                </td>
                <td>
                  <Typography level="body-sm">{func.module}</Typography>
                </td>
                <td>
                  <Typography level="body-sm">{func.item_cn}</Typography>
                </td>
                <td>
                  <Typography level="body-sm">{func.item_en}</Typography>
                </td>
                <td>
                  <Chip
                    size="sm"
                    variant="soft"
                    color={func.type === 'f' ? 'primary' : 'neutral'}
                  >
                    {getTypeLabel(func.type)}
                  </Chip>
                </td>
                <td>
                  <Typography level="body-sm">{func.route}</Typography>
                </td>
                <td>
                  <Typography level="body-sm">{func.level}</Typography>
                </td>
                <td>
                  <Typography level="body-sm">{func.icon}</Typography>
                </td>
                <td>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <IconButton
                      size="sm"
                      variant="plain"
                      color="neutral"
                      onClick={() => handleEdit(func.uid)}
                    >
                      <EditIcon />
                    </IconButton>
                    <IconButton
                      size="sm"
                      variant="plain"
                      color="danger"
                      onClick={() => handleDelete(func.uid)}
                      sx={{
                        '&:hover': {
                          backgroundColor: 'rgba(255, 0, 0, 0.1)',
                        }
                      }}
                    >
                      <DeleteIcon />
                    </IconButton>
                  </Box>
                </td>
              </tr>
            ))}
          </tbody>
        </Table>
      </div>

      <FunctionOperator
        open={isOperatorOpen}
        onClose={handleCloseOperator}
        functionData={currentFunction}
        onSave={handleSaveFunction}
        existingFunctions={functions}
      />
    </div>
  );
};

export default FunctionList;
