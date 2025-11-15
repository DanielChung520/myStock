import { Tree, TreeNode } from 'react-organizational-chart';
import { useTheme, useColorScheme } from '@mui/joy/styles';
import { Box, Typography, Sheet } from '@mui/joy';
import styled from '@emotion/styled';
import { useRef, useEffect, useState } from 'react';

// 修改自定義樣式組件
const StyledNode = styled.div`
  padding: 0;
  display: inline-block;
  position: relative;
`;

const StyledTree = styled(Tree)`
  line-height: 1.5;
  
  .tree-node {
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
    padding: 5px 0;
  }
  
  .tree-node-children {
    display: flex;
    position: relative;
    padding-top: 5px;
    
    &::before {
      content: '';
      position: absolute;
      top: 0;
      left: 50%;
      height: 10px;
      border-left: 1px solid ${props => props.parentColor || props.theme.palette.divider};
    }
  }
  
  .tree-node-child {
    position: relative;
    padding: 0 05px;
    
    &::before {
      content: '';
      position: absolute;
      top: -10px;
      left: 0;
      right: 0;
      height: 10px;
      border-top: 1px solid ${props => props.parentColor || props.theme.palette.divider};
      border-left: 1px solid ${props => props.parentColor || props.theme.palette.divider};
      border-right: 1px solid ${props => props.parentColor || props.theme.palette.divider};
    }
    
    &:first-child::before {
      border-right: none;
    }
    
    &:last-child::before {
      border-left: none;
    }
  }
`;

const OrgChart = ({ data, onNodeClick, onContextMenu }) => {
  console.log('OrgChart received data:', data);  // 添加這行來查看數據
  const theme = useTheme();
  const { mode } = useColorScheme();
  const containerRef = useRef(null);
  const [containerSize, setContainerSize] = useState({ width: 0, height: 0 });

  useEffect(() => {
    if (!containerRef.current) return;

    const resizeObserver = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const { width, height } = entry.contentRect;
        setContainerSize({ width, height });
      }
    });

    resizeObserver.observe(containerRef.current);
    return () => resizeObserver.disconnect();
  }, []);

  // 簡化尺寸計算
  const getNodeSize = (level = 0) => {
    const maxWidth = 150;
    const maxHeight = 70;
    const scaleFactor = Math.max(0.85, 1 - (level * 0.05));
    
    return {
      width: Math.round(maxWidth * scaleFactor),
      height: Math.round(maxHeight * scaleFactor),
      fontSize: Math.max(11, Math.round(13 * scaleFactor))
    };
  };

  // 修改顏色配置函數，使用 type 而不是部門代號
  const getDepartmentColor = (nodeData) => {
    console.log('nodeData.type:',nodeData);
    if (!nodeData || !nodeData.type) return null;
    
    
    switch (nodeData.type.toUpperCase()) {
      case 'E':
        return {
          border: mode === 'dark' ? '#ff4d4f' : '#f5222d',
          background: mode === 'dark' ? 'rgba(255, 77, 79, 0.3)' : 'rgba(245, 34, 45, 0.1)',
          hover: mode === 'dark' ? 'rgba(255, 77, 79, 0.1)' : 'rgba(245, 34, 45, 0.3)'  
        };
      case 'C':
        return {
          border: mode === 'dark' ? '#ffa940' : '#fa8c16',
          background: mode === 'dark' ? 'rgba(255, 169, 64, 0.3)' : 'rgba(250, 140, 22, 0.1)',
          hover: mode === 'dark' ? 'rgba(255, 169, 64, 0.1)' : 'rgba(250, 140, 22, 0.3)'
        };
      case 'P':
        return {
          border: mode === 'dark' ? '#52c41a' : '#389e0d',
          background: mode === 'dark' ? 'rgba(82, 196, 26, 0.3)' : 'rgba(56, 158, 13, 0.1)',
          hover: mode === 'dark' ? 'rgba(82, 196, 26, 0.1)' : 'rgba(56, 158, 13, 0.3)'
        };
      default:
        return null;
    }
  };

  const renderNode = (nodeData, level = 0) => {
    const size = getNodeSize(level);
    const deptColors = getDepartmentColor(nodeData);
    const borderColor = mode === 'dark' ? '#ffffff' : '#000000';  // 統一框線顏色

    return (
      <TreeNode
        label={
          <StyledNode parentColor={borderColor}>  {/* 使用統一的顏色 */}
            <Sheet
              onClick={() => onNodeClick?.(nodeData)}
              onContextMenu={(e) => {
                e.preventDefault();
                onContextMenu?.(e, nodeData);
              }}
              sx={{
                width: size.width,
                height: size.height,
                p: 0.5,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                alignItems: 'center',
                borderRadius: 'sm',
                bgcolor: deptColors ? deptColors.background : (mode === 'dark' ? 'background.level2' : 'background.surface'),
                border: '0.5px solid',
                borderColor: borderColor,  // 使用統一的顏色
                boxShadow: 'sm',
                cursor: 'pointer',
                transition: 'all 0.2s',
                position: 'relative',
                zIndex: 1,
                '&:hover': {
                  transform: 'translateY(-2px)',
                  boxShadow: 'md',
                  bgcolor: deptColors ? deptColors.hover : (mode === 'dark' ? 'background.level3' : 'background.level1'),
                  borderColor: borderColor,  // 使用統一的顏色
                },
                '&::after': nodeData.children?.length ? {
                  content: '""',
                  position: 'absolute',
                  bottom: '-10px',
                  left: '50%',
                  transform: 'translateX(-50%)',
                  width: '1px',
                  height: '10px',
                  backgroundColor: borderColor,  // 使用統一的顏色
                } : {}
              }}
            >
              <Typography 
                level="body-sm" 
                fontWeight="bold"
                sx={{ 
                  fontSize: size.fontSize,
                  textAlign: 'center',
                  mb: 0.25,
                  color: deptColors ? (mode === 'dark' ? deptColors.border : 'text.primary') : 'text.primary'
                }}
              >
                {nodeData.name}
              </Typography>
              <Typography 
                level="body-xs" 
                sx={{ 
                  color: deptColors ? (mode === 'dark' ? deptColors.border : 'text.secondary') : 'text.secondary',
                  fontSize: size.fontSize - 2,
                  textAlign: 'center',
                  lineHeight: 1.2
                }}
              >
                {nodeData.title}
              </Typography>
              {nodeData.info && (
                <Typography 
                  level="body-xs" 
                  sx={{ 
                    color: 'text.tertiary',
                    fontSize: size.fontSize - 2,
                    textAlign: 'center',
                    mt: 0.25,
                    lineHeight: 1.2
                  }}
                >
                  {nodeData.info.region} | {nodeData.info.leader}
                </Typography>
              )}
            </Sheet>
          </StyledNode>
        }
      >
        {nodeData.children?.map((child, index) => (
          <TreeNode key={child.id || index}>
            {renderNode(child, level + 1)}
          </TreeNode>
        ))}
      </TreeNode>
    );
  };

  return (
    <Box 
      ref={containerRef}
      sx={{ 
        width: '100%',
        height: '100%',
        overflow: 'auto',
        position: 'relative',
        bgcolor: mode === 'dark' ? 'rgba(1, 16, 26, 0.3)' : 'rgba(255, 255, 255, 0.3)',  // 半透明背景
        backdropFilter: 'blur(10px)',  // 背景模糊效果
        WebkitBackdropFilter: 'blur(10px)',  // Safari 支持
        p: 2,
        borderRadius: 'md',  // 可選：添加圓角
        // 可選：添加邊框
        border: '1px solid',
        borderColor: mode === 'dark' ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)',
        // 可選：添加陰影
        boxShadow: mode === 'dark' 
          ? '0 4px 12px rgba(0, 0, 0, 0.5)' 
          : '0 4px 12px rgba(0, 0, 0, 0.1)'
      }}
    >
      <StyledTree
        lineWidth="1px"
        lineColor={mode === 'dark' ? '#ffffff' : '#000000'}
        lineBorderRadius="5px"
        label={renderNode(data)}
      />
    </Box>
  );
};

export default OrgChart; 