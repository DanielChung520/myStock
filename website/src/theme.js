import { extendTheme } from '@mui/joy/styles';

export default extendTheme({
  colorSchemes: {
    light: {
      palette: {
        primary: {
          50: '#F0F7FF',
          100: '#C2E0FF',
          200: '#99CCF3',
          300: '#66B2FF',
          400: '#3399FF',
          500: '#007FFF', // 主要颜色
          600: '#0072E5',
          700: '#0059B2',
        },
        error: {
          500: '#DC2626' // 错误颜色
        }
      }
    }
  }
}); 