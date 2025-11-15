import { Box, Button, Container, Typography } from '@mui/joy';
import { useNavigate } from 'react-router-dom';
import { useFunctions } from '@/contexts/FunctionContext';
import { useAuth } from '@/contexts/AuthContext';
import LogoImage from '@assets/BioEngy1_v1_W.png';
import Card from '@/pages/component/Card';
import FlowChart from './FlowChart';
const bgImage = new URL('@assets/background1.jpg', import.meta.url).href;

function LandingPage() {
  const navigate = useNavigate();
  const { selectModule } = useFunctions();
  const { isAuthenticated } = useAuth();

  const handleFeatureClick = (moduleTitle) => {
    selectModule(moduleTitle);
    if (isAuthenticated) {
      navigate('/app/Maps/GlobalMaps');
    } else {
      navigate('/login');
    }
  };

  const handleLoginClick = () => {
    if (isAuthenticated) {
      navigate('/app/Maps/GlobalMaps');
    } else {
      navigate('/login');
    }
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        backgroundImage: `url(${bgImage})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        color: 'white',
        display: 'flex',
        flexDirection: 'column',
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
      <Box sx={{ position: 'relative', zIndex: 1 }}>
        {/* Header */}
        <Box
          sx={{
            py: 2,
            px: 6,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between'
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <img
              src={LogoImage}
              alt="Logo"
              style={{ height: 80, width: 'auto' }}
            />
          </Box>
          <Button
            variant="solid"
            color="primary"
            onClick={handleLoginClick}
          >
            {isAuthenticated ? '進入系統' : '登入系統'}
          </Button>
        </Box>
      </Box>

      <Container maxWidth="lg" sx={{ flexGrow: 1, py: 2, position: 'relative', zIndex: 1 }}>
        <Box sx={{ textAlign: 'center', mb: 2 }}>
          <Typography 
            variant="h2" 
            component="h1" 
            gutterBottom
            sx={{ 
              fontSize: '3.5rem',
              fontWeight: 700, 
              letterSpacing: '0.1em',
              color: 'white',
            }}
          >
            Ai銷售分析預測管理平台
          </Typography>
          <Typography 
            variant="h4" 
            sx={{ 
              mb: 6,
              fontSize: '2rem',
              fontWeight: 500,
              fontFamily: 'Arial, sans-serif',
              color: 'white',
            }}
          >
            Bio-Energy AI Management Platform
          </Typography>

        </Box>

        {/* Features */}
        <Box sx={{ mt: 5 }}>
          <FlowChart />
        </Box>
      </Container>
    </Box>
  );
}

export default LandingPage; 