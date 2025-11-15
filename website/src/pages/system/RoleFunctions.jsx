import React, { useEffect, useState } from 'react';
import {
  Box,
  Typography,
  Button,
  List,
  ListItem,
  ListItemContent,
  Checkbox,
  Switch,
  FormControl,
  FormLabel,
  Select,
  Option,
  Card,
  CardOverflow,
  Divider,
  IconButton,
  Alert,
  Modal,
  ModalDialog,
  DialogTitle,
  DialogContent,
  DialogActions,
} from '@mui/joy';
import KeyboardDoubleArrowLeftIcon from '@mui/icons-material/KeyboardDoubleArrowLeft';
import KeyboardDoubleArrowRightIcon from '@mui/icons-material/KeyboardDoubleArrowRight';
import KeyboardArrowLeftIcon from '@mui/icons-material/KeyboardArrowLeft';
import KeyboardArrowRightIcon from '@mui/icons-material/KeyboardArrowRight';
import '../../styles/tableStyles.css';
import '../../styles/trasferListStyle.css';

const RoleFunctions = () => {
  const [roles, setRoles] = useState([]);
  const [selectedRole, setSelectedRole] = useState('');
  const [checked, setChecked] = useState([]);
  const [left, setLeft] = useState([]);
  const [right, setRight] = useState([]);
  const [moduleFilter, setModuleFilter] = useState('all');
  const [selectAll, setSelectAll] = useState(false);
  const [modules, setModules] = useState([]);
  const [allReadOnly, setAllReadOnly] = useState(false);
  const [allReadWrite, setAllReadWrite] = useState(false);
  const [alertOpen, setAlertOpen] = useState(false);
  const [alertMessage, setAlertMessage] = useState('');
  const [alertType, setAlertType] = useState('info');
  const [confirmOpen, setConfirmOpen] = useState(false);

  useEffect(() => {
    fetchRoles();
    fetchFunctions();
  }, []);

  const fetchRoles = async () => {
    try {
      const response = await fetch('/api/roles/');
      const data = await response.json();
      if (data.success) {
        setRoles(data.data);
      }
    } catch (error) {
      console.error('Error fetching roles:', error);
    }
  };

  const fetchFunctions = async () => {
    try {
      const response = await fetch('/api/system/function');
      if (!response.ok) {
        throw new Error('Failed to fetch functions');
      }
      const data = await response.json();
      const formattedData = Array.isArray(data) ? data.map(func => ({
        id: func.uid,
        no: func.no,
        function: func.item_cn,
        desc: func.item_en,
        module: func.module,
        type: func.type,
        route: func.route,
        level: func.level,
        icon: func.icon
      })) : [];

      const uniqueModules = [...new Set(formattedData.map(func => func.module))];
      setModules(uniqueModules);
      setLeft(formattedData);
    } catch (error) {
      console.error('Error fetching functions:', error);
      setLeft([]);
    }
  };

  const handleRoleChange = async (value) => {
    const roleId = value;
    setSelectedRole(roleId);

    try {
      const response = await fetch(`/api/roles/function/${roleId}`);
      const data = await response.json();
      
      if (data.success) {
        setRight(data.data.map(func => ({
          ...func,
          permission: func.permission || 'r'
        })));
        setLeft(prev => prev.filter(item =>
          !data.data.find(func => func.id === item.id)
        ));
      } else {
        setRight([]);
        fetchFunctions();
      }
    } catch (error) {
      console.error('Error fetching role functions:', error);
      setRight([]);
      fetchFunctions();
    }
  };

  const handleToggle = (value) => {
    const isChecked = checked.some(item => item.id === value.id);
    let newChecked;

    if (!isChecked) {
      newChecked = [...checked, value];
    } else {
      newChecked = checked.filter(item => item.id !== value.id);
    }
    setChecked(newChecked);
  };

  const handleAllRight = () => {
    setRight(right.concat(left));
    setLeft([]);
  };

  const handleCheckedRight = () => {
    setRight(right.concat(checked));
    setLeft(left.filter((value) => !checked.some(item => item.id === value.id)));
    setChecked([]);
  };

  const handleCheckedLeft = () => {
    setLeft(left.concat(checked));
    setRight(right.filter((value) => !checked.some(item => item.id === value.id)));
    setChecked([]);
  };

  const handleAllLeft = () => {
    setLeft(left.concat(right));
    setRight([]);
  };

  const handlePermissionChange = (func) => (event) => {
    const newRight = right.map((item) =>
      item.id === func.id ? { ...item, permission: event.target.checked ? 'w' : 'r' } : item
    );
    setRight(newRight);
  };

  const handleModuleFilterChange = (value) => {
    setModuleFilter(value);
    setSelectAll(false);
    setChecked([]);
  };

  const handleSelectAllChange = (event) => {
    setSelectAll(event.target.checked);
    if (event.target.checked) {
      const filteredItems = left.filter(item =>
        moduleFilter === 'all' || item.module === moduleFilter
      );
      setChecked(filteredItems);
    } else {
      setChecked([]);
    }
  };

  const handleAllReadOnly = (event) => {
    setAllReadOnly(event.target.checked);
    setAllReadWrite(false);
    if (event.target.checked) {
      const newRight = right.map(item => ({
        ...item,
        permission: 'r'
      }));
      setRight(newRight);
    }
  };

  const handleAllReadWrite = (event) => {
    setAllReadWrite(event.target.checked);
    setAllReadOnly(false);
    if (event.target.checked) {
      const newRight = right.map(item => ({
        ...item,
        permission: 'w'
      }));
      setRight(newRight);
    }
  };

  const handleSaveRoleFunctions = async () => {
    if (!selectedRole) {
      setAlertType('warning');
      setAlertMessage('請選擇角色');
      setAlertOpen(true);
      return;
    }

    document.activeElement?.blur();
    
    setAlertType('confirm');
    setAlertMessage('是否確定分配角色功能權限？');
    setConfirmOpen(true);
  };

  const handleConfirm = async () => {
    setConfirmOpen(false);
    try {
      const response = await fetch(`/api/roles/function`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          role: selectedRole,
          functions: right.map(func => ({
            function: func.id,
            permission: func.permission
          }))
        }),
      });

      const data = await response.json();
      if (data.success) {
        setAlertType('success');
        setAlertMessage('角色功能分配成功');
        setAlertOpen(true);
        handleRoleChange(selectedRole);
      } else {
        setAlertType('error');
        setAlertMessage(data.error?.message || '保存失敗');
        setAlertOpen(true);
      }
    } catch (error) {
      console.error('Error saving role functions:', error);
      setAlertType('error');
      setAlertMessage('保存失敗：' + error.message);
      setAlertOpen(true);
    }
  };

  const filteredItems = left.filter(item =>
    moduleFilter === 'all' || item.module === moduleFilter
  );

  return (
    <div className="accounts-table-container" style={{ height: 'calc(100vh - 60px)' }}>
      <Box sx={{ 
        display: 'flex', 
        alignItems: 'center',
        gap: 2, 
        mb: 1
      }}>
        {/* 模組篩選 */}
        <FormControl size="sm" sx={{ minWidth: 200 }}>
          <FormLabel>模組篩選</FormLabel>
          <Select
            value={moduleFilter}
            onChange={(_, value) => handleModuleFilterChange(value)}
          >
            <Option value="all">全部</Option>
            {modules.map((module) => (
              <Option key={module} value={module}>{module}</Option>
            ))}
          </Select>
        </FormControl>

        <Box sx={{ flex: 1 }} />

        {/* 角色選擇 */}
        <FormControl size="sm" sx={{ minWidth: 200 }}>
          <FormLabel>選擇角色</FormLabel>
          <Select
            value={selectedRole}
            onChange={(_, value) => handleRoleChange(value)}
            placeholder="請選擇角色"
          >
            {roles.map((role) => (
              <Option key={role.id} value={role.id}>{role.desc}</Option>
            ))}
          </Select>
        </FormControl>

        <Button
          size="sm"
          disabled={!selectedRole}
          onClick={handleSaveRoleFunctions}
        >
          確定分配角色功能
        </Button>
      </Box>

      <div className="accounts-table-wrapper" style={{ height: 'calc(100% - 60px)' }}>
        <Box sx={{ 
          display: 'grid', 
          gridTemplateColumns: '4fr 1fr 4fr',
          gap: 1,
          height: 'calc(100% - 20px)',
          width: '90%',
          maxWidth: '1400px',
          justifyContent: 'center',
          p: 1,
          bgcolor: 'transparent',
          mx: 'auto'
        }}>
          {/* 左側列表 */}
          <Card className="transfer-card">
            <CardOverflow>
              <Typography
                level="title-lg"
                className="transfer-card-title"
              >
                可用功能列表
              </Typography>
            </CardOverflow>
            <List className="transfer-list">
              {filteredItems.map((func) => (
                <ListItem
                  key={func.id}
                  startAction={
                    <Checkbox
                      checked={checked.some(item => item.id === func.id)}
                      onChange={() => handleToggle(func)}
                      sx={{ 
                        mr: 1,
                        alignSelf: 'flex-start',
                        mb: 2
                      }}
                    />
                  }
                  sx={{
                    gap: 1.5,
                    pl: 5,
                    alignItems: 'flex-start'
                  }}
                  className="transfer-list-item"
                >
                  <ListItemContent>
                    <Typography level="title-sm">
                      {func.no} {func.function}
                    </Typography>
                    <Typography level="body-sm">
                      {func.module}
                    </Typography>
                  </ListItemContent>
                </ListItem>
              ))}
            </List>
          </Card>

          {/* 中間按鈕組 */}
          <Box sx={{ 
            display: 'flex', 
            flexDirection: 'column',
            gap: 3,
            alignItems: 'center',
            justifyContent: 'center',
            height: '100%',
            minHeight: '300px'
          }}>
            <IconButton
              variant="outlined"
              disabled={left.length === 0}
              onClick={handleAllRight}
            >
              <KeyboardDoubleArrowRightIcon />
            </IconButton>
            <IconButton
              variant="outlined"
              disabled={checked.length === 0}
              onClick={handleCheckedRight}
            >
              <KeyboardArrowRightIcon />
            </IconButton>
            <IconButton
              variant="outlined"
              disabled={checked.length === 0}
              onClick={handleCheckedLeft}
            >
              <KeyboardArrowLeftIcon />
            </IconButton>
            <IconButton
              variant="outlined"
              disabled={right.length === 0}
              onClick={handleAllLeft}
            >
              <KeyboardDoubleArrowLeftIcon />
            </IconButton>
          </Box>

          {/* 右側列表 */}
          <Card className="transfer-card">
            <CardOverflow>
              <Box sx={{
                bgcolor: 'var(--TableCell-headBackground)',
                p: 1,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                borderBottom: '1px solid',
                borderColor: 'divider',
                boxShadow: '0 2px 2px rgba(0,0,0,0.2)',
                width: '100%'
              }}>
                <Typography level="title-lg" sx={{ pl: '8px' }}>
                  已分配功能
                </Typography>
                <Box sx={{ display: 'flex', gap: 2 }}>
                  <Switch
                    size="sm"
                    checked={allReadOnly}
                    onChange={(event) => handleAllReadOnly(event)}
                    slotProps={{
                      label: { children: '全部唯讀' }
                    }}
                  />
                  <Switch
                    size="sm"
                    checked={allReadWrite}
                    onChange={(event) => handleAllReadWrite(event)}
                    slotProps={{
                      label: { children: '全部讀寫' }
                    }}
                  />
                </Box>
              </Box>
            </CardOverflow>
            <List className="transfer-list">
              {right.map((func) => (
                <ListItem
                  key={func.id}
                  startAction={
                    <Checkbox
                      checked={checked.some(item => item.id === func.id)}
                      onChange={() => handleToggle(func)}
                      sx={{ 
                        mr: 1,
                        alignSelf: 'flex-start',
                        mb: 1
                      }}
                    />
                  }
                  sx={{
                    gap: 1.5,
                    pl: 5,
                    alignItems: 'flex-start'
                  }}
                  endAction={
                    <Switch
                      size="sm"
                      checked={func.permission === 'w'}
                      onChange={handlePermissionChange(func)}
                      slotProps={{
                        label: { children: func.permission === 'w' ? '讀寫' : '唯讀' }
                      }}
                    />
                  }
                  className="transfer-list-item"
                >
                  <ListItemContent>
                    <Typography level="title-sm">
                      {func.no} {func.function}
                    </Typography>
                    <Typography level="body-sm">
                      {func.desc}
                    </Typography>
                  </ListItemContent>
                </ListItem>
              ))}
            </List>
          </Card>
        </Box>
      </div>

      {/* 確認對話框 */}
      <Modal open={confirmOpen} onClose={() => setConfirmOpen(false)}>
        <ModalDialog variant="outlined" role="alertdialog">
          <DialogTitle>
            確認
          </DialogTitle>
          <DialogContent>
            {alertMessage}
          </DialogContent>
          <DialogActions>
            <Button
              variant="plain"
              color="neutral"
              onClick={() => setConfirmOpen(false)}
            >
              取消
            </Button>
            <Button onClick={handleConfirm}>
              確認
            </Button>
          </DialogActions>
        </ModalDialog>
      </Modal>

      {/* 提示訊息 */}
      {alertOpen && (
        <Alert
          variant="soft"
          color={alertType === 'success' ? 'success' : 'danger'}
          sx={{
            position: 'fixed',
            bottom: 16,
            right: 16,
            zIndex: 9999,
          }}
          onClose={() => setAlertOpen(false)}
        >
          {alertMessage}
        </Alert>
      )}
    </div>
  );
};

export default RoleFunctions;
