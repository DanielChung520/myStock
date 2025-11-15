import { Box, IconButton, Avatar, Menu, MenuItem, Divider, Typography } from '@mui/joy';
import { Person as PersonIcon, Settings as SettingsIcon, Logout as LogoutIcon, Home as HomeIcon, ArrowBack as ArrowBackIcon } from '@mui/icons-material';
import { useState } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import logo from '../assets/BioEngy1_v1_W.png';
import LanguageSelector from './LanguageSelector';
import { usePageTitle } from '../system/PageTitleContext';

const drawerWidth = 240;

function Header({ drawerOpen, currentPath }) {
  const navigate = useNavigate();
  const [anchorEl, setAnchorEl] = useState(null);
  const { user, logout } = useAuth();
  const [profileOpen, setProfileOpen] = useState(false);
  const [changePasswordOpen, setChangePasswordOpen] = useState(false);
  const { styles } = usePageTitle();  // 獲取樣式配置

  // 獲取當前語言設置
  const currentLanguage = localStorage.getItem('language') || 'cn';
  
  // 從localStorage獲取functionList並解析
  const functionList = JSON.parse(localStorage.getItem('functionList') || '[]');
  
  // 添加調試日誌
  console.log('Current Path:', currentPath);
  console.log('Function List:', functionList);
  
  // 根據路徑查找當前功能
  const getCurrentFunction = () => {
    // 添加調試日誌
    console.log('Searching for path:', currentPath);
    
    return functionList.find(func => {
      try {
        // 確保所有必要的值都存在
        if (!func || !func.route || !currentPath) {
          console.log('Invalid function or path:', func);
          return false;
        }
        
        console.log('Comparing route:', func.route, 'with currentPath:', currentPath);
        const normalizedPath = currentPath.startsWith('/') ? currentPath.slice(1) : currentPath;
        const normalizedRoute = func.route.startsWith('/') ? func.route.slice(1) : func.route;
        
        return normalizedPath.includes(normalizedRoute) || normalizedRoute.includes(normalizedPath);
      } catch (error) {
        console.error('Error comparing routes:', error);
        return false;
      }
    });
  };

  const currentFunction = getCurrentFunction();
  console.log('Current Function:', currentFunction);
  
  // 獲取本地化的標題
  const getLocalizedTitle = () => {
    if (!currentFunction) {
      console.log('No matching function found');
      return currentLanguage === 'cn' ? '未定義功能名稱' : 'Undefined Function Name';
    }
    const title = currentLanguage === 'cn' ? currentFunction.item_cn : currentFunction.item_en;
    console.log('Title:', title);
    return title;
  };

  // 判斷是否為頂層或二級功能
  const shouldShowHome = currentFunction ? (currentFunction.level === 1 || currentFunction.level === 2) : true;

  const handleMenuOpen = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const handleLogout = () => {
    logout();
    handleMenuClose();
    navigate('/');
  };

  const handleHomeClick = () => {
    // 如果是一級或二級功能，直接回到首頁
    navigate('/');
  };

  const handleBackClick = () => {
    // 如果是其他層級，則返回上一頁
    navigate(-1);
  };

  return (
    <Box
      component="header"
      sx={{
        position: 'fixed',
        top: 0,
        right: 0,
        left: { sm: `${drawerOpen ? 240 : 72}px` },
        height: 64,
        zIndex: 1100,
        backgroundColor: '#051423', // 固定的深色背景
        borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
        display: 'flex',
        alignItems: 'center',
        px: 2,
        transition: theme => theme.transitions.create(['margin', 'width'], {
          easing: theme.transitions.easing.sharp,
          duration: theme.transitions.duration.enteringScreen,
        }),
      }}
    >
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          gap: 1.5,
          flex: 1,
        }}
      >
        <img 
          src={logo} 
          alt="BioEngy Logo" 
          style={{
            height: '50px',
            width: 'auto'
          }}
        />
        <Typography 
          level="h4"
          sx={{
            color: '#ffffff',
            fontWeight: 'bold',
            fontFamily: 'Lato',
          }}
        >
          {getLocalizedTitle()}
        </Typography>
      </Box>

      <Box sx={{ 
        display: 'flex', 
        alignItems: 'center',
        gap: 2
      }}>
        <IconButton 
          variant="plain"
          onClick={shouldShowHome ? handleHomeClick : handleBackClick}
          sx={{
            color: '#ffffff',
            '&:hover': {
              backgroundColor: 'rgba(255, 255, 255, 0.1)',
            }
          }}
        >
          {shouldShowHome ? <HomeIcon /> : <ArrowBackIcon />}
        </IconButton>
        
        <LanguageSelector />
        
        <IconButton 
          variant="plain"
          onClick={handleMenuOpen}
          sx={{
            color: '#ffffff',
            '&:hover': {
              backgroundColor: 'rgba(255, 255, 255, 0.1)',
            }
          }}
        >
          <Avatar sx={{ bgcolor: 'primary.800' }}>
            {user?.username?.[0]?.toUpperCase() || 'U'}
          </Avatar>
        </IconButton>
      </Box>

      {/* 用戶菜單 */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleMenuClose}
        placement="bottom-end"
      >
        <MenuItem onClick={() => {
          handleMenuClose();
          setProfileOpen(true);
        }}>
          <PersonIcon />
          個人資料
        </MenuItem>
        <MenuItem onClick={() => {
          handleMenuClose();
          setChangePasswordOpen(true);
        }}>
          <SettingsIcon />
          變更密碼
        </MenuItem>
        <Divider />
        <MenuItem onClick={handleLogout} color="danger">
          <LogoutIcon />
          登出
        </MenuItem>
      </Menu>
    </Box>
  );
}

export default Header; 