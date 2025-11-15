import { Box, Typography } from '@mui/material';
import { Construction } from '@mui/icons-material';

const UnderConstruction = ({ error }) => {
  return (
    <div style={{ 
      display: 'flex', 
      flexDirection: 'column',
      justifyContent: 'center', 
      alignItems: 'center', 
      height: '100vh' 
    }}>
      <h2>頁面正在建設中</h2>
      {error && (
        <div style={{ color: 'red', marginTop: '1rem' }}>
          {error.message}
        </div>
      )}
    </div>
  );
};

export default UnderConstruction; 