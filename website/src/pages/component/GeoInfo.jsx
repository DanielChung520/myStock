import { useState } from 'react';
import { Input, Button, Box, Typography, CircularProgress, FormControl, FormLabel } from '@mui/joy';
import PropTypes from 'prop-types';

const GeoInfo = ({ 
  address, 
  latitude, 
  longitude, 
  onCoordinatesChange, 
  onAddressChange, 
  defaultLanguage = 'zh-TW' 
}) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // 地址轉換為經緯度
  const geocodeAddress = async () => {
    if (!address?.trim()) {
      setError('請輸入地址');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // 先嘗試完整地址
      let searchAddress = address;
      let coordinates = await tryGeocode(searchAddress);

      // 如果找不到，移除國家名稱再試
      if (!coordinates) {
        searchAddress = address.replace(/[,\s]*(美國|中國|日本|韓國|台灣)$/i, '');
        coordinates = await tryGeocode(searchAddress);
      }

      // 如果還是找不到，嘗試格式化地址
      if (!coordinates) {
        searchAddress = address
          .split(/[,，]/)
          .map(part => part.trim())
          .filter(part => part)
          .join(', ');
        coordinates = await tryGeocode(searchAddress);
      }

      if (coordinates) {
        onCoordinatesChange?.(coordinates);
      } else {
        setError('找不到該地址的座標');
      }
    } catch (err) {
      setError('地理編碼請求失敗');
      console.error('Geocoding error:', err);
    } finally {
      setLoading(false);
    }
  };

  const tryGeocode = async (searchAddress) => {
    const response = await fetch(
      `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(searchAddress)}&accept-language=${defaultLanguage}`,
      {
        headers: {
          'Accept-Language': defaultLanguage
        }
      }
    );

    const data = await response.json();
    if (data.length > 0) {
      return {
        latitude: Number(data[0].lat),
        longitude: Number(data[0].lon)
      };
    }
    return null;
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
      <FormControl>
        <FormLabel>詳細地址</FormLabel>
        <Input
          value={address || ''}
          onChange={(e) => onAddressChange?.(e.target.value)}
          multiline
          minRows={3}
        />
      </FormControl>

      <Box sx={{ display: 'flex', gap: 2 }}>
        <FormControl sx={{ flex: 1 }}>
          <FormLabel>經度</FormLabel>
          <Input
            value={longitude || ''}
            readOnly
          />
        </FormControl>

        <FormControl sx={{ flex: 1 }}>
          <FormLabel>緯度</FormLabel>
          <Input
            value={latitude || ''}
            readOnly
          />
        </FormControl>
      </Box>

      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Button
          variant="outlined"
          onClick={geocodeAddress}
          disabled={loading || !address}
          loading={loading}
        >
          取得經緯度
        </Button>

        {error && (
          <Typography color="danger" level="body-sm">
            {error}
          </Typography>
        )}
      </Box>
    </Box>
  );
};

GeoInfo.propTypes = {
  address: PropTypes.string,
  latitude: PropTypes.oneOfType([PropTypes.number, PropTypes.string]),
  longitude: PropTypes.oneOfType([PropTypes.number, PropTypes.string]),
  onCoordinatesChange: PropTypes.func,
  onAddressChange: PropTypes.func,
  defaultLanguage: PropTypes.string
};

export default GeoInfo;
