import { useState, useEffect } from 'react';
import {
  Modal,
  ModalDialog,
  DialogTitle,
  DialogContent,
  Stack,
  FormControl,
  FormLabel,
  Input,
  Select,
  Option,
  Button,
  Box,
} from '@mui/joy';

const FunctionOperator = ({ open, onClose, functionData, onSave, existingFunctions }) => {
  const [formData, setFormData] = useState({
    no: '',
    module: '',
    item_cn: '',
    item_en: '',
    type: 'f',
    route: '',
    level: '1',
    icon: '',
  });

  const [errors, setErrors] = useState({}); // 用於存儲錯誤信息

  useEffect(() => {
    if (functionData) {
      setFormData(functionData);
    } else {
      // 如果是新增，重置表單
      setFormData({
        no: '',
        module: '',
        item_cn: '',
        item_en: '',
        type: 'f',
        route: '',
        level: '1',
        icon: '',
      });
    }
  }, [functionData]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    validateForm({ ...formData, [name]: value }); // 每次輸入時進行驗證
  };

  const handleSubmit = async () => {
    if (Object.keys(errors).length === 0) {
      try {
        const url = functionData 
          ? `/api/system/function/${functionData.uid}`
          : '/api/system/function';
        
        const method = functionData ? 'PUT' : 'POST';
        
        const response = await fetch(url, {
          method,
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(formData),
        });

        if (!response.ok) {
          throw new Error('Failed to save function');
        }

        const result = await response.json();

        // 獲取完整的功能列表
        const functionResponse = await fetch('/api/system/function');
        if (!functionResponse.ok) {
          throw new Error('Failed to fetch updated function list');
        }

        const updatedFunctionList = await functionResponse.json();
        
        // 更新 LocalStorage 中的完整列表
        if (Array.isArray(updatedFunctionList)) {
          localStorage.setItem('functionList', JSON.stringify(updatedFunctionList));
          console.log('LocalStorage updated with full function list');
        }

        onSave(result);
        onClose();
      } catch (error) {
        console.error('Error saving function:', error);
      }
    }
  };

  const validateForm = (data) => {
    const newErrors = {};
    const existingNos = existingFunctions.map(func => func.no.toString());
    const existingNames = existingFunctions.filter(func => func.module === data.module);

    // 檢查編號是否重複
    if (existingNos.includes(data.no.toString()) && (!functionData || functionData.no !== data.no)) {
      newErrors.no = '編號不能重複';
    }

    // 檢查同模組中中英文名稱是否相同
    if (existingNames.some(func => func.item_cn === data.item_cn && func.item_en === data.item_en && func.uid !== data.uid)) {
      newErrors.names = '同模組中中文和英文名稱不能相同';
    }

    setErrors(newErrors);
  };

  return (
    <Modal open={open} onClose={onClose}>
      <ModalDialog
        sx={{
          maxWidth: 500,
          borderRadius: 'md',
          p: 3,
          boxShadow: 'lg',
        }}
      >
        <DialogTitle>
          {functionData ? '編輯功能' : '新增功能'}
        </DialogTitle>
        <DialogContent>
          <Stack spacing={2}>
            <FormControl>
              <FormLabel>編號</FormLabel>
              <Input
                name="no"
                value={formData.no}
                onChange={handleChange}
                placeholder="請輸入編號"
                error={!!errors.no}
                helperText={errors.no}
              />
            </FormControl>

            <FormControl>
              <FormLabel>模組</FormLabel>
              <Input
                name="module"
                value={formData.module}
                onChange={handleChange}
                placeholder="請輸入模組名稱"
              />
            </FormControl>

            <FormControl>
              <FormLabel>中文名稱</FormLabel>
              <Input
                name="item_cn"
                value={formData.item_cn}
                onChange={handleChange}
                placeholder="請輸入中文名稱"
              />
            </FormControl>

            <FormControl>
              <FormLabel>英文名稱</FormLabel>
              <Input
                name="item_en"
                value={formData.item_en}
                onChange={handleChange}
                placeholder="請輸入英文名稱"
              />
            </FormControl>

            <FormControl>
              <FormLabel>類型</FormLabel>
              <Select
                name="type"
                value={formData.type}
                onChange={(_, value) => handleChange({ target: { name: 'type', value } })}
              >
                <Option value="f">功能</Option>
                <Option value="sf">附屬功能</Option>
              </Select>
            </FormControl>

            <FormControl>
              <FormLabel>路由</FormLabel>
              <Input
                name="route"
                value={formData.route}
                onChange={handleChange}
                placeholder="請輸入路由"
              />
            </FormControl>

            <FormControl>
              <FormLabel>功能層級</FormLabel>
              <Input
                name="level"
                value={formData.level}
                onChange={handleChange}
                placeholder="請輸入功能層級"
              />
            </FormControl>

            <FormControl>
              <FormLabel>圖標</FormLabel>
              <Input
                name="icon"
                value={formData.icon}
                onChange={handleChange}
                placeholder="請輸入圖標名稱"
              />
            </FormControl>

            {errors.names && <FormControl>
              <FormLabel>名稱錯誤</FormLabel>
              <Input
                value={errors.names}
                disabled
                placeholder="請檢查中文和英文名稱"
              />
            </FormControl>}

            <Box sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end', mt: 2 }}>
              <Button
                variant="plain"
                color="neutral"
                onClick={onClose}
              >
                取消
              </Button>
              <Button
                onClick={handleSubmit}
              >
                保存
              </Button>
            </Box>
          </Stack>
        </DialogContent>
      </ModalDialog>
    </Modal>
  );
};

export default FunctionOperator;
