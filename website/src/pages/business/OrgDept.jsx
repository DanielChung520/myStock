import React, { useState, useEffect } from 'react';
import {
  Box,
  Sheet,
  Table,
  Typography,
  Button,
  IconButton,
  Divider,
  Modal,
  ModalDialog,
  FormControl,
  FormLabel,
  Input,
  RadioGroup,
  Radio,
  Option,
  Select,
  Textarea
} from '@mui/joy';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import AddIcon from '@mui/icons-material/Add';
import OrgChart from './OrgChart';
import axios from 'axios';
import { toast } from 'react-toastify';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

const OrgDept = () => {
  const [orgData, setOrgData] = useState(null);
  const [deptList, setDeptList] = useState([]);
  const [error, setError] = useState(null);
  const [editModalOpen, setEditModalOpen] = useState(false);
  const [selectedDept, setSelectedDept] = useState(null);
  const [areas, setAreas] = useState([]);
  const [isLoading, setIsLoading] = useState(false);

  // 獲取組織數據
  useEffect(() => {
    const fetchOrgData = async () => {
      try {
        const response = await axios.get('/api/bu/');
        if (response.data.success) {
          // 轉換數據格式以適應 OrgChart 組件
          const transformedData = transformOrgData(response.data.data);
          setOrgData(transformedData);
          // 保存原始列表數據
          setDeptList(response.data.data);
        }
      } catch (err) {
        console.error('獲取組織數據失敗:', err);
        setError('獲取組織數據失敗');
      }
    };

    fetchOrgData();
  }, []);

  // 新增获取区域数据的 useEffect
  useEffect(() => {
    const fetchAreas = async () => {
      try {
        const response = await axios.get('/api/areas/');
        if (response.data.success) {
          setAreas(response.data.data);
        }
      } catch (err) {
        console.error('获取区域数据失败:', err);
      }
    };
    fetchAreas();
  }, []);

  // 轉換數據格式為 OrgChart 所需的格式
  const transformOrgData = (data) => {
    const buildTree = (items, parentId = null) => {
      const children = items.filter(item => item.parent === parentId);
      return children.map(child => ({
        name: child.name_cn,
        title: child.org_code,
        type: child.type,
        info: {
          region: child.region,
          leader: child.leader
        },
        children: buildTree(items, child.id)
      }));
    };

    // 找到根節點
    const rootNode = data.find(item => !item.parent);
    if (!rootNode) return null;

    return {
      name: rootNode.name_cn,
      title: rootNode.org_code,
      type: rootNode.type,
      info: {
        region: rootNode.region,
        leader: rootNode.leader
      },
      children: buildTree(data, rootNode.id)
    };
  };

  // 添加部門類型轉譯函數
  const translateDeptType = (type) => {
    switch (type?.toUpperCase()) {
      case 'E':
        return '費用中心(E)';
      case 'C':
        return '成本中心(C)';
      case 'P':
        return '利潤中心(P)';
      default:
        return type || '-';
    }
  };

  // 修改编辑按钮的点击处理函数
  const handleEditClick = (dept) => {
    setSelectedDept(dept);
    setEditModalOpen(true);
  };

  // 修改處理表單提交的函數
  const handleEditSubmit = async (event) => {
    event.preventDefault();
    try {
      // 準備要提交的數據
      const submitData = {
        org_code: selectedDept.org_code,
        name: selectedDept.name,          
        name_cn: selectedDept.name_cn,    
        type: selectedDept.type,
        leader: selectedDept.leader,
        deputy: selectedDept.deputy,
        longitude: selectedDept.longitude ? Number(selectedDept.longitude) : null,
        latitude: selectedDept.latitude ? Number(selectedDept.latitude) : null,
        area: selectedDept.area,
        parent: selectedDept.parent,
        void: selectedDept.void || 'N'
      };

      const response = await axios.put(`/api/bu/${selectedDept.id}`, submitData);

      if (response.data.success) {
        setDeptList(deptList.map(d => d.id === selectedDept.id ? response.data.data : d));
        setEditModalOpen(false);
        toast.success('部門資訊更新成功');
      } else {
        toast.error('更新失敗：' + response.data.error);
      }
    } catch (err) {
      console.error('更新部門失敗:', err);
      toast.error('更新失敗：' + (err.response?.data?.error || err.message));
    }
  };

  const handleGetCoordinates = async () => {
    if (!selectedDept?.area) {
      toast.warning('請先輸入詳細地址');
      return;
    }

    setIsLoading(true);
    try {
      // 先嘗試完整地址
      let response = await axios.post('/api/geocoding/address-to-coords', {
        address: selectedDept.area
      });

      // 如果找不到，嘗試不同的地址格式
      if (!response.data.success) {
        // 1. 移除國家名稱
        const addressWithoutCountry = selectedDept.area.replace(/[,\s]*(美國|中國|日本|韓國|台灣)$/i, '');
        
        // 2. 嘗試轉換地址格式（添加逗號分隔）
        const formattedAddress = addressWithoutCountry
          .split(/[,，]/)  // 按中英文逗號分割
          .map(part => part.trim())  // 去除空格
          .filter(part => part)  // 移除空字串
          .join(', ');  // 用英文逗號重新連接
        
        response = await axios.post('/api/geocoding/address-to-coords', {
          address: formattedAddress
        });

        // 3. 如果還是失敗，嘗試只使用主要地址部分
        if (!response.data.success) {
          const mainAddress = formattedAddress.split(', ').slice(0, 3).join(', ');
          
          response = await axios.post('/api/geocoding/address-to-coords', {
            address: mainAddress
          });
        }
      }

      if (response.data.success) {
        const { latitude, longitude } = response.data.data;
        setSelectedDept(prev => ({
          ...prev,
          latitude: latitude,
          longitude: longitude
        }));
        toast.success('已成功獲取經緯度');
      } else {
        toast.error('無法獲取經緯度：' + (response.data.error || '地址格式可能不正確'));
        console.log('嘗試的地址格式:', {
          original: selectedDept.area,
          withoutCountry: selectedDept.area.replace(/[,\s]*(美國|中國|日本|韓國|台灣)$/i, ''),
          formatted: selectedDept.area.split(/[,，]/).map(part => part.trim()).filter(part => part).join(', '),
          mainPart: selectedDept.area.split(/[,，]/).slice(0, 3).join(', ')
        });
      }
    } catch (error) {
      console.error('獲取經緯度失敗:', error);
      toast.error('獲取經緯度時發生錯誤：' + (error.response?.data?.error || error.message));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Box sx={{ 
      height: 'calc(100vh - 70px)', 
      display: 'flex', 
      flexDirection: 'column',
      backgroundColor: 'background.surface'
    }}>
      {/* 上半部分：組織圖 */}
      <Sheet
        variant="outlined"
        sx={{
          flex: 6,
          overflow: 'auto',
          borderRadius: 'sm',
          m: 0
        }}
      >
        <Typography level="h5" sx={{ p: 1 }}>組織架構圖</Typography>
        {error ? (
          <Typography color="danger" sx={{ p: 1 }}>{error}</Typography>
        ) : (
          orgData && <OrgChart data={orgData} />
        )}
      </Sheet>

      {/* 下半部分：部門列表 */}
      <Sheet
        variant="outlined"
        sx={{
          flex: 6,
          display: 'flex',
          flexDirection: 'column',  // 使用flex column布局
          borderRadius: 'sm',
          mt: 1,
          overflow: 'hidden'  // 防止整個Sheet滾動
        }}
      >
        {/* 固定的標題部分 */}
        <Box sx={{ p: 1, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Typography level="h5">部門列表</Typography>
          <Button
            startDecorator={<AddIcon />}
            color="primary"
            onClick={() => {/* 處理添加部門 */ }}
          >
            新增部門
          </Button>
        </Box>
        <Divider />

        {/* 表格容器 */}
        <Box sx={{ 
          overflow: 'auto',  // 只在這個容器中啟用滾動
          flex: 1,
          position: 'relative'
        }}>
          <Table
            sx={{
              '& th': { 
                textAlign: 'center',
                padding: '8px',
                whiteSpace: 'nowrap',
                backgroundColor: 'background.surface',  // 確保表頭背景色
                position: 'sticky',
                top: 2,
                bottom: 2,
                zIndex: 1
              },
              '& td': { 
                textAlign: 'center',
                padding: '8px',
                whiteSpace: 'nowrap'
              },
              // 保持原有的列寬設置
              '& th:nth-of-type(1), & td:nth-of-type(1)': { width: '60px' },  // 部門代碼
              '& th:nth-of-type(2), & td:nth-of-type(2)': { 
                width: '100px',
                textAlign: 'left',
                paddingLeft: '16px'
              }, // 英文名稱
              '& th:nth-of-type(3), & td:nth-of-type(3)': { 
                width: '120px',
                textAlign: 'left',
                paddingLeft: '16px'
              }, // 中文名稱
              '& th:nth-of-type(4), & td:nth-of-type(4)': { width: '60px' },  // 部門類型
              '& th:nth-of-type(5), & td:nth-of-type(5)': { width: '80px' },  // 主管
              '& th:nth-of-type(6), & td:nth-of-type(6)': { width: '80px' },  // 副主管
              '& th:nth-of-type(7), & td:nth-of-type(7)': { 
                width: '180px',
                textAlign: 'left',
                paddingLeft: '16px',
                '& div': {
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  whiteSpace: 'nowrap'
                }
              }, // 地址
              '& th:nth-of-type(8), & td:nth-of-type(8)': { width: '80px' }, // 經度
              '& th:nth-of-type(9), & td:nth-of-type(9)': { width: '80px' }, // 緯度
              '& th:nth-of-type(10), & td:nth-of-type(10)': { width: '80px' }  // 操作
            }}
          >
            <thead>
              <tr>
                <th>部門代碼</th>
                <th>英文名稱</th>
                <th>中文名稱</th>
                <th>部門類型</th>
                <th>主管</th>
                <th>副主管</th>
                <th>地址</th>
                <th>經度</th>
                <th>緯度</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              {deptList.map((dept) => (
                <tr key={dept.id}>
                  <td>{dept.org_code}</td>
                  <td>{dept.name}</td>
                  <td>{dept.name_cn}</td>
                  <td>{translateDeptType(dept.type)}</td>
                  <td>{dept.leader}</td>
                  <td>{dept.deputy}</td>
                  <td>
                    <div title={dept.area}>{dept.area || '-'}</div>
                  </td>
                  <td>{dept.longitude || '-'}</td>
                  <td>{dept.latitude || '-'}</td>
                  <td>
                    <IconButton
                      size="sm"
                      variant="plain"
                      color="neutral"
                      onClick={() => handleEditClick(dept)}
                    >
                      <EditIcon />
                    </IconButton>
                    <IconButton
                      size="sm"
                      variant="plain"
                      color="danger"
                      onClick={() => {/* 處理刪除 */}}
                    >
                      <DeleteIcon />
                    </IconButton>
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Box>
      </Sheet>

      {/* 新增编辑模态框 */}
      <Modal open={editModalOpen} onClose={() => setEditModalOpen(false)}>
        <ModalDialog>
          <Typography level="h4" sx={{ mb: 2 }}>編輯部門資訊</Typography>
          <form onSubmit={handleEditSubmit}>
            <FormControl sx={{ mb: 2 }}>
              <FormLabel>部門代碼</FormLabel>
              <Input 
                value={selectedDept?.org_code || ''}
                onChange={(e) => setSelectedDept({...selectedDept, org_code: e.target.value})}
              />
            </FormControl>

            <FormControl sx={{ mb: 2 }}>
              <FormLabel>部門名稱(英文)</FormLabel>
              <Input
                value={selectedDept?.name || ''}
                onChange={(e) => setSelectedDept({...selectedDept, name: e.target.value})}
              />
            </FormControl>

            <FormControl sx={{ mb: 2 }}>
              <FormLabel>部門名稱(中文)</FormLabel>
              <Input
                value={selectedDept?.name_cn || ''}
                onChange={(e) => setSelectedDept({...selectedDept, name_cn: e.target.value})}
              />
            </FormControl>

            <FormControl 
              component="fieldset" 
              sx={{ mb: 2, border: 'none', '& fieldset': { border: 'none', p: 0 } }}
            >
              <FormLabel>部門類型</FormLabel>
              <RadioGroup
                value={selectedDept?.type || ''}
                onChange={(e) => setSelectedDept({...selectedDept, type: e.target.value})}
                orientation="horizontal"
                sx={{
                  gap: 2,
                  '& .MuiRadio-root': {
                    border: 'none',
                    px: 1,
                    py: 0.5,
                    bgcolor: 'background.level1',
                    opacity: 0.8,
                    borderRadius: 'sm'
                  }
                }}
              >
                <Radio value="E" label="費用中心" />
                <Radio value="C" label="成本中心" />
                <Radio value="P" label="利潤中心" />
              </RadioGroup>
            </FormControl>

            <Box sx={{ display: 'flex', gap: 2 }}>
              <FormControl sx={{ mb: 2, flex: 1 }}>
                <FormLabel>部門主管</FormLabel>
                <Input
                  value={selectedDept?.leader || ''}
                  onChange={(e) => setSelectedDept({...selectedDept, leader: e.target.value})}
                />
              </FormControl>

              <FormControl sx={{ mb: 2, flex: 1 }}>
                <FormLabel>部門副主管</FormLabel>
                <Input
                  value={selectedDept?.deputy || ''}
                  onChange={(e) => setSelectedDept({...selectedDept, deputy: e.target.value})}
                />
              </FormControl>
            </Box>

            <FormControl sx={{ mb: 2 }}>
              <FormLabel>上級部門</FormLabel>
              <Select
                value={selectedDept?.parent || ''}
                onChange={(e, value) => setSelectedDept({...selectedDept, parent: value})}
              >
                <Option value={null}>無</Option>
                {deptList
                  .filter(dept => dept.id !== selectedDept?.id)
                  .map(dept => (
                    <Option key={dept.id} value={dept.id}>
                      {dept.name_cn}
                    </Option>
                  ))}
              </Select>
            </FormControl>

            <FormControl sx={{ mb: 2 }}>
              <FormLabel>詳細地址</FormLabel>
              <Textarea
                value={selectedDept?.area || ''}
                onChange={(e) => setSelectedDept({...selectedDept, area: e.target.value})}
                minRows={3}
                maxRows={5}
                sx={{
                  minHeight: '100px',
                  '--Textarea-radius': '8px',
                  '--Textarea-focusedThickness': '2px',
                  lineHeight: 1.5,
                  fontFamily: 'inherit'
                }}
                placeholder="請輸入完整地址，例如：
123 Main Street, Suite 456,
City, State 12345,
Country"
              />
            </FormControl>

            <Box sx={{ display: 'flex', gap: 2 }}>
              <FormControl sx={{ mb: 2, flex: 1 }}>
                <FormLabel>經度</FormLabel>
                <Input
                  type="number"
                  value={selectedDept?.longitude || ''}
                  onChange={(e) => setSelectedDept({...selectedDept, longitude: e.target.value})}
                />
              </FormControl>

              <FormControl sx={{ mb: 2, flex: 1 }}>
                <FormLabel>緯度</FormLabel>
                <Input
                  type="number"
                  value={selectedDept?.latitude || ''}
                  onChange={(e) => setSelectedDept({...selectedDept, latitude: e.target.value})}
                />
              </FormControl>
            </Box>

            <Box sx={{ 
              display: 'flex', 
              gap: 2, 
              mt: 2,
              justifyContent: 'space-between' // 改為space-between以支持左右布局
            }}>
              <Button 
                variant="outlined" 
                color="primary"
                onClick={handleGetCoordinates}
                disabled={!selectedDept?.area || isLoading}
                loading={isLoading}
              >
                {isLoading ? '獲取中...' : '取得經緯度'}
              </Button>
              <Box sx={{ display: 'flex', gap: 2 }}>
                <Button 
                  variant="outlined" 
                  color="neutral" 
                  onClick={() => setEditModalOpen(false)}
                >
                  取消
                </Button>
                <Button type="submit">
                  保存修改
                </Button>
              </Box>
            </Box>
          </form>
        </ModalDialog>
      </Modal>

      {/* 添加 ToastContainer */}
      <ToastContainer
        position="top-right"
        autoClose={3000}
        hideProgressBar={false}
        newestOnTop={false}
        closeOnClick
        rtl={false}
        pauseOnFocusLoss
        draggable
        pauseOnHover
      />
    </Box>
  );
};

export default OrgDept;
