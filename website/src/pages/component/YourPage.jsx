import { useTheme } from '../../contexts/ThemeContext';
import JoyDataGrid from '../components/JoyDataGrid';

const YourPage = () => {
  const { mode, toggleTheme, effectiveMode } = useTheme();

  return (
    <div>
      <button onClick={toggleTheme}>
        當前主題: {mode} (實際: {effectiveMode})
      </button>
      {/* 其他內容 */}
      <JoyDataGrid {...props} />
    </div>
  );
}; 