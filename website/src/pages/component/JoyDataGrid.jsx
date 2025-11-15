import { DataGrid } from '@mui/x-data-grid';
import { styled } from '@mui/material/styles';
import { useTheme } from '@mui/joy/styles';

// 使用 Joy UI 風格重新樣式化 DataGrid
const StyledDataGrid = styled(DataGrid)(({ theme: muiTheme }) => {
  const joyTheme = useTheme();
  
  return {
    '& .MuiDataGrid-root': {
      backgroundColor: joyTheme.vars.palette.background.surface,
      borderColor: joyTheme.vars.palette.divider,
    },
    '& .MuiDataGrid-cell': {
      borderColor: joyTheme.vars.palette.divider,
    },
    '& .MuiDataGrid-columnHeaders': {
      backgroundColor: joyTheme.vars.palette.background.level1,
    },
    '& .MuiDataGrid-row:hover': {
      backgroundColor: joyTheme.vars.palette.background.level2,
    }
  };
});

export default function JoyDataGrid(props) {
  return <StyledDataGrid {...props} />;
} 