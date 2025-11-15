import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Sheet,
  Button,
  Typography,
  Alert,
} from '@mui/joy';
import { useAuth } from '../../contexts/AuthContext';
import { saveUserState, getUserState } from '../../utils/localStorage';
import LogoImage from '@assets/BioEngy_logo.png';
import TextField from '@component/TextField';  // 使用相對路徑
import Card from '@component/Card';

const bgImage = new URL('@assets/background1.jpg', import.meta.url).href;

function Login() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [formData, setFormData] = useState({
    username: '',
    password: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(formData.username, formData.password);
      
      // 檢查是否有之前保存的路徑
      const savedState = getUserState();
      const defaultPath = '/app/Maps/GlobalMaps';
      let targetPath = defaultPath;

      if (savedState && savedState.username === formData.username) {
        targetPath = savedState.lastPath || defaultPath;
      }
      
      // 保存新的登入狀態
      saveUserState(formData.username, targetPath);
      
      // 導航到目標路徑
      navigate(targetPath);
    } catch (err) {
      setError('登入失敗：' + (err.message || '請檢查用戶名和密碼'));
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        backgroundImage: `url(${bgImage})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        display: 'flex',
        alignItems: 'center',
        py: 12,
        px: 2,
        position: 'relative',
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0, 0, 0, 0.5)',
          zIndex: 0,
        }
      }}
    >
      <Box
        sx={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          zIndex: 2,
          py: 2,
          px: 4,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between'
        }}
      >
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <img
            src={LogoImage}
            alt="Logo"
            style={{ height: 60, width: 'auto' }}
          />
        </Box>
        <Button
          variant="contained"
          sx={{
            backgroundColor: '#90caf9',
            color: 'rgba(0, 0, 0, 0.87)',
            '&:hover': {
              backgroundColor: '#64b5f6',
              boxShadow: '0px 2px 4px -1px rgba(0,0,0,0.2)'
            },
            transition: 'all 0.3s ease'
          }}
          onClick={() => navigate('/')}
        >
          返回首頁
        </Button>
      </Box>
      <Container maxWidth="sm" sx={{ 
        position: 'relative', 
        zIndex: 1,
        mt: 12
      }}>
        <Box sx={{ textAlign: 'center', mb: 4 }}>
          <img
            src={LogoImage}
            alt="Logo"
            style={{ height: 60, marginBottom: 16 }}
          />
          <Typography
            variant="h4"
            component="h1"
            sx={{ color: 'white', fontWeight: 'bold', fontSize: '2rem',fontFamily: 'Arial, sans-serif', mb: 2 }}
          >
            HCI AI Management Platform
          </Typography>
        </Box>

        <Card
          title="系統登入"
          width="100%"
          maxWidth={500}
          sx={{
            '&:hover': {
              backgroundColor: 'rgba(16, 57, 97, 0.7)',
            }
          }}
        >
          <Box
            sx={{
              display: 'flex',
              justifyContent: 'center',
              mt: 1,
              position: 'relative',
              zIndex: 1
            }}
          >
            <Box
              sx={{
                width: 80,
                height: 80,
                mb: 4,
                borderRadius: '50%',
                backgroundColor: 'rgba(255, 255, 255, 0.1)',
                border: '3px solid rgba(255, 255, 255, 0.3)',
                boxShadow: '0 0 20px rgba(0, 0, 0, 0.2)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                overflow: 'hidden',
                '&:hover': {
                  transform: 'scale(1.05)',
                  transition: 'transform 0.3s ease'
                }
              }}
            >
              <img 
                src={LogoImage}
                style={{ 
                  width: '100%',
                  height: '100%',
                  objectFit: 'contain',
                  padding: 4,
                  
                }}
              />
            </Box>
          </Box>

          <Box sx={{ px: 4, pb: 4, pt: 0 }}>
            {error && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
            )}

            <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
              <TextField
                id="username"
                name="username"
                label="用戶名"
                value={formData.username}
                onChange={handleChange}
                required
                autoFocus
                backgroundColor="rgba(255, 255, 255, 0.05)"
                sx={{
                  '--Input-decoratorChildHeight': '45px',
                  '--Input-paddingInline': '8px',
                  color: 'white',
                  '& input': {
                    color: 'white',
                  },
                  '& label': {
                    color: 'rgba(255, 255, 255, 0.7)',
                  },
                  '&:focus-within label': {
                    color: 'var(--joy-palette-primary-softColor)',
                  },
                }}
              />

              <TextField
                id="password"
                name="password"
                type="password"
                label="密碼"
                value={formData.password}
                onChange={handleChange}
                required
                backgroundColor="rgba(255, 255, 255, 0.05)"
              />

              <Button
                type="submit"
                variant="solid"
                loading={loading}
                sx={{ 
                  mt: 1,
                  backgroundColor: '#90caf9',
                  backdropFilter: 'blur(10px)',
                  color: 'rgba(0, 0, 0, 0.87)',
                  '&:hover': {
                    backgroundColor: '#64b5f6',
                    transform: 'translateY(-1px)'
                  },
                  '&.Mui-disabled': {
                    backgroundColor: '#e3f2fd'
                  }
                }}
              >
                {loading ? '登入中...' : '登入'}
              </Button>
            </form>
          </Box>
        </Card>
      </Container>
    </Box>
  );
}

export default Login; 