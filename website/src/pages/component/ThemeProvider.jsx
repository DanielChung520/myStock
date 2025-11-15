import { CssVarsProvider as JoyCssVarsProvider } from '@mui/joy/styles';
import { CssBaseline } from '@mui/joy';
import { extendTheme as extendJoyTheme } from '@mui/joy/styles';
import { createContext, useContext, useState } from 'react';
import PropTypes from 'prop-types';

// Joy UI 主題
const joyTheme = extendJoyTheme({
  colorSchemes: {
    light: {
      palette: {
        primary: {
          solidBg: '#007FFF',
          solidHoverBg: '#0072E5',
          plainColor: '#007FFF',
          50: '#F0F7FF',
          100: '#C2E0FF',
          200: '#99CCF3',
          300: '#66B2FF',
          400: '#3399FF',
          500: '#007FFF',
          600: '#0072E5',
          700: '#0059B2',
        },
        background: {
          body: '#ffffff',
          surface: '#ffffff',
          level1: '#ffffff',
          level2: '#f5f5f5',
          level3: '#f0f0f0',
          popup: '#ffffff',
          card: '#ffffff',
          cardHover: '#f5f5f5',
        },
        common: {
          white: '#FFF',
          black: '#09090D',
        },
        divider: 'rgba(0, 0, 0, 0.12)',
        text: {
          primary: 'rgba(0, 0, 0, 0.87)',
          secondary: 'rgba(0, 0, 0, 0.6)',
          tertiary: 'rgba(0, 0, 0, 0.38)',
        },
        inputPlaceholder: 'rgba(0, 0, 0, 0.42)',
        border: {
          primary: 'rgba(0, 0, 0, 0.12)',
          secondary: 'rgba(0, 0, 0, 0.08)',
          tertiary: 'rgba(0, 0, 0, 0.04)',
        },
      },
    },
    dark: {
      palette: {
        primary: {
          solidBg: '#007FFF',
          solidHoverBg: '#0072E5',
          plainColor: '#007FFF',
          50: '#F0F7FF',
          100: '#C2E0FF',
          200: '#99CCF3',
          300: '#66B2FF',
          400: '#3399FF',
          500: '#007FFF',
          600: '#0072E5',
          700: '#0059B2',
        },
        background: {
          body: '#0A1929',
          surface: '#001E3C',
          level1: '#0A1929',
          level2: '#001E3C',
          level3: '#00264B',
          popup: '#001E3C',
          card: 'rgba(0, 15, 30, 0.95)',
          cardHover: 'rgba(0, 20, 40, 0.98)',
        },
        common: {
          white: '#FFF',
          black: '#09090D',
        },
        divider: 'rgba(255, 255, 255, 0.12)',
        text: {
          primary: '#fff',
          secondary: 'rgba(255, 255, 255, 0.7)',
          tertiary: 'rgba(255, 255, 255, 0.5)',
        },
        inputPlaceholder: 'rgba(255, 255, 255, 0.42)',
        border: {
          primary: 'rgba(255, 255, 255, 0.12)',
          secondary: 'rgba(255, 255, 255, 0.08)',
          tertiary: 'rgba(255, 255, 255, 0.04)',
        },
      },
    },
  },
  fontFamily: {
    body: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
  },
  typography: {
    h1: { fontSize: '2rem', fontWeight: 600 },
    h2: { fontSize: '1.75rem', fontWeight: 600 },
    h3: { fontSize: '1.5rem', fontWeight: 600 },
    h4: { fontSize: '1.25rem', fontWeight: 600 },
    h5: { fontSize: '1.1rem', fontWeight: 600 },
    h6: { fontSize: '1rem', fontWeight: 600 },
    body1: { fontSize: '1rem' },
    body2: { fontSize: '0.875rem' },
  },
  components: {
    JoyButton: {
      styleOverrides: {
        root: {
          borderRadius: '8px',
          '--Button-border': '1px solid var(--joy-palette-divider)',
        },
      },
    },
    JoyCard: {
      styleOverrides: {
        root: {
          borderRadius: '12px',
          transition: 'all 0.2s ease-in-out',
          backgroundColor: 'var(--joy-palette-background-surface)',
          borderColor: 'var(--joy-palette-divider)',
        },
      },
    },
    JoyInput: {
      styleOverrides: {
        root: {
          '--Input-placeholderColor': 'var(--joy-palette-inputPlaceholder)',
          '--Input-border': '1px solid var(--joy-palette-border-primary)',
          '--Input-borderHover': '1px solid var(--joy-palette-primary-500)',
          '--Input-borderFocus': '2px solid var(--joy-palette-primary-500)',
        },
      },
    },
    JoySheet: {
      styleOverrides: {
        root: {
          backgroundColor: 'var(--joy-palette-background-surface)',
          borderColor: 'var(--joy-palette-divider)',
        },
      },
    },
  },
});

// 創建主題上下文
const ThemeContext = createContext({
  mode: 'light',
  toggleMode: () => {},
});

export function ThemeProvider({ children }) {
  const [mode, setMode] = useState('light');

  const toggleMode = () => {
    setMode((prevMode) => (prevMode === 'light' ? 'dark' : 'light'));
  };

  return (
    <ThemeContext.Provider value={{ mode, toggleMode }}>
      <JoyCssVarsProvider theme={joyTheme} defaultMode={mode}>
        <CssBaseline />
        {children}
      </JoyCssVarsProvider>
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  return useContext(ThemeContext);
}

ThemeProvider.propTypes = {
  children: PropTypes.node
};

ThemeProvider.defaultProps = {
  children: null
}; 