import React, { createContext, useContext } from 'react';
import { useColorScheme, extendTheme } from '@mui/joy/styles';

const ThemeContext = createContext();

export const ThemeProvider = ({ children }) => {
  const { mode, setMode, systemMode } = useColorScheme();

  const toggleTheme = () => {
    if (mode === 'light') setMode('dark');
    else if (mode === 'dark') setMode('system');
    else setMode('light');
  };

  const value = {
    mode,
    systemMode,
    toggleTheme,
    setMode,
    effectiveMode: mode === 'system' ? systemMode : mode
  };

  const theme = extendTheme({
    colorSchemes: {
      light: {
        palette: {
          primary: {
            solidBg: '#1976d2',    // 深藍色
            500: '#1976d2',        // 主色調
          },
          success: {
            solidBg: '#4CAF50',    // 綠色
            500: '#4CAF50',
          },
          text: {
            primary: '#2D3436',    // 深灰色文字
          }
        },
      },
      dark: {
        palette: {
          primary: {
            solidBg: '#90CAF9',    // 淺藍色
            500: '#90CAF9',
          },
          success: {
            solidBg: '#A5D6A7',    // 淺綠色
            500: '#A5D6A7',
          },
          text: {
            primary: '#FFFFFF',    // 純白文字
          },
          background: {
            surface: '#121212',    // 深色背景
          }
        },
      },
    },
  });

  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
};

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
}; 