import React from 'react';
import {
  Modal,
  ModalDialog,
  ModalClose,
  Typography,
  Stack,
  LinearProgress,
  Button,
  IconButton,
  Box,
  Tooltip
} from '@mui/joy';
import MinimizeRoundedIcon from '@mui/icons-material/MinimizeRounded';
import TaskAltIcon from '@mui/icons-material/TaskAlt';

const TaskStatusModal = ({
  open,
  onClose,
  taskStatus,
  progress,
  message,
  isMinimized,
  onMinimize,
  onRestore,
  onStop,
  title = '任務狀態'
}) => {
  // 獲取任務狀態對應的顏色
  const getStatusColor = (status) => {
    switch (status) {
      case 'error':
        return 'danger';
      case 'completed':
        return 'success';
      case 'stopped':
        return 'warning';
      default:
        return 'primary';
    }
  };

  // 使用 useMemo 來穩定狀態判斷，避免頻繁變化
  const modalState = React.useMemo(() => {
    const status = taskStatus?.status;
    return {
      showStopButton: status === 'running',
      showMinimizeButton: status === 'running',
      showCloseButton: status !== 'running',  // 只要不是運行中就顯示關閉按鈕
      statusColor: getStatusColor(status)
    };
  }, [taskStatus?.status]);

  // 格式化進度信息
  const getProgressInfo = () => {
    const metadata = taskStatus?.metadata || {};
    const processedStocks = metadata.processed_stocks || 0;
    const totalStocks = metadata.total_stocks || 0;
    const currentStock = metadata.current_stock || '';
    const currentCount = metadata.current_count || 0;
    const totalCount = metadata.total_count || 0;
    
    if (totalStocks > 0) {
      return `已完成 ${processedStocks}/${totalStocks} 支股票，當前股票 ${currentStock} 下載 ${currentCount} 條數據，累計下載 ${totalCount} 條數據`;
    }
    return '準備開始下載...';
  };

  // 獲取當前狀態文本
  const getStatusText = () => {
    switch (taskStatus?.status) {
      case 'running':
        return '運行中';
      case 'completed':
        return '已完成';
      case 'error':
        return '錯誤';
      case 'stopped':
        return '已停止';
      case 'stopping':
        return '正在停止';
      default:
        return '處理中';
    }
  };

  // 計算實際顯示的進度值
  const displayProgress = React.useMemo(() => {
    if (!taskStatus?.status) return 0;
    if (taskStatus.status === 'completed') return 100;
    if (taskStatus.status === 'error' || taskStatus.status === 'stopped') {
      return progress;
    }
    return progress;
  }, [taskStatus?.status, progress]);

  // 處理關閉視窗
  const handleClose = () => {    
      onClose();
  };

  return (
    <>
      {/* 主視窗 */}
      <Modal
        open={open && !isMinimized}
        onClose={handleClose}
        sx={{ zIndex: 1000 }}
      >
        <ModalDialog
          variant="outlined"
          sx={{
            width: '500px',
            height: '250px',
            borderRadius: 'md',
            p: 3,
            boxShadow: 'lg',
          }}
        >
          <ModalClose onClick={handleClose} sx={{ zIndex: 1001 }} />
          
          <Typography level="h5" sx={{ mb: 2 }}>{title}</Typography>
          
          <Stack spacing={2}>
            <Typography level="body1">
              {message || getProgressInfo()}
            </Typography>
            
            <Stack spacing={1}>
              <Typography level="body2">
                進度: {Math.round(displayProgress)}%
              </Typography>
              <LinearProgress
                determinate
                value={displayProgress}
                color={modalState.statusColor}
                sx={{
                  '--LinearProgress-thickness': '8px',
                  '--LinearProgress-radius': '4px',
                }}
              />
              {taskStatus?.metadata?.error_count > 0 && (
                <Typography level="body2" color="danger">
                  錯誤數量: {taskStatus.metadata.error_count}
                </Typography>
              )}
            </Stack>

            <Stack direction="row" spacing={2} sx={{ mt: 2 }}>
              {modalState.showStopButton && (
                <Button 
                  color="danger" 
                  variant="soft" 
                  onClick={onStop}
                  disabled={taskStatus?.status === 'stopping'}
                  sx={{
                    flex: 1,
                    '&.Mui-disabled': {
                      opacity: 0.6,
                      pointerEvents: 'none',
                    }
                  }}
                >
                  {taskStatus?.status === 'stopping' ? '正在停止...' : '停止任務'}
                </Button>
              )}
              
              {modalState.showMinimizeButton && (
                <Button
                  color="neutral"
                  variant="soft"
                  startDecorator={<MinimizeRoundedIcon />}
                  onClick={onMinimize}
                  sx={{ flex: 1 }}
                >
                  背景執行
                </Button>
              )}

              {modalState.showCloseButton && (
                <Button
                  color={modalState.statusColor}
                  variant="soft"
                  onClick={handleClose}
                  fullWidth
                  sx={{ flex: 1 }}
                >
                  關閉視窗
                </Button>
              )}
            </Stack>
          </Stack>
        </ModalDialog>
      </Modal>

      {/* 最小化後的浮動圖標 */}
      {isMinimized && open && (
        <Box
          sx={{
            position: 'fixed',
            right: '20px',
            bottom: '20px',
            zIndex: 9999,
          }}
        >
          <Tooltip title="點擊恢復任務視窗" placement="left">
            <IconButton
              onClick={onRestore}
              size="lg"
              variant="solid"
              color={modalState.statusColor}
              sx={{
                borderRadius: '50%',
                width: '60px',
                height: '60px',
                boxShadow: 'md',
                animation: taskStatus?.status === 'running' ? 'pulse 1.5s infinite' : 'none',
                '@keyframes pulse': {
                  '0%': { boxShadow: '0 0 0 0 rgba(0, 0, 255, 0.4)' },
                  '70%': { boxShadow: '0 0 0 10px rgba(0, 0, 255, 0)' },
                  '100%': { boxShadow: '0 0 0 0 rgba(0, 0, 255, 0)' }
                }
              }}
            >
              <TaskAltIcon />
            </IconButton>
          </Tooltip>
          <Typography
            level="body4"
            sx={{
              position: 'absolute',
              bottom: '-20px',
              left: '50%',
              transform: 'translateX(-50%)',
              whiteSpace: 'nowrap',
              bgcolor: 'background.surface',
              px: 1,
              borderRadius: 'sm',
              boxShadow: 'sm'
            }}
          >
            {Math.round(displayProgress)}% {getStatusText()}
          </Typography>
        </Box>
      )}
    </>
  );
};

export default TaskStatusModal; 