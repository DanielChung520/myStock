import { useState, useEffect, lazy, Suspense, useRef } from 'react';
import {
  Box,
  Sheet,
  Typography,
  List,
  ListItem,
  ListItemButton,
  CircularProgress,
  Modal,
  ModalDialog,
  ModalClose,
  Button,
  Alert,
  Select,
  Option,
  FormControl,
  FormLabel,
  Input,
  IconButton,
  Switch,
  Slider,
  ButtonGroup,
  Radio,
  RadioGroup
} from '@mui/joy';
import mapDataService from './mapDataService';
import { useDynamicRoute } from '../system/DynamicRoute';
import Region from './Region';
import CompMap from './CompMap';
import OrgChart from '../business/OrgChart'
import TextureIcon from '@mui/icons-material/Texture';
import DraggableWindow from '../component/DraggableWindow';
import { useColorScheme, useTheme } from '@mui/joy/styles';
import WorkspacesIcon from '@mui/icons-material/Workspaces';
import { useOrg } from '../../contexts/OrgContext';
import CardHeader from '../component/CardHeader';
import OpenWithIcon from '@mui/icons-material/OpenWith';
import BarLine from '../business/BarLine';
import { 
  monthlySales, 
  greaterChinaSales, 
  northAmericaSales,
  regionSalesRatio,
  recentWeeksSales,
  regionColors 
} from '../business/salesPerformance';
import RegionRatioChart from '../business/RegionRatioChart';
import WeeklySalesChart from '../business/WeeklySalesChart';
import OrgChartMenu from './OrgChartMenu';
import React from 'react';
import PropTypes from 'prop-types';
import '../../../public/maplibre/maplibre-gl.css';

/* global maplibregl */

// 轉換 API 數據為組織架構樹形結構
const transformOrgData = (data) => {
  if (!data) {
    console.warn('No data to transform');
    return null;
  }
  
  // 檢查是否是 API 響應格式
  const orgData = data.data || data;
  
  return {
    name: orgData.name_cn || orgData.name,
    title: orgData.org_code,
    type: orgData.type,
    info: {
      region: orgData.region,
      leader: orgData.leader
    },
    children: Array.isArray(orgData.children) 
      ? orgData.children.map(child => ({
          name: child.name_cn || child.name,
          title: child.org_code,
          type: child.type,
          info: {
            region: child.region,
            leader: child.leader
          },
          children: Array.isArray(child.children) 
            ? child.children.map(grandChild => transformOrgData(grandChild))
            : []
        }))
      : []
  };
};

// 修改卡片數據
const cardData = [
  { 
    title: '全球銷售總額', 
    value: {
      prefix: '$',
      number: '66,790.8',
      unit: '萬'
    },
    growth: '+12.3%',
    colors: {
      light: 'primary.500',
      dark: 'primary.700'
    },
    chartData: monthlySales
  },
  { 
    title: '大中華銷售總額', 
    value: {
      prefix: '$',
      number: '35,826.8',
      unit: '萬'
    },
    growth: '+8.7%',
    colors: {
      light: 'success.500',
      dark: 'success.700'
    },
    chartData: greaterChinaSales
  },
  { 
    title: '北美銷售總額', 
    value: {
      prefix: '$',
      number: '42,569.9',
      unit: '萬'
    },
    growth: '+15.2%',
    colors: {
      light: 'warning.500',
      dark: 'warning.700'
    },
    chartData: northAmericaSales
  },
  { 
    title: '區域銷售佔比', 
    value: {
      number: '5',
      unit: '個主要市場'
    },
    growth: '+5.4%',
    colors: {
      light: 'info.500',
      dark: 'info.700'
    },
    chartData: regionSalesRatio
  },
  { 
    title: '四周銷售趨勢', 
    value: {
      prefix: '$',
      number: '1,282.5',
      unit: '萬'
    },
    growth: '+10.1%',
    colors: {
      light: 'neutral.500',
      dark: 'neutral.700'
    },
    chartData: recentWeeksSales
  }
];

const GlobalMaps = () => {
  const [loading, setLoading] = useState(true);
  const [selectedPathId, setSelectedPathId] = useState(null);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [editingRegion, setEditingRegion] = useState(() => ({
    pathId: '',
    country: '',
    coordinates: [],
    updated_at: new Date().toISOString()
  }));
  const [MapComponent, setMapComponent] = useState(null);
  const [notification, setNotification] = useState({
    open: false,
    message: '',
    severity: 'success'
  });

  const [mapComponentLoaded, setMapComponentLoaded] = useState(false);
  const [selectedCountry, setSelectedCountry] = useState(null);

  // 修改這兩個狀態的初始值
  const [isOrgChartVisible, setIsOrgChartVisible] = useState(true);
  const [isOrgChartMinimized, setIsOrgChartMinimized] = useState(true);  // 預設最小化

  // 修改初始位置到左下角
  const [dragPosition, setDragPosition] = useState({ x: 16, y: window.innerHeight - 140 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const dragRef = useRef(null);

  // 添加調整大小相關狀態
  const [isResizing, setIsResizing] = useState(false);
  const [windowSize, setWindowSize] = useState({ width: '60vh', height: '30vh' });
  const resizeStartRef = useRef({ x: 0, y: 0, width: 0, height: 0 });

  const { orgData, loading: orgLoading, error: orgError } = useOrg();
  const [orgLocations, setOrgLocations] = useState([]);

  const { setMode } = useColorScheme();
  const theme = useTheme();

  // 添加狀態控制圖表窗口
  const [showSalesChart, setShowSalesChart] = useState({
    0: false,
    1: false,
    2: false,
    3: false,
    4: false
  });

  const [expandAll, setExpandAll] = useState(false);
  const [zoom, setZoom] = useState(1);

  // 添加圖表位置狀態
  const [chartPositions, setChartPositions] = useState({});

  // 添加選單狀態
  const [menuState, setMenuState] = useState({
    open: false,
    anchorEl: null
  });

  // 添加圖表顯示狀態
  const [chartWindow, setChartWindow] = useState({
    visible: false,
    data: null,
    title: ''
  });

  // 處理全部展開的邏輯
  useEffect(() => {
    if (expandAll) {
      // 使用固定寬度
      const totalWidth = 1600;
      const windowWidth = ((totalWidth - 40) / 3) - 20;
      
      // 計算起始位置
      const startX = (window.innerWidth - totalWidth) / 2;

      // 設置所有圖表的顯示狀態
      setShowSalesChart({
        0: true,
        1: true,
        2: true,
        3: true,  // 區域銷售佔比
        4: true   // 四周銷售趨勢
      });

      // 更新 DraggableWindow 的位置
      setChartPositions({
        // 上排三個圖表
        0: { x: startX + 160, width: windowWidth },
        1: { x: startX + windowWidth + 168, width: windowWidth },
        2: { x: startX + (windowWidth * 2) + 178, width: windowWidth },
        // 下排兩個圖表，水平置中
        3: { x: startX + windowWidth + 168, width: windowWidth },
        4: { x: startX + (windowWidth * 2) + 178, width: windowWidth }
      });
    } else {
      // 關閉所有圖表
      setShowSalesChart({
        0: false,
        1: false,
        2: false,
        3: false,
        4: false
      });
    }
  }, [expandAll]);

  // 設置系統主題
  useEffect(() => {
    const darkModeMediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    const handleChange = (e) => {
      setMode(e.matches ? 'dark' : 'light');
    };
    
    handleChange(darkModeMediaQuery);
    darkModeMediaQuery.addEventListener('change', handleChange);
    
    return () => {
      darkModeMediaQuery.removeEventListener('change', handleChange);
    };
  }, []);

  useEffect(() => {
    const loadMapComponent = async () => {
      try {
        const { default: Component } = await import('./CompMap');
        setMapComponent(() => Component);
      } catch (error) {
        console.error('加載地圖組件失敗:', error);
      }
    };
    
    loadMapComponent();
  }, []);

  useEffect(() => {
    if (MapComponent) {
      setMapComponentLoaded(true);
    }
  }, [MapComponent]);

  const handleRegionEdit = (regionData) => {
    console.log('Opening edit dialog with:', regionData);
    if (regionData) {
      setEditingRegion(regionData);
      setEditDialogOpen(true);
    }
  };

  const handleCloseEdit = () => {
    setEditDialogOpen(false);
    setEditingRegion({
      pathId: '',
      country: '',
      coordinates: [],
      updated_at: new Date().toISOString()
    });
  };

  const handleSaveEdit = async () => {
    if (editingRegion) {
      try {
        const updatedRegionData = {
          path_id: editingRegion.pathId,
          country: editingRegion.country || '',
          responsable: '',
          contact: '',
          coordinates: editingRegion.coordinates || [],
          updated_at: new Date().toISOString()
        };

        await mapDataService.updateMapRegion(editingRegion.pathId, updatedRegionData);

        const currentData = JSON.parse(localStorage.getItem('map_region_data') || '{"regions": []}');
        const updatedRegions = currentData.regions.map(region => 
          region.path_id === editingRegion.pathId 
            ? { 
                ...region,
                ...updatedRegionData,
                created_at: region.created_at || new Date().toISOString()
              } 
            : region
        );
        localStorage.setItem('map_region_data', JSON.stringify({ regions: updatedRegions }));

        window.dispatchEvent(new Event('mapDataUpdated'));

        setNotification({
          open: true,
          message: '區域更新成功',
          severity: 'success'
        });
        
        handleCloseEdit();
      } catch (error) {
        console.error('更新失敗:', error);
        setNotification({
          open: true,
          message: '更新失敗: ' + error.message,
          severity: 'error'
        });
      }
    }
  };

  const handleCountryClick = (country) => {
    setSelectedCountry(country);
  };

  const handleCloseNotification = () => {
    setNotification(prev => ({ ...prev, open: false }));
  };

  // 處理拖拽開始
  const handleMouseDown = (e) => {
    if (e.target.closest('.drag-handle')) {
      setIsDragging(true);
      setDragStart({
        x: e.clientX - dragPosition.x,
        y: e.clientY - dragPosition.y
      });
    }
  };

  // 處理拖拽過程
  const handleMouseMove = (e) => {
    if (isDragging && dragRef.current) {
      const newX = e.clientX - dragStart.x;
      const newY = e.clientY - dragStart.y;

      // 獲取視窗大小和元素大小
      const windowWidth = window.innerWidth;
      const windowHeight = window.innerHeight;
      const elementWidth = dragRef.current.offsetWidth;
      const elementHeight = dragRef.current.offsetHeight;

      // 限制拖拽範圍
      const boundedX = Math.min(Math.max(newX, 0), windowWidth - elementWidth);
      const boundedY = Math.min(Math.max(newY, 0), windowHeight - elementHeight);

      setDragPosition({
        x: boundedX,
        y: boundedY
      });
    }
  };

  // 處理拖拽結束
  const handleMouseUp = () => {
    setIsDragging(false);
  };

  // 添加和移除事件監聽
  useEffect(() => {
    if (isDragging) {
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('mouseup', handleMouseUp);
    }
    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('mouseup', handleMouseUp);
    };
  }, [isDragging, dragStart]);

  // 處理開始調整大小
  const handleResizeStart = (e) => {
    e.preventDefault();
    setIsResizing(true);
    const rect = dragRef.current.getBoundingClientRect();
    resizeStartRef.current = {
      x: e.clientX,
      y: e.clientY,
      width: rect.width,
      height: rect.height
    };
  };

  // 處理調整大小過程
  const handleResize = (e) => {
    if (isResizing && dragRef.current) {
      const deltaX = e.clientX - resizeStartRef.current.x;
      const deltaY = e.clientY - resizeStartRef.current.y;

      const newWidth = Math.max(300, resizeStartRef.current.width + deltaX);
      const newHeight = Math.max(200, resizeStartRef.current.height + deltaY);

      setWindowSize({
        width: `${newWidth}px`,
        height: `${newHeight}px`
      });
    }
  };

  // 處理結束調整大小
  const handleResizeEnd = () => {
    setIsResizing(false);
  };

  // 更新事件監聽
  useEffect(() => {
    if (isResizing) {
      window.addEventListener('mousemove', handleResize);
      window.addEventListener('mouseup', handleResizeEnd);
    }
    return () => {
      window.removeEventListener('mousemove', handleResize);
      window.removeEventListener('mouseup', handleResizeEnd);
    };
  }, [isResizing]);

  const handleMinimize = () => {
    setIsOrgChartMinimized(true);
  };

  const handleRestore = () => {
    setIsOrgChartMinimized(false);
  };

  // 添加數據監控
  useEffect(() => {
    console.log('OrgData changed:', orgData);
  }, [orgData]);

  // 處理圖表窗口的開關
  const handleChartToggle = (index) => {
    setShowSalesChart(prev => ({
      ...prev,
      [index]: !prev[index]
    }));
  };

  // 處理右鍵點擊
  const handleOrgChartContextMenu = (event) => {
    event.preventDefault();
    setMenuState({
      open: true,
      anchorEl: event.currentTarget
    });
  };

  // 處理組織分析
  const handleOrgAnalysis = ({ type, node }) => {
    // 隨機選擇一個數據集
    const datasets = [monthlySales, greaterChinaSales, northAmericaSales];
    const randomData = datasets[Math.floor(Math.random() * datasets.length)];

    // 設置圖表標題
    const titles = {
      year: '年度組織分析',
      quarter: '季度組織分析',
      month: '月度組織分析'
    };

    // 顯示圖表窗口
    setChartWindow({
      visible: true,
      data: randomData,
      title: `${node.name} - ${titles[type]}`
    });
  };

  // 修改地图初始化逻辑
  useEffect(() => {
    if (typeof maplibregl !== 'undefined') {
      try {
        const map = new maplibregl.Map({
          container: 'map',
          style: '/maplibre/style.json',
          center: [116.46, 100],
          zoom: 1
        });
        
        // 添加錯誤監聽
        map.on('error', (e) => {
          console.error('地圖錯誤:', e.error);
        });

        // 添加載入完成監聽
        map.on('load', () => {
          console.log('地圖載入完成');
        });

        return () => map.remove();
      } catch (error) {
        console.error('地圖初始化失敗:', error);
      }
    }
  }, []);

  // 當 orgData 更新時，更新地圖上的組織位置
  useEffect(() => {
    if (orgData) {
      try {
        // 從 localStorage 讀取扁平化的組織數據
        const flattenedOrgs = JSON.parse(localStorage.getItem('org_all') || '[]');
        
        console.log('Organization locations:', flattenedOrgs);
        setOrgLocations(flattenedOrgs);
        
      } catch (error) {
        console.error('Error processing organization locations:', error);
      }
    }
  }, [orgData]);

  return (
    <Box sx={{ position: 'relative', width: '100%', height: '95vh' }}>
      {/* 添加浮動卡片容器 */}
      <Box
        sx={{
          position: 'absolute',
          top: '16px',
          left: '16px',
          right: '16px',
          display: 'flex',
          gap: 2,
          zIndex: 1000,
        }}
      >
        {cardData.map((card, index) => (
          <Sheet
            key={index}
            className="card"
            sx={{
              flex: 1,
              height: 0,
              paddingBottom: '10%',
              position: 'relative',
              borderRadius: '10px',
              overflow: 'hidden',
              background: theme => theme.palette.background.card,
              backdropFilter: 'blur(10px)',
              border: '1px solid',
              borderColor: theme => theme.palette.divider,
              boxShadow: theme =>
                theme.palette.mode === 'dark'
                  ? '0 4px 12px rgba(0, 0, 0, 0.7)'
                  : '0 4px 12px rgba(0, 0, 0, 0.1)',
              '&:hover': {
                background: theme => theme.palette.background.cardHover,
                transform: 'translateY(-2px)',
                transition: 'all 0.2s ease-in-out',
                borderRadius: '20px',
                boxShadow: theme =>
                  theme.palette.mode === 'dark'
                    ? '0 8px 16px rgba(0, 0, 0, 0.7)'
                    : '0 8px 16px rgba(0, 0, 0, 0.1)',
              }
            }}
          >
            {/* 修改卡片中的 IconButton */}
            <IconButton
              size="sm"
              variant="plain"
              onClick={() => handleChartToggle(index)}  // 添加點擊處理
              sx={{
                position: 'absolute',
                top: 8,
                right: 8,
                zIndex: 10,
                color: theme.palette.mode === 'dark' 
                  ? 'rgba(255, 255, 255, 0.6)' 
                  : 'rgba(0, 0, 0, 0.6)',
                '&:hover': {
                  backgroundColor: theme.palette.mode === 'dark'
                    ? 'rgba(255, 255, 255, 0.1)'
                    : 'rgba(0, 0, 0, 0.1)',
                }
              }}
            >
              <OpenWithIcon fontSize="small" />
            </IconButton>

            <Box
              sx={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                display: 'flex',
                flexDirection: 'column',
                backgroundColor: theme =>
                  theme.palette.mode === 'dark'
                    ? 'rgba(0, 10, 20, 0.5)'  // 更深的內容區域背景
                    : 'transparent',
              }}
            >
              <CardHeader
                title={card.title}
                headerWidth="65%"
                headerHeight={40}
                showExpand={false}
                bgColor={card.colors[theme.palette.mode]}
                sx={{
                  '& .MuiTypography-root': {
                    color: theme =>
                      theme.palette.mode === 'dark'
                        ? '#fff'
                        : 'inherit',
                  }
                }}
              />
              
              {/* 卡片內容 */}
              <Box sx={{ 
                p: 2, 
                pt: 6,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                height: '100%'
              }}>
                <Typography level="h1" sx={{ 
                  mb: 1,
                  display: 'flex',
                  alignItems: 'baseline',
                  gap: '2px'
                }}>
                  {card.value.prefix && (
                    <Typography 
                      level="body-sm" 
                      sx={{ 
                        fontSize: '0.5em',
                        opacity: 0.8 
                      }}
                    >
                      {card.value.prefix}
                    </Typography>
                  )}
                  {card.value.number}
                  {card.value.unit && (
                    <Typography 
                      level="body-sm" 
                      sx={{ 
                        fontSize: '0.5em',
                        opacity: 0.8 
                      }}
                    >
                      {card.value.unit}
                    </Typography>
                  )}
                </Typography>
                <Typography
                  level="body-sm"
                  sx={{
                    color: card.growth.startsWith('+') ? 'success.main' : 'danger.main'
                  }}
                >
                  {card.growth}
                </Typography>
              </Box>
            </Box>
          </Sheet>
        ))}
      </Box>

      {/* 右側地圖容器 */}
      <Sheet 
        sx={{ 
          flexGrow: 1, 
          position: 'relative',
          borderRadius: 'sm',
          overflow: 'hidden',
          height: 'calc(100vh - 16px)'
        }}
      >
        <Box sx={{ 
          position: 'absolute',
          inset: 0,
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center'
        }}>
          <CompMap 
            selectedCountry={selectedCountry?.name}
            mapRegion="SEA"
            orgLocations={orgLocations}
            sx={{
              width: '100%',
              height: '100%',
              '& svg': {
                width: '100%',
                height: '100%',
                objectFit: 'contain'
              }
            }}
          />
        </Box>
      </Sheet>

      {isOrgChartVisible && !isOrgChartMinimized && (
        <DraggableWindow
          title="組織架構"
          defaultPosition={{ x: 220, y: window.innerHeight - 600 }}
          defaultSize={{ width: '80vh', height: '40vh' }}
          zIndex={2000}
          onClose={handleMinimize}
          className="org-chart-window"
          sx={{
            animation: 'expandWindow 0.8s cubic-bezier(0.4, 0, 0.2, 1)',
            '@keyframes expandWindow': {
              '0%': {
                transform: 'scale(0.3)',
                opacity: 0,
                transformOrigin: `${dragPosition.x}px ${dragPosition.y}px`
              },
              '50%': {
                opacity: 0.5
              },
              '100%': {
                transform: 'scale(1)',
                opacity: 1,
                transformOrigin: `${dragPosition.x}px ${dragPosition.y}px`
              }
            }
          }}
        >
          {orgLoading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
              <CircularProgress />
            </Box>
          ) : orgError ? (
            <Box sx={{ p: 2, color: 'danger.main' }}>
              Error: {orgError}
            </Box>
          ) : (
            <Box sx={{ width: '100%', height: '100%', overflow: 'auto' }}>
              <OrgChart 
                data={transformOrgData(orgData)} 
                onError={(error) => console.error('OrgChart error:', error)}
                onAnalysis={handleOrgAnalysis}
              />
            </Box>
          )}
        </DraggableWindow>
      )}

      {/* 最小化的圖標會自動顯示，因為 isOrgChartMinimized 預設為 true */}
      {isOrgChartVisible && isOrgChartMinimized && (
        <Sheet
          onClick={handleRestore}
          sx={{
            position: 'absolute',
            left: dragPosition.x,
            top: dragPosition.y-20,
            width: '40px',
            height: '40px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            cursor: 'pointer',
            backgroundColor: 'background.surface',
            transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            borderRadius: '50%',
            opacity: 0.7,
            backdropFilter: 'blur(8px)',
            zIndex: 1000,
            '&:hover': {
              transform: 'scale(1.1)',
              opacity: 0.9,
              boxShadow: 'sm'
            },
            animation: 'floatIn 0.5s ease-out',
            '@keyframes floatIn': {
              '0%': {
                transform: 'translateY(20px)',
                opacity: 0
              },
              '100%': {
                transform: 'translateY(0)',
                opacity: 0.7
              }
            }
          }}
        >
          <WorkspacesIcon 
            sx={{ 
              fontSize: '1.5rem',
              color: 'primary.main',
              transition: 'transform 0.2s ease',
              animation: 'spin 0.5s ease-out',
              '@keyframes spin': {
                '0%': {
                  transform: 'rotate(-180deg) scale(0.5)',
                },
                '100%': {
                  transform: 'rotate(0) scale(1)',
                }
              },
              '&:hover': {
                animation: 'pulse 1s infinite',
                '@keyframes pulse': {
                  '0%': { transform: 'scale(1)' },
                  '50%': { transform: 'scale(1.2)' },
                  '100%': { transform: 'scale(1)' }
                }
              }
            }} 
          />
        </Sheet>
      )}

      {/* 修改圖表窗口的渲染邏輯 */}
      {Object.entries(showSalesChart).map(([index, isVisible]) => 
        isVisible && (
          <DraggableWindow
            key={index}
            title={cardData[index].title}
            defaultPosition={expandAll ? {
              x: chartPositions[index]?.x || 0,
              y: Number(index) >= 3 
                ? window.innerHeight - 410  // 下排圖表的垂直位置
                : window.innerHeight - 750  // 上排圖表的垂直位置
            } : {
              x: window.innerWidth / 2 - 400,
              y: window.innerHeight / 2 - 300
            }}
            defaultSize={expandAll ? {
              width: `${chartPositions[index]?.width}px`,
              height: '330px'
            } : {
              width: '800px',
              height: '600px'
            }}
            onClose={() => handleChartToggle(index)}
            zIndex={3000}
          >
            <Box sx={{ width: '100%', height: '100%', p: 2 }}>
              {index === '3' ? (
                <RegionRatioChart data={regionSalesRatio} />
              ) : index === '4' ? (
                <WeeklySalesChart 
                  data={recentWeeksSales} 
                  colors={regionColors}
                />
              ) : (
                <BarLine
                  dataScope="all"
                  timeRange="year"
                  width="100%"
                  height="100%"
                  data={cardData[index].chartData}
                />
              )}
            </Box>
          </DraggableWindow>
        )
      )}

      {/* 通知提示 */}
      {notification.open && (
        <Alert
          sx={{ position: 'fixed', top: 16, right: 16 }}
          variant="soft"
          color={notification.severity === 'success' ? 'success' : 'danger'}
          endDecorator={
            <Button variant="soft" color="neutral" onClick={handleCloseNotification}>
              關閉
            </Button>
          }
        >
          {notification.message}
        </Alert>
      )}

      {/* 修改 zoom-slider 部分 */}
      <Box
        sx={{
          position: 'absolute',
          bottom: 30,
          left: 300,
          display: 'flex',
          alignItems: 'center',
          gap: 2,
          zIndex: 1000,
          backgroundColor: 'background.surface',
          p: 1,
          borderRadius: 'sm',
          boxShadow: 'sm'
        }}
      >

        <FormControl orientation="horizontal" sx={{ gap: 1 }}>
          <FormLabel>全部展開</FormLabel>
          <Switch
            checked={expandAll}
            onChange={(event) => setExpandAll(event.target.checked)}
            size="sm"
          />
        </FormControl>
      </Box>

      {/* 添加右鍵選單 */}
      <OrgChartMenu
        open={menuState.open}
        anchorEl={menuState.anchorEl}
        onClose={() => setMenuState({ open: false, anchorEl: null })}
        onSelect={handleOrgAnalysis}
      />

      {/* 添加圖表窗口 */}
      {chartWindow.visible && (
        <DraggableWindow
          title={chartWindow.title}
          defaultPosition={{ x: window.innerWidth / 2 - 200, y: window.innerHeight / 2 - 200 }}
          defaultSize={{ width: '600px', height: '400px' }}
          onClose={() => setChartWindow({ visible: false, data: null, title: '' })}
          zIndex={4500}
        >
          <Box sx={{ width: '100%', height: '100%', p: 2 }}>
            <BarLine
              dataScope="all"
              timeRange="year"
              width="100%"
              height="100%"
              data={chartWindow.data}
            />
          </Box>
        </DraggableWindow>
      )}

      {/* 修改後的 FormControl 結構需要完整子元素 */}
      {editingRegion && (
        <FormControl sx={{ mt: 2 }}>
          <FormLabel>國家</FormLabel>
          <Input
            value={editingRegion.country || ''}
            onChange={(e) => setEditingRegion(prev => ({
              ...prev,
              country: e.target.value
            }))}
          />
        </FormControl>
      )}

      {/* Path ID 输入部分 */}
      <FormControl sx={{ mt: 2 }}>
        <FormLabel>Path ID</FormLabel>
        <Input
          value={editingRegion?.pathId || ''}
          disabled
          size="sm"
          sx={{ 
            '& .MuiInput-input': { 
              fontSize: '0.875rem' 
            }
          }}
        />
      </FormControl>
    </Box>
  );
};

GlobalMaps.propTypes = {
  children: PropTypes.oneOfType([
    PropTypes.arrayOf(PropTypes.node),
    PropTypes.node
  ]).isRequired,
  // 添加其他必要 prop 驗證
};

export default GlobalMaps; 