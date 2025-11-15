import { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  Sheet,
  List,
  ListItem,
  ListItemButton,
  ListItemContent,
  ListItemDecorator,
  IconButton,
  Divider,
  Typography,
  Box,
  Button,
  useColorScheme
} from '@mui/joy';
import MenuRoundedIcon from '@mui/icons-material/MenuRounded';
import HomeRoundedIcon from '@mui/icons-material/HomeRounded';
import ExpandLessIcon from '@mui/icons-material/ExpandLess';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import CircleIcon from '@mui/icons-material/Circle';
import DarkModeRoundedIcon from '@mui/icons-material/DarkModeRounded';
import LightModeRoundedIcon from '@mui/icons-material/LightModeRounded';
import { useFunctions } from '../../contexts/FunctionContext';
import * as MuiIcons from '@mui/icons-material';
import { usePageTitle } from './PageTitleContext';

const getIconComponent = (iconName) => {
  if (!iconName) return CircleIcon;
  
  const formattedIconName = iconName
    .split('_')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join('');

  return MuiIcons[formattedIconName] || CircleIcon;
};

// 首先定義按鈕樣式
const buttonStyles = {
  display: 'flex',
  alignItems: 'center',
  width: '100%',
  gap: 1,
  padding: '8px 16px',
  transition: 'all 0.2s ease',
  '&:hover': {
    backgroundColor: 'rgba(255, 255, 255, 0.1)',
  }
};

function MenuItem({ item, level = 0, drawerOpen, handleDrawerToggle }) {
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const { setPageTitle } = usePageTitle();

  const IconComponent = item.icon ? getIconComponent(item.icon) : CircleIcon;

  const handleClick = () => {
    if (item.children && item.children.length > 0) {
      setOpen(!open);
    } else if (item.route) {
      const routePath = `/app/${item.route}`;
      // 更新頁面標題
      setPageTitle(item.text);
      
      // 檢查是否需要自動收攏
      const autoCollapsePaths = [
        '/app/business/SalesForecast',
        '/app/Maps/GlobalMaps'
      ];
      
      if (autoCollapsePaths.includes(routePath) && drawerOpen) {
        handleDrawerToggle();
      }
      
      console.log('Navigating to:', routePath);
      navigate(routePath);
    }
  };

  const isSelected = item.route && 
    location.pathname === `/app/${item.route}`;

  const handleIconClick = (e) => {
    e.stopPropagation(); // 防止触发 ListItemButton 的点击事件
    if (!drawerOpen && item.children && item.children.length > 0) {
      handleDrawerToggle(); // 展开 Sidebar
      setOpen(true); // 展开 List group
    }
  };

  return (
    <>
      <ListItem nested key={item.id}>
        <ListItemButton 
          onClick={handleClick}
          selected={isSelected}
          sx={{ 
            ...buttonStyles,
            borderRadius: 'sm',
            fontWeight: isSelected ? 'lg' : 'normal',
          }}
        >
          <ListItemDecorator onClick={handleIconClick} sx={{ color: '#fff !important' }}>
            <IconComponent sx={{ color: 'inherit' }} />
          </ListItemDecorator>
          {drawerOpen && (
            <ListItemContent>
              {item.text}
            </ListItemContent>
          )}
          {item.children && drawerOpen && (
            <ExpandMoreIcon
              sx={{
                transform: open ? 'rotate(-180deg)' : 'rotate(0)',
                transition: '0.2s',
              }}
            />
          )}
        </ListItemButton>
        
        {item.children && drawerOpen && open && (
          <List sx={{ gap: 0.5 }}>
            {item.children.map((child) => (
              <ListItem key={child.id}>
                <ListItemButton
                  sx={{ pl: 6 }}
                  onClick={() => {
                    if (child.route) {
                      const routePath = `/app/${child.route}`;
                      // 检查是否需要自动收拢
                      const autoCollapsePaths = [
                        '/app/business/SalesForecast',
                        '/app/Maps/GlobalMaps'
                      ];
                      
                      if (autoCollapsePaths.includes(routePath) && drawerOpen) {
                        handleDrawerToggle();
                      }
                      
                      navigate(routePath);
                    }
                  }}
                >
                  <ListItemContent>{child.text}</ListItemContent>
                </ListItemButton>
              </ListItem>
            ))}
          </List>
        )}
      </ListItem>
    </>
  );
}

function ColorSchemeToggle() {
  const { mode, setMode } = useColorScheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return <IconButton size="sm" variant="outlined" color="primary" />;
  }

  return (
    <IconButton
      id="toggle-mode"
      size="sm"
      variant="outlined"
      color="primary"
      onClick={() => {
        if (mode === 'light') {
          setMode('dark');
        } else {
          setMode('light');
        }
      }}
    >
      {mode === 'light' ? <DarkModeRoundedIcon /> : <LightModeRoundedIcon />}
    </IconButton>
  );
}

function Sidebar({ open, handleDrawerToggle }) {
  const { menuItems, loading, error } = useFunctions();
  const navigate = useNavigate();
  const location = useLocation();
  const { mode } = useColorScheme();
  
  // 添加一個過濾函數
  const filterAllowedItems = (items) => {
    return items.filter(item => {
      // 檢查項目是否以 A 或 X 開頭
      const isAllowed = item.no && (item.no.startsWith('A') || item.no.startsWith('X'));
      
      // 如果有子項目，遞迴過濾
      if (item.children && item.children.length > 0) {
        const filteredChildren = filterAllowedItems(item.children);
        item.children = filteredChildren;
        // 如果過濾後沒有子項目且自身不符合條件，則不顯示
        return isAllowed || filteredChildren.length > 0;
      }
      
      return isAllowed;
    });
  };

  // 過濾 menuItems
  const filteredMenuItems = filterAllowedItems(menuItems || []);

  return (
    <Sheet
      className="Sidebar"
      sx={{
        position: { xs: 'fixed', md: 'sticky' },
        transform: {
          xs: open ? 'translateX(0)' : 'translateX(-100%)',
          md: 'none',
        },
        transition: 'transform 0.2s, width 0.2s',
        zIndex: 100,
        height: '100dvh',
        width: open ? '240px' : '72px',
        top: 0,
        p: 2,
        flexShrink: 0,
        display: 'flex',
        flexDirection: 'column',
        gap: 2,
        borderRight: '1px solid',
        borderColor: 'divider',
        backgroundColor: 'rgba(5, 20, 35, 0.9) !important',
        backdropFilter: 'blur(20px)',
        '& .MuiTypography-root': {
          color: '#ffffff',
        },
        '& .MuiIconButton-root': {
          color: '#fff !important',
          borderColor: 'rgba(255, 255, 255, 0.3) !important',
        },
        '& .MuiListItemButton-root': {
          color: '#fff !important',
          '&:hover': {
            bgcolor: 'rgba(255, 255, 255, 0.1)',
          },
          '&.Mui-selected': {
            bgcolor: 'rgba(255, 255, 255, 0.15)',
            '&:hover': {
              bgcolor: 'rgba(255, 255, 255, 0.2)',
            },
          },
        },
        '& .MuiDivider-root': {
          borderColor: 'rgba(255, 255, 255, 0.1)',
        },
        '& .MuiSvgIcon-root': {
          color: '#fff !important',
        },
        '& .MuiListItemDecorator-root': {
          color: '#fff !important',
        }
      }}
    >
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <IconButton
            variant="soft"
            color="primary"
            onClick={handleDrawerToggle}
            sx={{
              backgroundColor: mode === 'light' ? 'rgba(255, 255, 255, 0.03)' : 'transparent',
              '& .MuiSvgIcon-root': {
                color: '#ffffff',
              },
              '&:hover': {
                backgroundColor: mode === 'light' ? 'rgba(255, 255, 255, 0.2)' : 'rgba(255, 255, 255, 0.1)',
              }
            }}
          >
            <MenuRoundedIcon />
          </IconButton>
          {open && (
            <Typography level="title-lg">
              系統管理
            </Typography>
          )}
        </Box>
        {open && <ColorSchemeToggle />}
      </Box>
      
      <Divider />
      
      <List
        size="sm"
        sx={{
          '--ListItem-radius': '8px',
          '--List-gap': '4px',
          overflowY: 'auto',
          flexGrow: 1,
        }}
      >
        {filteredMenuItems.map((item) => (
          <MenuItem 
            key={item.id} 
            item={item} 
            drawerOpen={open}
            handleDrawerToggle={handleDrawerToggle}
          />
        ))}
      </List>
    </Sheet>
  );
}

export default Sidebar; 