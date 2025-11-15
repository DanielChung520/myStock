import { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Divider,
  Button,
  Modal,
  ModalDialog,
  ModalClose,
  Sheet,
  Input,
  Snackbar,
  useTheme,
  IconButton
} from '@mui/joy';
import OpenWithIcon from '@mui/icons-material/OpenWith';
import CompTwMap from './CompTwMap';
import CardHeader from '../component/CardHeader';

// 定義卡片數據
const cardData = [
  { 
    title: '台灣銷售總額', 
    value: {
      prefix: '$',
      number: '23,790.8',
      unit: '萬'
    },
    growth: '+8.3%',
    colors: {
      light: 'primary.500',
      dark: 'primary.700'
    }
  },
  { 
    title: '北部銷售額', 
    value: {
      prefix: '$',
      number: '12,826.8',
      unit: '萬'
    },
    growth: '+5.7%',
    colors: {
      light: 'success.500',
      dark: 'success.700'
    }
  },
  { 
    title: '中部銷售額', 
    value: {
      prefix: '$',
      number: '6,569.9',
      unit: '萬'
    },
    growth: '+4.2%',
    colors: {
      light: 'warning.500',
      dark: 'warning.700'
    }
  },
  { 
    title: '南部銷售額', 
    value: {
      prefix: '$',
      number: '4,394.1',
      unit: '萬'
    },
    growth: '+3.4%',
    colors: {
      light: 'info.500',
      dark: 'info.700'
    }
  }
];

const TwMap = () => {
  const theme = useTheme();
  const [loading, setLoading] = useState(true);
  const [mapRegions, setMapRegions] = useState([]);
  const [selectedPathId, setSelectedPathId] = useState(null);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [editingRegion, setEditingRegion] = useState(null);
  const [notification, setNotification] = useState({
    open: false,
    message: '',
    color: 'success'  // Joy UI 使用 color 而不是 severity
  });

  const handleCloseNotification = () => {
    setNotification(prev => ({ ...prev, open: false }));
  };

  const handleRegionEdit = (regionData) => {
    setEditingRegion(regionData);
    setEditDialogOpen(true);
  };

  const handleCloseEdit = () => {
    setEditDialogOpen(false);
    setEditingRegion(null);
  };

  const handleSaveEdit = async () => {
    if (editingRegion) {
      try {
        const updatedRegionData = {
          path_id: editingRegion.pathId,
          region_id: editingRegion.region || '',
          country: editingRegion.country || '',
          responsable: '',
          contact: '',
          coordinates: editingRegion.coordinates || [],
          updated_at: new Date().toISOString()
        };

        // 更新本地數據
        const updatedRegions = mapRegions.map(region => 
          region.path_id === editingRegion.pathId 
            ? { ...region, ...updatedRegionData } 
            : region
        );
        setMapRegions(updatedRegions);
        
        setNotification({
          open: true,
          message: '區域更新成功',
          color: 'success'
        });
        
        handleCloseEdit();
      } catch (error) {
        console.error('更新失敗:', error);
        setNotification({
          open: true,
          message: '更新失敗: ' + error.message,
          color: 'error'
        });
      }
    }
  };

  useEffect(() => {
    // const fetchSites = async (retryCount = 0) => {
    //   try {
    //     const response = await fetch('/api/sites/', {
    //       headers: {
    //         'Accept': 'application/json',
    //         'Content-Type': 'application/json'
    //       }
    //     });
        
    //     if (response.status === 308) {
    //       if (retryCount < 3) {
    //         console.log('Received 308, retrying...', retryCount + 1);
    //         return fetchSites(retryCount + 1);
    //       }
    //     }
        
    //     if (!response.ok) {
    //       throw new Error(`HTTP error! status: ${response.status}`);
    //     }
        
    //     const sites = await response.json();
    //     console.log('Received sites data:', sites);
    //     localStorage.setItem('sites', JSON.stringify(sites));
    //     setMapRegions(sites);
    //   } catch (error) {
    //     console.error('Error fetching sites:', error);
    //     if (error.name === 'TypeError' && retryCount < 3) {
    //       console.log('Network error, retrying...', retryCount + 1);
    //       return fetchSites(retryCount + 1);
    //     }
    //     setNotification({
    //       open: true,
    //       message: `获取站点数据失败: ${error.message}`,
    //       color: 'error'
    //     });
    //   }
    // };

    // fetchSites();
  }, []);

  return (
    <Box sx={{ 
      display: 'flex', 
      height: '95vh',
      gap: 0.5,
      p: 1,
      position: 'relative',
      backgroundColor: 'background.level1',
      opacity: 0.95,
      backdropFilter: 'blur(20px)',
    }}>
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
            <IconButton
              size="sm"
              variant="plain"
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
                    ? 'rgba(0, 10, 20, 0.5)'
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

      {/* 主要地圖區域 */}
      <Sheet sx={{ 
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
        borderRadius: 'sm',
        boxShadow: 'sm',
        backgroundColor: 'transparent',
        opacity: 0.95,
      }}>
        <Box sx={{ 
          flex: 1, 
          position: 'relative',
          backgroundColor: 'transparent',
        }}>
          <CompTwMap
            onRegionEdit={handleRegionEdit}
            focusPathId={selectedPathId}
            regions={mapRegions}
          />
        </Box>
      </Sheet>

      {/* 編輯對話框 */}
      <Modal
        open={editDialogOpen}
        onClose={handleCloseEdit}
      >
        <ModalDialog
          aria-labelledby="edit-dialog-title"
          size="md"
        >
          <ModalClose />
          <Typography id="edit-dialog-title" level="h4">
            編輯區域
          </Typography>
          <Box sx={{ pt: 2 }}>
            <Input
              fullWidth
              placeholder="Path ID"
              value={editingRegion?.pathId || ''}
              disabled
              sx={{ mb: 1 }}
            />
            <Input
              fullWidth
              placeholder="區域"
              value={editingRegion?.region || ''}
              onChange={(e) => setEditingRegion(prev => ({
                ...prev,
                region: e.target.value
              }))}
              sx={{ mb: 1 }}
            />
            <Input
              fullWidth
              placeholder="國家"
              value={editingRegion?.country || ''}
              onChange={(e) => setEditingRegion(prev => ({
                ...prev,
                country: e.target.value
              }))}
              sx={{ mb: 2 }}
            />
            <Box sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end' }}>
              <Button 
                variant="plain" 
                color="neutral" 
                onClick={handleCloseEdit}
              >
                取消
              </Button>
              <Button onClick={handleSaveEdit}>
                保存
              </Button>
            </Box>
          </Box>
        </ModalDialog>
      </Modal>

      {/* 通知提示 */}
      <Snackbar
        open={notification.open}
        autoHideDuration={6000}
        onClose={handleCloseNotification}
        color={notification.color}
        anchorOrigin={{ vertical: 'top', horizontal: 'center' }}
      >
        {notification.message}
      </Snackbar>
    </Box>
  );
};

export default TwMap;
