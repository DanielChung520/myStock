import React, { useState, useRef, useEffect } from 'react';
import { Sheet, Box, Typography, Button, useColorScheme, IconButton } from '@mui/joy';
import TextureIcon from '@mui/icons-material/LensBlur';
import CloseIcon from '@mui/icons-material/Close';
import MinimizeIcon from '@mui/icons-material/Remove';

// 添加一個常量來控制標題欄高度
const HEADER_HEIGHT = 34; // 你可以調整這個值

const DraggableWindow = ({
  title,
  children,
  defaultPosition = { x: 16, y: 16 },
  defaultSize = { width: '60vh', height: '30vh' },
  onClose,
  onMinimize,
  minWidth = 300,
  minHeight = 200,
  zIndex = 1000,
  blur = 10,
  opacity = 0.6
}) => {
  const [dragPosition, setDragPosition] = useState(defaultPosition);
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const [isResizing, setIsResizing] = useState(false);
  const [windowSize, setWindowSize] = useState(defaultSize);
  const dragRef = useRef(null);
  const resizeStartRef = useRef({ x: 0, y: 0, width: 0, height: 0 });
  const [isMinimizing, setIsMinimizing] = useState(false);

  const { mode, systemMode } = useColorScheme();
  
  // mode 可能是 'light', 'dark' 或 'system'
  // systemMode 是系統當前的主題設置
  const effectiveMode = mode === 'system' ? systemMode : mode;

  // 添加調試日誌
  useEffect(() => {
    console.log('Current theme mode:', mode);
  }, [mode]);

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

      const windowWidth = window.innerWidth;
      const windowHeight = window.innerHeight;
      const elementWidth = dragRef.current.offsetWidth;
      const elementHeight = dragRef.current.offsetHeight;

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
    setIsResizing(false);
  };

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

      const newWidth = Math.max(minWidth, resizeStartRef.current.width + deltaX);
      const newHeight = Math.max(minHeight, resizeStartRef.current.height + deltaY);

      setWindowSize({
        width: `${newWidth}px`,
        height: `${newHeight}px`
      });
    }
  };

  // 更新事件監聽
  useEffect(() => {
    if (isDragging || isResizing) {
      window.addEventListener('mousemove', isDragging ? handleMouseMove : handleResize);
      window.addEventListener('mouseup', handleMouseUp);
    }
    return () => {
      window.removeEventListener('mousemove', isDragging ? handleMouseMove : handleResize);
      window.removeEventListener('mouseup', handleMouseUp);
    };
  }, [isDragging, isResizing]);

  // 添加離開動畫完成的處理函數
  const handleExitComplete = () => {
    if (typeof onMinimize === 'function') {
      onMinimize();
    }
  };

  return (
    <Sheet
      ref={dragRef}
      variant="outlined"
      sx={{
        position: 'fixed',
        left: `${dragPosition.x}px`,
        top: `${dragPosition.y}px`,
        width: windowSize.width,
        height: windowSize.height,
        zIndex,
        background: effectiveMode === 'dark' 
          ? `rgba(0, 0, 0, ${opacity})`
          : `rgba(255, 255, 255, ${opacity})`,
        backdropFilter: `blur(${blur}px)`,
        WebkitBackdropFilter: `blur(${blur}px)`, // Safari 支持
        borderRadius: 'md',
        boxShadow: 'md',
        overflow: 'hidden',
        cursor: isDragging ? 'grabbing' : 'default',
        '& .resize-handle': {
          opacity: 0.5,
          transition: 'opacity 0.2s, color 0.2s',
        },
        '&:hover .resize-handle': {
          opacity: 1
        },
        borderColor: effectiveMode === 'dark' 
          ? 'rgba(255, 255, 255, 0.1)'
          : 'rgba(0, 0, 0, 0.1)',
        transition: 'background 0.2s, border-color 0.2s, backdrop-filter 0.2s',
        animation: isMinimizing ? 'minimize 0.3s ease-in-out' : undefined,
        '@keyframes minimize': {
          '0%': {
            transform: 'scale(1) translate(0, 0)',
            opacity: 1
          },
          '100%': {
            transform: 'scale(0.1) translate(-500%, 500%)',
            opacity: 0
          }
        }
      }}
      onMouseDown={handleMouseDown}
      onAnimationEnd={handleExitComplete}
    >
      <Box className="drag-handle" sx={{ p: 1, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <Typography level="title-md">{title}</Typography>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <IconButton
            size="sm"
            variant="plain"
            onClick={onClose}
          >
            <MinimizeIcon />
          </IconButton>
        </Box>
      </Box>

      <Box sx={{ 
        height: `calc(100% - ${HEADER_HEIGHT}px)`,
        overflow: 'auto',
        background: 'transparent'
      }}>
        {children}
      </Box>

      <Box
        className="resize-handle"
        sx={{
          position: 'absolute',
          right: '8px',
          bottom: '8px',
          width: '24px',
          height: '24px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: 'se-resize',
          color: effectiveMode === 'dark' ? 'rgba(255, 255, 255, 0.7)' : 'rgba(0, 0, 0, 0.7)',
          backgroundColor: 'transparent',
          '&:hover': {
            color: effectiveMode === 'dark' ? 'primary.300' : 'primary.main'
          },
          zIndex: 2001,
          padding: '2px',
          borderRadius: '4px',
        }}
        onMouseDown={(e) => {
          e.stopPropagation();
          handleResizeStart(e);
        }}
      >
        <TextureIcon 
          sx={{ 
            position: 'absolute',
            bottom: '-5px',
            right: '-5px',
            fontSize: 16
          }} 
        />
      </Box>
    </Sheet>
  );
};

export default DraggableWindow; 