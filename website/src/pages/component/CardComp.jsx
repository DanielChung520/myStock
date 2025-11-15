import { Card, Typography, Box } from '@mui/joy';

const CardComp = ({ 
  title, 
  width, 
  height, 
  contentText, 
  headerWidth, 
  headerHeight 
}) => {
  return (
    <Card
      variant="outlined"
      sx={{
        width,
        height,
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      <Typography
        level="h6"
        sx={{
          width: headerWidth,
          height: headerHeight,
          mb: 1,
          fontSize: '1rem',
        }}
      >
        {title}
      </Typography>
      <Box sx={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Typography 
          level="h4"
          sx={{
            fontSize: '1.25rem',
          }}
        >
          {contentText}
        </Typography>
      </Box>
    </Card>
  );
};

export default CardComp; 