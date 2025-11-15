import React, { createContext, useContext, useState, useEffect } from 'react';

const ORG_STORAGE_KEY = 'org_data';
const ORG_LAST_UPDATE_KEY = 'org_last_update';
const UPDATE_INTERVAL = 24 * 60 * 60 * 1000; // 24小時更新一次

const OrgContext = createContext();

export const useOrg = () => {
  const context = useContext(OrgContext);
  if (!context) {
    throw new Error('useOrg must be used within an OrgProvider');
  }
  return context;
};

export const OrgProvider = ({ children }) => {
  const [orgData, setOrgData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // 檢查數據是否需要更新
  const needsUpdate = () => {
    const lastUpdate = localStorage.getItem(ORG_LAST_UPDATE_KEY);
    if (!lastUpdate) return true;
    
    const timeDiff = Date.now() - parseInt(lastUpdate);
    return timeDiff > UPDATE_INTERVAL;
  };

  // 從本地存儲加載數據
  const loadFromStorage = () => {
    try {
      const data = localStorage.getItem(ORG_STORAGE_KEY);
      return data ? JSON.parse(data) : null;
    } catch (error) {
      console.error('Failed to load org data from storage:', error);
      return null;
    }
  };

  // 保存數據到本地存儲
  const saveToStorage = (data) => {
    try {
      localStorage.setItem(ORG_STORAGE_KEY, JSON.stringify(data));
      localStorage.setItem(ORG_LAST_UPDATE_KEY, Date.now().toString());
    } catch (error) {
      console.error('Failed to save org data to storage:', error);
    }
  };

  // 從API獲取完整組織架構
  const fetchFullOrganization = async () => {
    try {
      const response = await fetch('/api/bu/organization/full', {
        credentials: 'include',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json'
        }
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      
      // 添加數據格式驗證
      if (!data || typeof data !== 'object') {
        throw new Error('Invalid organization data format');
      }
      
      return data;
    } catch (error) {
      console.error('Error fetching organization data:', error);
      throw error;
    }
  };

  // 獲取指定部門的上級或下級組織
  const fetchHierarchy = async (buId, direction = 'down', recursive = true) => {
    try {
      const endpoint = direction === 'up' ? 'parents' : 'children';
      const response = await fetch(
        `/api/bu/${buId}/${endpoint}?recursive=${recursive}`,
        {
          credentials: 'include',
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'application/json'
          }
        }
      );
      if (!response.ok) {
        throw new Error(`Failed to fetch ${direction} hierarchy`);
      }
      const result = await response.json();
      if (!result.success) {
        throw new Error(result.error || `Failed to fetch ${direction} hierarchy`);
      }
      return result.data;
    } catch (error) {
      throw error;
    }
  };

  // 從API獲取組織地理位置數據
  const fetchOrgLocations = async () => {
    try {
      const response = await fetch('/api/bu/organization/locations', {
        credentials: 'include',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json'
        }
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      
      // 保存到 localStorage
      localStorage.setItem('org_locations', JSON.stringify(data));
      
      return data;
    } catch (error) {
      console.error('Error fetching organization locations:', error);
      return null;
    }
  };

  // 修改初始化函數
  const initializeData = async () => {
    console.log('Initializing org data...'); 
    try {
      setLoading(true);
      
      // 檢查本地緩存
      const cachedData = localStorage.getItem(ORG_STORAGE_KEY);
      const lastUpdate = localStorage.getItem(ORG_LAST_UPDATE_KEY);
      const needsRefresh = !cachedData || !lastUpdate || (Date.now() - parseInt(lastUpdate) > UPDATE_INTERVAL);

      if (!needsRefresh && cachedData) {
        // 使用緩存數據
        const parsedData = JSON.parse(cachedData);
        setOrgData(parsedData);
        setLoading(false);
        return flattenOrgData(parsedData);
      }

      // 需要更新時才調用 API
      const orgData = await fetchFullOrganization();
      
      if (!orgData.success || !orgData.data) {
        throw new Error('Invalid organization data format');
      }

      // 保存到 localStorage
      localStorage.setItem(ORG_STORAGE_KEY, JSON.stringify(orgData.data));
      localStorage.setItem(ORG_LAST_UPDATE_KEY, Date.now().toString());
      
      setOrgData(orgData.data);
      setError(null);
      
      console.log('Organization data initialized successfully');
      return flattenOrgData(orgData.data);

    } catch (error) {
      console.error('Failed to initialize org data:', error);
      setError(error.message);
      
      // 如果 API 請求失敗，嘗試從 localStorage 讀取
      const cachedData = localStorage.getItem(ORG_STORAGE_KEY);
      if (cachedData) {
        const parsedData = JSON.parse(cachedData);
        setOrgData(parsedData);
        return flattenOrgData(parsedData);
      }
    } finally {
      setLoading(false);
    }
  };

  // 優化扁平化函數，只保留有效的地理位置數據
  const flattenOrgData = (data) => {
    const result = [];
    
    const flatten = (node) => {
      if (!node) return;

      const {
        id,
        org_code,
        name_cn,
        name,
        type,
        latitude,
        longitude,
        region,
        children
      } = node;

      // 只添加有效經緯度的組織
      if (
        latitude && 
        longitude &&
        !isNaN(parseFloat(latitude)) && 
        !isNaN(parseFloat(longitude)) &&
        Math.abs(parseFloat(latitude)) <= 90 &&
        Math.abs(parseFloat(longitude)) <= 180
      ) {
        result.push({
          id,
          org_code,
          name_cn,
          name,
          type: type?.toUpperCase(),
          latitude: parseFloat(latitude),
          longitude: parseFloat(longitude),
          region
        });
      }

      // 遞歸處理子節點
      if (Array.isArray(children)) {
        children.forEach(child => flatten(child));
      }
    };

    flatten(data);
    return result;
  };

  // 組件掛載時初始化數據
  useEffect(() => {
    console.log('OrgProvider mounted'); // 添加提供者掛載日誌
    initializeData();
  }, []);

  // 提供的上下文值
  const value = {
    orgData,
    loading,
    error,
    // 查詢所有組織
    getAllOrganizations: async () => {
      try {
        const data = await fetchFullOrganization();
        setOrgData(data);
        saveToStorage(data);
        return data;
      } catch (error) {
        console.error('Failed to get all organizations:', error);
        throw error;
      }
    },
    // 查詢指定部門的上級組織
    getParentOrganizations: async (buId, recursive = true) => {
      try {
        return await fetchHierarchy(buId, 'up', recursive);
      } catch (error) {
        console.error('Failed to get parent organizations:', error);
        throw error;
      }
    },
    // 查詢指定部門的下級組織
    getChildOrganizations: async (buId, recursive = true) => {
      try {
        return await fetchHierarchy(buId, 'down', recursive);
      } catch (error) {
        console.error('Failed to get child organizations:', error);
        throw error;
      }
    },
    // 強制刷新數據
    refreshData: initializeData
  };

  console.log('OrgProvider rendering with:', value); // 添加渲染日誌

  return (
    <OrgContext.Provider value={value}>
      {children}
    </OrgContext.Provider>
  );
};

