// 获取 CSS 变量的函数
const getCssVariable = (variableName) => {
  return getComputedStyle(document.documentElement)
    .getPropertyValue(variableName)
    .trim();
};

// 獲取組織類型對應的顏色
const getOrgTypeColor = (type) => {
  const typeColors = {
    'E': 'rgba(255, 0, 0, 0.8)',    // 紅色
    'C': 'rgba(255, 165, 0, 0.8)',  // 橘色
    'P': 'rgba(0, 0, 255, 0.8)'     // 藍色
  };
  return typeColors[type] || 'rgba(128, 128, 128, 0.8)'; // 默認灰色
};

// 組織位置映射表
const ORG_LOCATIONS = {
  // 北美地區
  'NewYork': { lat: 40.6413, lng: -73.8289 },      // 紐約
  'Los Angeles': { lat: 33.9233, lng: -118.2687 }, // 洛杉磯
  'NA': { lat: 40.6413, lng: -73.8289 },           // 北美總部使用紐約座標

  // 亞洲地區
  'SZ': { lat: 22.5431, lng: 114.0579 },     // 深圳
  'SH': { lat: 31.2304, lng: 121.4737 },     // 上海
  'TW': { lat: 25.0478, lng: 121.5319 },     // 台北
  'BCN': { lat: 25.0478, lng: 121.5319 },    // 大中華總部使用台北座標

  // 全球總部
  'Sales HQ': { lat: 25.0023, lng: 121.4635 } // 新北中和
};

// 從 localStorage 獲取並轉換組織數據為標記點
const markers = (colors) => {
  try {
    const orgData = JSON.parse(localStorage.getItem('org_data'));
    if (!orgData) return [];

    // 遞迴函數來處理組織樹
    const processOrg = (org, markers = []) => {
      // 獲取組織的正確經緯度
      const location = ORG_LOCATIONS[org.name];
      
      // 如果有定義該組織的位置，則使用映射表中的座標
      if (location) {
        markers.push({
          name: org.name,  // 使用英文名稱
          displayName: org.name_cn, // 保存中文名稱用於工具提示
          coordinates: [location.lng, location.lat],
          color: getOrgTypeColor(org.type),
          fontSize: '8px'  // 添加字體大小設置
        });
      } else if (org.longitude && org.latitude) {
        markers.push({
          name: org.name,  // 使用英文名稱
          displayName: org.name_cn, // 保存中文名稱用於工具提示
          coordinates: [parseFloat(org.longitude), parseFloat(org.latitude)],
          color: getOrgTypeColor(org.type),
          fontSize: '8px'  // 添加字體大小設置
        });
      }

      // 遞迴處理子組織
      if (Array.isArray(org.children)) {
        org.children.forEach(child => processOrg(child, markers));
      }

      return markers;
    };

    return processOrg(orgData);

  } catch (error) {
    console.error('Error processing org data for markers:', error);
    return [];
  }
};

// 定义国家标记及其颜色
const countryMarkers = (colors) => [
  { name: "China", color: colors?.primary.red },
  { name: "Taiwan", color: colors?.primary.blue },
  { name: "Japan", color: colors?.primary.yellow },
  { name: "United States", color: colors?.primary.green },
  { name: "Canada", color: colors?.primary.lightgray },
  { name: "Australia", color: colors?.primary.darkgray },
  { name: "France", color: colors?.primary.orange },
  { name: "Germany", color: colors?.primary.purple },
  { name: "Italy", color: colors?.primary.lightblue },
  { name: "Spain", color: colors?.primary.darkred },
  { name: "Russia", color: colors?.primary.darkgray },
  { name: "Korea", color: colors?.primary.lightgray },
  { name: "India", color: colors?.primary.lightblue },
  { name: "Brazil", color: colors?.primary.darkred },
  { name: "Mexico", color: colors?.primary.orange },
  { name: "Argentina", color: colors?.primary.purple },
  { name: "Chile", color: colors?.primary.lightgray },
  { name: "Peru", color: colors?.primary.darkgray },
  { name: "South Africa", color: colors?.primary.lightblue },
  { name: "Egypt", color: colors?.primary.darkgray },
  { name: "Nigeria", color: colors?.primary.lightblue },
  { name: "Kenya", color: colors?.primary.darkred },
  { name: "Ethiopia", color: colors?.primary.orange },
  { name: "Tanzania", color: colors?.primary.purple },
  { name: "Zambia", color: colors?.primary.lightgray },
  { name: "Mozambique", color: colors?.primary.darkgray },
  { name: "Uganda", color: colors?.primary.lightblue },
  { name: "Sudan", color: colors?.primary.darkred },
  { name: "Togo", color: colors?.primary.lightgray },
  { name: "United States of America", color: colors?.primary.green },
];

// 添加 palette 的定義和導出
export const palette = {
  region: {
    fill: 'rgba(255, 255, 255, 0.1)',
    stroke: 'rgba(0, 0, 0, 0.5)'
  },
  selected: {
    fill: 'rgba(255, 255, 0, 0.3)',
    stroke: 'rgba(255, 255, 0, 0.8)'
  },
  hover: {
    fill: 'rgba(0, 255, 255, 0.3)',
    stroke: 'rgba(0, 255, 255, 0.8)'
  }
};

// 导出标记点和国家标记
export { markers, countryMarkers };
