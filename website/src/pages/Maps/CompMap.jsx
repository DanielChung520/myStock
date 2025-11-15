import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  ComposableMap,
  Geographies,
  Geography,
  Marker,
  ZoomableGroup
} from "react-simple-maps";
import './CompMap.css';
import { colors } from '../../hooks/colors';
import RotateLeftIcon from '@mui/icons-material/RotateLeft'; // 导入 RotateLeft 图标
import { useTheme } from '@mui/joy/styles';
import { Box } from '@mui/joy';
import MarkerMenu from './MarkerMenu';
import { monthlySales, greaterChinaSales, northAmericaSales } from '../business/salesPerformance';
import DraggableWindow from '../component/DraggableWindow';
import BarLine from '../business/BarLine';

// 使用本地地图数据
const geoUrl = "/data/world-countries.json";

const CompMap = ({ selectedCountry, sx = {}, onRegionEdit, focusPathId, orgLocations = [] }) => {
  const mapRef = useRef(null);
  const [position, setPosition] = useState({ 
    coordinates: [0, 20],  // 初始中心點設在世界中心偏上位置
    zoom: 1.5  // 調整初始縮放比例
  });
  const [tooltip, setTooltip] = useState("");
  const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });
  const [hoveredCountry, setHoveredCountry] = useState(null);
  const [countryData, setCountryData] = useState([]); // 新增狀態以存儲國家數據
  const theme = useTheme();
  const [menuState, setMenuState] = useState({
    open: false,
    anchorEl: null,
    selectedMarker: null
  });

  // 添加圖表顯示狀態
  const [chartWindow, setChartWindow] = useState({
    visible: false,
    data: null,
    title: ''
  });

  useEffect(() => {
    // 從 localStorage 獲取 country_data
    const data = JSON.parse(localStorage.getItem('country_data') || '{"countries": []}');
    setCountryData(data.countries || []);
  }, []);

  const handleMoveEnd = (position) => {
    setPosition(position);
  };

  const handleMarkerClick = (marker) => {
    setTooltip(marker.name);
  };

  const handleMouseMove = (event) => {
    setMousePosition({
      x: event.clientX,
      y: event.clientY
    });
  };

  const handleZoomChange = (event) => {
    const newZoom = parseFloat(event.target.value);
    setPosition((prev) => ({ ...prev, zoom: newZoom }));
  };

  // 重置地图到初始状态
  const handleResetMap = () => {
    setPosition({ 
      coordinates: [0, 100],
      zoom: 1
    });
  };

  const handleCountryMouseEnter = (countryName) => {
    setHoveredCountry(countryName);
    setTooltip(countryName);
  };

  const handleCountryMouseLeave = () => {
    setHoveredCountry(null);
    setTooltip("");
  };

  // 獲取國家填充顏色
  const getFillColor = (geo) => {
    const countryId = geo.id;  // 從 geo 獲取國家 id
    const countryName = geo.properties.name;
    
    // 使用 id 查找對應的國家數據
    const country = countryData.find(c => c.id === countryId);
    
    // 如果是選中或懸停狀態
    if (selectedCountry === countryName || hoveredCountry === countryName) {
        return `rgba(255, 165, 0, 0.8)`; // 選中或懸停時使用橙色，透明度 0.8
    }

    // 如果找到國家且有 bg_color
    if (country && country.bg_color) {
        // 根據 bg_color 返回帶透明度的顏色
        const colorMap = {
            blue: 'rgba(0, 0, 255, 0.6)', // 藍色，透明度 0.5
            red: 'rgba(255, 0, 0, 0.6)', // 紅色，透明度 0.5
            green: 'rgba(0, 255, 0, 0.6)', // 綠色，透明度 0.5
            yellow: 'rgba(255, 255, 0, 0.6)', // 黃色，透明度 0.5
            purple: 'rgba(128, 0, 128, 0.6)', // 紫色，透明度 0.5
            gray: 'rgba(128, 255, 255, 0.6)', // 灰色，透明度 0.5
            white: 'rgba(255, 255, 100, 0.6)', // 白色，透明度 0.5
            black: 'rgba(0, 0, 0, 0.6)', // 黑色，透明度 0.5
            // 添加其他顏色映射
        };
        return colorMap[country.bg_color] || 'rgba(0, 128, 0, 0.3)'; // 默認綠色，透明度 0.5
    }

    // 修改默认颜色返回值
    return 'rgba(0, 128, 0, 0.5)'; // 改回固定颜色值
  };

  // 添加觸摸事件處理函數
  const handleTouchMove = (event) => {
    event.preventDefault();
    const touch = event.touches[0];
    handleMouseMove({
      clientX: touch.clientX,
      clientY: touch.clientY
    });
  };

  // 處理右鍵點擊
  const handleMarkerContextMenu = useCallback((event, marker) => {
    event.preventDefault(); // 阻止默認右鍵選單
    setMenuState({
      open: true,
      anchorEl: event.currentTarget,
      selectedMarker: marker
    });
  }, []);

  // 修改選單處理函數
  const handleMenuSelect = useCallback((analysisType) => {
    const { selectedMarker } = menuState;
    if (!selectedMarker) return;

    // 隨機選擇一個數據集
    const datasets = [monthlySales, greaterChinaSales, northAmericaSales];
    const randomData = datasets[Math.floor(Math.random() * datasets.length)];

    // 設置圖表標題
    const titles = {
      year: '年度銷售分析',
      quarter: '季度銷售分析',
      month: '月度銷售分析'
    };

    // 顯示圖表窗口
    setChartWindow({
      visible: true,
      data: randomData,
      title: `${selectedMarker.name} - ${titles[analysisType]}`
    });
  }, [menuState]);

  // 修改 renderOrgMarkers 函數
  const renderOrgMarkers = () => {
    const typeColors = {
      E: 'rgba(244, 7, 7, 0.9)',    // 總部
      C: 'rgba(172, 82, 8, 0.9)',   // 一級總部
      P: 'rgba(17, 82, 5, 0.9)'     // 銷售處
    };

    // 計算標記之間的距離
    const calculateDistance = (p1, p2) => {
      return Math.sqrt(
        Math.pow(p1.longitude - p2.longitude, 2) + 
        Math.pow(p1.latitude - p2.latitude, 2)
      );
    };

    // 計算文字位置偏移
    const calculateTextOffset = (org, index, allOrgs) => {
      const MINIMUM_DISTANCE = 0.5; // 最小間距閾值
      const positions = ['top', 'right', 'bottom', 'left']; // 可能的位置
      let bestPosition = 'top'; // 默認位置
      
      // 檢查附近的標記
      const nearbyMarkers = allOrgs.filter((other, i) => {
        if (i === index) return false;
        return calculateDistance(org, other) < MINIMUM_DISTANCE;
      });

      if (nearbyMarkers.length > 0) {
        // 根據附近標記的位置選擇最佳顯示位置
        bestPosition = positions[index % positions.length];
      }

      // 返回對應的偏移值
      switch (bestPosition) {
        case 'top': return { x: 0, y: -5 };
        case 'right': return { x: 8, y: 0 };
        case 'bottom': return { x: 0, y: 8 };
        case 'left': return { x: -8, y: 0 };
        default: return { x: 0, y: -5 };
      }
    };

    return orgLocations.map((org, index) => {
      const lng = org.longitude;
      const lat = org.latitude;
      
      const offset = calculateTextOffset(org, index, orgLocations);

      return (
        <Marker
          key={`org-${org.id}`}
          coordinates={[lng, lat]}
          onMouseEnter={() => {
            setTooltip(`${org.name} (${org.type})`);
            setHoveredCountry(org.name);
          }}
          onMouseLeave={() => {
            setTooltip("");
            setHoveredCountry(null);
          }}
        >
          <g>
            <circle
              r={1.5}
              fill={typeColors[org.type] || '#888888'}
              stroke="#fff"
              strokeWidth={0.5}
              style={{
                cursor: 'pointer',
                transition: 'all 0.3s ease'
              }}
            />
            <text
              textAnchor="middle"
              x={offset.x}
              y={offset.y}
              style={{ 
                fontSize: '4px',
                fill: '#333',
                fontWeight: '500',
                pointerEvents: 'none'
              }}
            >
              {org.name}
            </text>
          </g>
        </Marker>
      );
    });
  };

  return (
    <Box 
      ref={mapRef}
      sx={{
        width: '100%',
        height: 'calc(100vh - 60px)',
        position: 'relative',
        backgroundColor: 'background.surface',
        opacity: 0.9,  // 稍微調高透明度
        display: 'flex',
        flexDirection: 'column',
        touchAction: 'none'
      }}
      onTouchMove={handleTouchMove}
    >
      {/* 背景圖片 */}
      <Box className="background-image" />
      <div className="map-wrapper" onMouseMove={handleMouseMove}>
        <ComposableMap
          projection="geoMercator"
          projectionConfig={{
            scale: 80,  // 調整基礎縮放比例
            center: [0,50]  // 設置地圖中心點
          }}
        >
          <ZoomableGroup
            zoom={position.zoom}
            center={position.coordinates}
            onMoveEnd={handleMoveEnd}
            maxZoom={8}  // 調整最大縮放級別
            minZoom={1}  // 調整最小縮放級別
            translateExtent={[
              [-Infinity, -Infinity],
              [Infinity, Infinity]
            ]}
            onWheel={(event) => {
              event.preventDefault();
              const { deltaY } = event;
              const delta = deltaY > 0 ? -1 : 1;
              const newZoom = Math.min(Math.max(position.zoom + delta * 0.2, 1), 8);
              setPosition(prev => ({
                ...prev,
                zoom: newZoom
              }));
            }}
            onClick={(event, { coordinates }) => {
              setPosition(prev => ({
                coordinates,
                zoom: Math.min(prev.zoom * 1.5, 8)
              }));
            }}
          >
            {/* 地圖底圖 */}
            <Geographies geography={geoUrl}>
              {({ geographies }) =>
                geographies.map((geo) => (
                  <Geography
                    key={geo.rsmKey}
                    geography={geo}
                    fill={getFillColor(geo)}
                    stroke="#D6D6DA"
                    style={{
                      default: {
                        outline: "none",
                        strokeWidth: 0.2,
                      },
                      hover: {
                        fill: colors.primary.orange,
                        outline: "none",
                        strokeWidth: 0.5,
                      },
                      pressed: {
                        outline: "none",
                        strokeWidth: 0.5,
                      },
                    }}
                    onMouseEnter={() => handleCountryMouseEnter(geo.properties.name)}
                    onMouseLeave={handleCountryMouseLeave}
                  />
                ))
              }
            </Geographies>

            {/* 組織位置標記 */}
            {renderOrgMarkers()}
          </ZoomableGroup>
        </ComposableMap>
      </div>
      {tooltip && mousePosition.x > 0 && (
        <div 
          className="tooltip"
          style={{
            position: 'fixed',
            left: `${mousePosition.x}px`,
            top: `${mousePosition.y}px`,
            zIndex: 1000,
            pointerEvents: 'none'
          }}
        >
          {tooltip}
        </div>
      )}
      <div className="zoom-slider">
        <label htmlFor="zoom">Zoom: {position.zoom.toFixed(1)}x</label>
        <input
          id="zoom"
          type="range"
          min="0.5"
          max="10"
          step="0.1"
          value={position.zoom}
          onChange={handleZoomChange}
        />
      </div>
      <div className="reset-button">
        <button onClick={handleResetMap}>
          <RotateLeftIcon />
        </button>
      </div>
      <MarkerMenu
        open={menuState.open}
        anchorEl={menuState.anchorEl}
        onClose={() => setMenuState({ open: false, anchorEl: null, selectedMarker: null })}
        onSelect={handleMenuSelect}
      />

      {/* 添加圖表窗口 */}
      {chartWindow.visible && (
        <DraggableWindow
          title={chartWindow.title}
          defaultPosition={{ x: window.innerWidth / 2 - 200, y: window.innerHeight / 2 - 300 }}
          defaultSize={{ width: '600px', height: '400px' }}
          onClose={() => setChartWindow({ visible: false, data: null, title: '' })}
          zIndex={4500}
        >
          <Box sx={{ width: '100%', height: '100%', p: 2 }}>
            <BarLine
              dataScope="all"
              timeRange="year"
              width="100%"
              height="100%"
              data={chartWindow.data}
            />
          </Box>
        </DraggableWindow>
      )}
    </Box>
  );
};

export default CompMap;