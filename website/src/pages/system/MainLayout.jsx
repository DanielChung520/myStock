import { useState, useEffect } from 'react';
import { Outlet, useLocation, matchPath, useNavigate } from 'react-router-dom';
import { 
  Box,
  Typography,
  Input,
  IconButton,
  Button,
  Badge,
  Avatar,
  Dropdown,
  Menu,
  MenuButton,
  MenuItem,
  ListDivider,
  Tooltip,
  useColorScheme
} from '@mui/joy';
import SearchRoundedIcon from '@mui/icons-material/SearchRounded';
import AccountCircleRoundedIcon from '@mui/icons-material/AccountCircleRounded';
import EmailRoundedIcon from '@mui/icons-material/EmailRounded';
import NotificationsRoundedIcon from '@mui/icons-material/NotificationsRounded';
import SettingsRoundedIcon from '@mui/icons-material/SettingsRounded';
import HomeRoundedIcon from '@mui/icons-material/HomeRounded';
import Sidebar from './Sidebar';
import { useAuth } from '../../contexts/AuthContext';
import { useFunction } from '../../contexts/FunctionContext';
import { saveUserState } from '../../utils/localStorage';
import { usePageTitle } from './PageTitleContext';
import bgLight from '@assets/bgLight.jpg';
import bgDark from '@assets/bgDark.png';
import DarkModeIcon from '@mui/icons-material/DarkMode';
import LightModeIcon from '@mui/icons-material/LightMode';
import SettingsBrightnessIcon from '@mui/icons-material/SettingsBrightness';
// import { emptyTitle } from '../../config/emptyStates';

// 新增一個自定義的 IconButton 組件
function HeaderIconButton({ children, title, onClick }) {
  const { mode } = useColorScheme();
  return (  
    <Tooltip title={title} variant="soft" size="sm">
      <IconButton
        size="sm"
        variant="plain" 
        sx={(theme) => ({
          width: '32px',
          height: '32px',
          borderRadius: 'sm',
          color: mode === 'light' ? '#fff' : 'var(--joy-palette-text-primary)',
          '&:hover': {
            backgroundColor: mode === 'light' 
              ? 'rgba(255, 255, 255, 0.1)' 
              : 'var(--joy-palette-background-level1)',
          },
        })}
        onClick={onClick}
      >
        {children}
      </IconButton>
    </Tooltip>
  );
}

const ThemeToggle = () => {
  const { mode, setMode } = useColorScheme();

  const handleToggle = () => {
    if (mode === 'light') {
      setMode('dark');
    } else if (mode === 'dark') {
      setMode('system');
    } else {
      setMode('light');
    }
  };

  return (
    <IconButton 
      onClick={handleToggle}
      variant="outlined"
      sx={{
        color: mode === 'light' ? '#fff' : 'var(--joy-palette-text-primary)',
        borderColor: mode === 'light' ? 'rgba(255, 255, 255, 0.3)' : 'var(--joy-palette-divider)',
        '&:hover': {
          backgroundColor: mode === 'light' 
            ? 'rgba(255, 255, 255, 0.1)' 
            : 'var(--joy-palette-background-level1)',
          borderColor: mode === 'light' 
            ? '#fff' 
            : 'var(--joy-palette-primary-500)',
        },
      }}
    >
      {mode === 'light' ? (
        <LightModeIcon sx={{ color: 'inherit' }} />
      ) : mode === 'dark' ? (
        <DarkModeIcon sx={{ color: 'inherit' }} />
      ) : (
        <SettingsBrightnessIcon sx={{ color: 'inherit' }} />
      )}
    </IconButton>
  );
};

function MainLayout() {
  console.log('MainLayout rendering...'); // 添加渲染日誌

  const [drawerOpen, setDrawerOpen] = useState(() => {
    const saved = localStorage.getItem('sidebarState');
    return saved ? JSON.parse(saved) : true;
  });
  const [searchValue, setSearchValue] = useState('');
  const location = useLocation();
  const { isAuthenticated, isLoading, user } = useAuth();
  const { selectedModule, functionList } = useFunction();
  const { pageTitle, setPageTitle, styles } = usePageTitle();
  const { mode } = useColorScheme();
  const navigate = useNavigate();

  // 需要自动收起侧边栏的功能路径列表
  const autoCollapsePaths = [
    '/app/business/SalesForecast',
    '/app/business/WebStore',  // 销售预测页面
    '/app/Maps/GlobalMaps'          // 其他需要收起的功能路径
  ];

  // 從 localStorage 獲取功能列表
  const getLocalFunctionList = () => {
    try {
      return JSON.parse(localStorage.getItem('functionList') || '[]');
    } catch (error) {
      console.error('Error parsing functionList from localStorage:', error);
      return [];
    }
  };

  // 根據當前路徑獲取功能標題
  const getPageTitle = () => {
    // 如果是根路徑，返回首頁
    if (location.pathname === '/') {
      return '首頁';
    }

    // 從當前路徑中提取功能路徑
    const currentPath = location.pathname.replace('/app/', '');
    console.log('Current path:', currentPath);

    // 優先使用 context 中的 functionList，如果沒有則使用 localStorage 中的
    const allFunctions = functionList?.length > 0 ? functionList : getLocalFunctionList();
    console.log('Available functions:', allFunctions);

    // 在功能列表中查找匹配的功能
    const currentFunction = allFunctions.find(func => {
      // 檢查路由匹配
      if (func.route) {
        return currentPath.toLowerCase() === func.route.toLowerCase();
      }
      return false;
    });

    console.log('Found function:', currentFunction);

    // 如果找到匹配的功能，返回其名稱
    if (currentFunction) {
      return currentFunction.item_cn || currentFunction.item_en || '';
    }

    // 如果沒有找到完全匹配，嘗試查找部分匹配
    const partialMatch = allFunctions.find(func => {
      if (func.route) {
        return currentPath.toLowerCase().startsWith(func.route.toLowerCase());
      }
      return false;
    });

    if (partialMatch) {
      return partialMatch.item_cn || partialMatch.item_en || '';
    }

    return currentFunction?.name || '未命名頁面'; // 確保返回字符串
  };

  // 新增：路由变化时自动收起侧边栏
  useEffect(() => {
    const shouldCollapse = autoCollapsePaths.some(path => 
      location.pathname.startsWith(path)
    );
    
    if (shouldCollapse) {
      setDrawerOpen(false);
    } else {
      // 恢复用户之前的状态
      const savedState = localStorage.getItem('sidebarState');
      setDrawerOpen(savedState ? JSON.parse(savedState) : true);
    }
  }, [location.pathname]);

  // 監聽路由變化，更新頁面標題
  useEffect(() => {
    const title = getPageTitle();
    console.log('Setting page title to:', title);
    setPageTitle(title);
  }, [location.pathname, functionList, setPageTitle]);

  // 添加調試日誌
  useEffect(() => {
    console.log('Selected Module:', selectedModule);
  }, [selectedModule]);

  const isTopLevel = location.pathname === '/'; // 判斷是否為頂層頁面

  const handleDrawerToggle = () => {
    const newState = !drawerOpen;
    setDrawerOpen(newState);
    localStorage.setItem('sidebarState', JSON.stringify(newState));
  };

  // 監聽路由變化
  useEffect(() => {
    if (user && user.username) {
      saveUserState(user.username, location.pathname);
    }
    console.log('Current pathname:', location.pathname);
    console.log('Current function title:', getPageTitle());
  }, [location.pathname, user, functionList]);

  const handleHomeClick = () => {
    navigate('/');
  };

  // 檢查登入狀態
  useEffect(() => {
    if (!isLoading && !isAuthenticated) {  // 只在驗證完成後才檢查
      navigate('/login');
    }
  }, [isAuthenticated, isLoading, navigate]);

  // 如果還在驗證中，顯示載入狀態
  if (isLoading) {
    return null;  // 或者顯示載入動畫
  }

  return (
    <Box sx={{ display: 'flex' }}>
      <Sidebar 
        open={drawerOpen} 
        handleDrawerToggle={handleDrawerToggle} 
      />
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          width: { md: `calc(100% - ${drawerOpen ? 240 : 72}px)` },
          transition: 'width 0.2s ease-in-out',
          minHeight: '100vh',
          backgroundImage: mode === 'light' ? `url(${bgLight})` : `url(${bgDark})`,
          backgroundSize: 'cover',
          backgroundPosition: 'center',
          backgroundRepeat: 'no-repeat',
          backgroundAttachment: 'fixed',
        }}
      >
        <Box
          component="header"
          sx={{
            ...styles.header,
            backdropFilter: 'blur(20px) !important',
            px: 1.5,
            py: 1,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 2,
            minHeight: '48px',
            backgroundColor: mode === 'light' 
              ? 'rgba(0, 0, 0, 0.72)'
              : 'var(--joy-palette-background-surface)',
            color: mode === 'light' ? '#fff' : 'inherit',
            borderBottom: mode === 'light' 
              ? '1px solid rgba(255, 255, 255, 0.12)' 
              : '1px solid var(--joy-palette-divider)',
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            {/* 添加首页按钮 */}
            <HeaderIconButton 
              title="首頁"
              onClick={handleHomeClick}
            >
              <HomeRoundedIcon sx={{ 
                fontSize: '1.5rem',
                color: mode === 'light' ? '#fff' : 'inherit' 
              }} />
            </HeaderIconButton>

            <Typography 
              level="h4" 
              component="h1"
              sx={{ 
                ...styles.title,
                fontSize: 'xl',
                fontWeight: 500,
                letterSpacing: 0.5,
                opacity: 0.85,
                color: mode === 'light' ? '#fff' : 'inherit',
              }}
            >
              {getPageTitle() || '未命名'}
            </Typography>
          </Box>

          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2,mt:1 }}>
            {/* 搜尋框 */}
            <Input
              size="sm"
              variant="outlined"
              placeholder="搜尋..."
              startDecorator={<SearchRoundedIcon />}
              value={searchValue}
              onChange={(e) => setSearchValue(e.target.value)}
              sx={{
                minWidth: 200,
                height: '32px',
                borderRadius: 'sm',
                display: { xs: 'none', md: 'flex' },
                fontSize: 'sm',
                '& .MuiInput-input': {
                  color: mode === 'light' ? '#fff' : 'inherit',
                  py: 0.5,
                },
                '& .MuiInput-placeholder': {
                  color: mode === 'light' ? 'rgba(255, 255, 255, 0.7)' : 'inherit',
                },
              }}
            />

            {/* 消息通知 */}
            <HeaderIconButton title="消息">
              <Badge 
                badgeContent={4} 
                color="danger"
                size="sm"
                sx={{ 
                  '& .MuiBadge-badge': {
                    fontSize: '10px',
                    height: '16px',
                    minWidth: '16px',
                  }
                }}
              >
                <EmailRoundedIcon sx={{ 
                  fontSize: '1.1rem',
                  color: mode === 'light' ? '#fff' : 'inherit' 
                }} />
              </Badge>
            </HeaderIconButton>

            {/* 系統通知 */}
            <HeaderIconButton title="通知">
              <Badge 
                badgeContent={2} 
                color="danger"
                size="sm"
                sx={{ 
                  '& .MuiBadge-badge': {
                    fontSize: '10px',
                    height: '16px',
                    minWidth: '16px',
                  }
                }}
              >
                <NotificationsRoundedIcon sx={{ 
                  fontSize: '1.1rem',
                  color: mode === 'light' ? '#fff' : 'inherit' 
                }} />
              </Badge>
            </HeaderIconButton>

            {/* 用戶頭像和下拉選單 */}
            <Dropdown>
              <>
                <MenuButton
                  variant="plain"
                  size="sm"
                  sx={(theme) => ({ 
                    gap: 1,
                    width: '32px', 
                    height: '32px',
                    p: 0,
                    borderRadius: 'sm',
                    color: 'var(--joy-palette-text-primary)',
                    '&:hover': {
                      backgroundColor: 'var(--joy-palette-background-level1)',
                    },
                  })}
                >
                  <Avatar
                    size="sm"
                    variant="plain"
                    src={user?.avatar}
                    alt={user?.username || ''}
                    sx={{ 
                      width: '28px', 
                      height: '28px',
                      fontSize: 'sm',
                    }}
                  >
                    {!user?.avatar && <AccountCircleRoundedIcon sx={{ fontSize: '1.1rem' }} />}
                  </Avatar>
                </MenuButton>
                <Menu
                  placement="bottom-end"
                  size="sm"
                  sx={{ 
                    minWidth: 160,
                    '--ListItem-minHeight': '32px',
                    '--ListItemDecorator-size': '28px',
                    fontSize: 'sm',
                    backgroundColor: 'var(--joy-palette-background-surface)',
                    '& .MuiMenuItem-root': {
                      color: mode === 'light' ? '#fff' : 'var(--joy-palette-text-primary)',
                    },
                  }}
                >
                  {user ? (
                    <>
                      <MenuItem>
                        <Avatar
                          size="sm"
                          sx={{ width: 24, height: 24 }}
                        >
                          {user.nickname?.[0]}
                        </Avatar>
                        <Typography level="title-sm">
                          {user.user_id}
                        </Typography>
                      </MenuItem>
                      <MenuItem sx={{ml:4, color: 'inherit'}}>個人資料</MenuItem>
                      <MenuItem sx={{ml:4}}>我的設置</MenuItem>
                      <ListDivider />
                    </>
                  ) : (
                    <span style={{color: mode === 'light' ? '#fff' : 'inherit'}}>未登錄</span>
                  )}
                  <MenuItem color="danger" sx={{justifyContent:'center'}}>登出</MenuItem>
                </Menu>
              </>
            </Dropdown>

            {/* 設置按鈕 */}
            <HeaderIconButton title="設置">
              <SettingsRoundedIcon sx={{ 
                fontSize: '1.1rem',
                color: mode === 'light' ? '#fff' : 'inherit' 
              }} />
            </HeaderIconButton>

            <ThemeToggle />
          </Box>
        </Box>
        
        <Box sx={{ p: 0.5 }}>
          <Outlet />
        </Box>
      </Box>
    </Box>
  );
}

export default MainLayout; 