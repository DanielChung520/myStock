import { Box, Typography } from '@mui/joy';
import PropTypes from 'prop-types';

const Card = ({ 
  title,
  titleBgColor,
  titleColor,
  titleAlign = 'center',
  children, 
  sx, 
  ...props 
}) => {
  return (
    <Box
      sx={{
        borderRadius: '8px',
        overflow: 'hidden',
        boxShadow: '0px 4px 12px rgba(0, 0, 0, 0.5)', // 加深陰影
        backgroundColor: 'rgba(16, 57, 97, 0.6)', // 預設卡片背景
        backdropFilter: 'blur(8px)', // 毛玻璃效果
        border: '1px solid rgba(255, 255, 255, 0.1)', // 細邊框
        ...sx,
      }}
      {...props}
    >
      {title && (
        <Box
          sx={{
            backgroundColor: titleBgColor || 'rgba(0, 0, 0, 0.8)',
            p: 2,
            borderBottom: '1px solid rgba(255, 255, 255, 0.15)', // 標題底部分隔線
          }}
        >
          <Typography
            variant="h6"
            sx={{
              color: titleColor || 'rgba(255, 255, 255, 0.9)',
              fontWeight: 600, // 加粗文字
              letterSpacing: '0.5px', // 字間距微調
              textAlign: titleAlign, // 使用配置屬性
              width: '100%' // 确保居中生效
            }}
          >
            {title}
          </Typography>
        </Box>
      )}
      <Box sx={{ p: 3, backgroundColor: 'rgba(0, 0, 0, 0.3)' }}> {/* 內容區域深色背景 */}
        {children}
      </Box>
    </Box>
  );
};

Card.propTypes = {
  title: PropTypes.string,
  titleBgColor: PropTypes.string,
  titleColor: PropTypes.string,
  titleAlign: PropTypes.oneOf(['left', 'center', 'right']),
  children: PropTypes.node,
  sx: PropTypes.object,
};

export default Card; 