import React, { useEffect } from 'react';
import { 
  Card,
  Typography,
  IconButton,
  AspectRatio,
  Alert
} from '@mui/joy';
import CloseIcon from '@mui/icons-material/Close';

const WebPageViewer = ({ url, title, onClose }) => {
  // 最终代理处理逻辑
  const proxyUrl = import.meta.env.VITE_PROXY_URL 
    ? `${import.meta.env.VITE_PROXY_URL}${encodeURIComponent(url)}`
    : url;

  useEffect(() => {
    if (import.meta.env.VITE_PROXY_URL) {
      fetch(`/proxy/corsdemo`, {
        headers: {
          'X-Requested-With': 'XMLHttpRequest'
        }
      })
        .then(res => res.text())
        .catch(console.error);
    }
  }, []);

  return (
    <Card
      variant="outlined"
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
        bgcolor: 'background.surface'
      }}
    >
      <Alert 
        color="warning" 
        sx={{ 
          borderRadius: 0,
          py: 1,
          '& .MuiAlert-message': { flex: 1 }
        }}
      >
        本功能仅用于合法合规的网页展示，继续操作代表您已获得目标网站的访问授权
      </Alert>

      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: '12px 16px',
        borderBottom: '1px solid',
        borderColor: 'neutral.outlinedBorder'
      }}>
        <Typography level="title-md">{title}</Typography>
        <IconButton
          variant="soft"
          size="sm"
          onClick={onClose}
          sx={{ 
            '--IconButton-size': '32px',
            '&:hover': { bgcolor: 'danger.softBg' }
          }}
        >
          <CloseIcon />
        </IconButton>
      </div>
      
      <AspectRatio ratio="16/9" sx={{ flex: 1 }}>
        <iframe
          src={proxyUrl.startsWith('http') ? proxyUrl : `https://${proxyUrl}`}
          title={title}
          style={{
            border: 'none',
            width: '100%',
            height: '100%',
            backgroundColor: 'white',
            opacity: 0.9
          }}
          sandbox="allow-scripts allow-forms allow-popups allow-modals"
          referrerPolicy="strict-origin-when-cross-origin"
          allowFullScreen
        />
      </AspectRatio>
    </Card>
  );
};

export default WebPageViewer; 