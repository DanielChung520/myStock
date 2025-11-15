import { useEffect, useState } from 'react';
import {
  Sheet,
  Table,
  Button,
  IconButton,
  Typography,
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
  Box,
  Divider,
  Alert,
  useColorScheme,
} from '@mui/joy';
import AddIcon from '@mui/icons-material/Add';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import VisibilityIcon from '@mui/icons-material/Visibility';
import VisibilityOffIcon from '@mui/icons-material/VisibilityOff';
import ClearIcon from '@mui/icons-material/Clear';
import '../../styles/tableStyles.css';

const securityLevelMap = {
  "1": "系統管理員最高權限",
  "2": "系統管理一般權限",
  "3": "使用者最高權限",
  "4": "使用者一般權限"
};

const Accounts = () => {
  const [users, setUsers] = useState([]);
  const [order, setOrder] = useState('asc');
  const [orderBy, setOrderBy] = useState('userid'); // 假設用戶名字段為 userid
  const [isDialogOpen, setDialogOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);
  const [userData, setUserData] = useState({ id: '', userid: '', nickname: '', org: '', empno: '', email: '', phone: '', remark: '', password: '', confirmPassword: '', role: '' });
  const [showPassword, setShowPassword] = useState(false);
  const [passwordError, setPasswordError] = useState('');
  const [alertOpen, setAlertOpen] = useState(false);
  const [alertTitle, setAlertTitle] = useState('');
  const [alertMessage, setAlertMessage] = useState('');
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [pendingUserId, setPendingUserId] = useState(null);
  const { mode } = useColorScheme(); // 獲取當前主題模式

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      const response = await fetch('/api/users/', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      if (!response.ok) {
        throw new Error('Failed to fetch users');
      }
      const data = await response.json();
      if (data.success) {
        setUsers(data.data);
      } else {
        console.error('API返回錯誤:', data.error);
      }
    } catch (error) {
      console.error('獲取用戶列表失敗:', error);
    }
  };

  const handleSort = (property) => {
    const isAsc = orderBy === property && order === 'asc';
    setOrder(isAsc ? 'desc' : 'asc');
    setOrderBy(property);
  };

  const handleEdit = (userId) => {
    const userToEdit = users.find(user => user.userid === userId);
    setUserData(userToEdit);
    setCurrentUser(userId);
    setDialogOpen(true);
  };

  const handleDelete = async (userId) => {
    const confirmed = window.confirm('確定要刪除這個用戶嗎？');
    if (confirmed) {
      try {
        const response = await fetch(`/api/users/${userId}`, {
          method: 'DELETE',
          headers: {
            'Content-Type': 'application/json',
          },
        });

        if (!response.ok) {
          throw new Error('Failed to delete user');
        }

        // 刪除成功後重新獲取用戶列表
        fetchUsers();
      } catch (error) {
        console.error('刪除用戶失敗:', error);
      }
    }
  };

  const handleAddUser = () => {
    setUserData({ 
      id: '', 
      userid: '', 
      nickname: '', 
      org: '', 
      empno: '', 
      email: '', 
      phone: '', 
      remark: '', 
      password: '', 
      confirmPassword: '',
      role: '4' // 設置默認角色為 "使用者一般權限"
    });
    setCurrentUser(null);
    setDialogOpen(true);
  };

  const handleDialogClose = () => {
    setDialogOpen(false);
    setCurrentUser(null);
    setPasswordError(''); // 重置密碼錯誤
  };

  const handleUserChange = (e) => {
    const { name, value } = e.target;
    setUserData({ ...userData, [name]: value });
  };

  const handleSaveUser = async () => {
    if (userData.password !== userData.confirmPassword) {
      alert('密碼不一致！');
      return;
    }

    try {
      const method = currentUser ? 'PUT' : 'POST';
      const url = currentUser ? `/api/users/${currentUser}` : '/api/users/';
      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          userid: userData.userid,
          nickname: userData.nickname,
          org: userData.org,
          empno: userData.empno,
          email: userData.email,
          phone: userData.phone,
          remark: userData.remark,
          password: userData.password,
          role: userData.role // 添加角色
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to save user');
      }

      fetchUsers();
      handleDialogClose();
    } catch (error) {
      console.error('保存用戶失敗:', error);
    }
  };

  const handleConfirmPasswordBlur = () => {
    if (userData.password !== userData.confirmPassword) {
      setPasswordError('密碼不一致！');
    } else {
      setPasswordError('');
    }
  };

  const handleClearConfirmPassword = () => {
    setUserData({ ...userData, confirmPassword: '' }); // 清空確認密碼欄位
    setPasswordError(''); // 清除錯誤提示
  };

  const handleResetPassword = (userId) => {
    setPendingUserId(userId);
    setAlertTitle('密碼初始化確認');
    setAlertMessage('確定要初始化密碼為 "bioengy" 嗎？');
    setConfirmOpen(true);
  };

  const handleConfirmReset = async () => {
    setConfirmOpen(false);
    try {
      const response = await fetch(`/api/users/reset-password/${pendingUserId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ newPassword: 'bioengy' }),
      });

      if (!response.ok) {
        throw new Error('Failed to reset password');
      }

      setAlertTitle('密碼初始化成功');
      setAlertMessage('密碼已成功初始化為 "bioengy"');
      setAlertOpen(true);
      fetchUsers();
    } catch (error) {
      console.error('初始化密碼失敗:', error);
      setAlertTitle('初始化密碼失敗');
      setAlertMessage('初始化密碼失敗，請重試。');
      setAlertOpen(true);
    }
  };

  const handleCancelReset = () => {
    setConfirmOpen(false);
    setPendingUserId(null);
  };

  const handleCloseAlert = () => {
    setAlertOpen(false);
  };

  const sortedUsers = users.sort((a, b) => {
    if (a[orderBy] < b[orderBy]) {
      return order === 'asc' ? -1 : 1;
    }
    if (a[orderBy] > b[orderBy]) {
      return order === 'asc' ? 1 : -1;
    }
    return 0;
  });

  const checkUserIdUnique = async (userid) => {
    try {
      const response = await fetch(`/api/users/${userid}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        return data.error ? false : true; // 如果返回錯誤，則用戶名已存在
      } else {
        throw new Error('Failed to check user ID uniqueness');
      }
    } catch (error) {
      console.error('檢查用戶名唯一性失敗:', error);
      return false; // 默認返回 false
    }
  };

  const handleUserIdBlur = async () => {
    // 只有在新增用戶時才檢查唯一性
    if (!currentUser && userData.userid) { // 確保 userid 有值
      const isUnique = await checkUserIdUnique(userData.userid);
      if (!isUnique) {
        alert('用戶名已存在，請選擇其他用戶名。');
        setUserData({ ...userData, userid: '' }); // 清空用戶名欄位
      }
    }
  };

  const handleUserIdKeyDown = async (e) => {
    if (e.key === 'Enter') {
      await handleUserIdBlur();
    }
  };

  return (
    <div className="accounts-table-container">
      <Box sx={{ display: 'flex', alignItems: 'center', mb:2 }}>
        <Box sx={{ flex: 1 }} />
        <Button
          startDecorator={<AddIcon />}
          onClick={handleAddUser}
          size="sm"
        >
          新增用戶
        </Button>
      </Box>

      <div className="accounts-table-wrapper">
        <Table
          stickyHeader
          hoverRow
          className="accounts-table"
        >
          <thead>
            <tr>
              <th style={{ width: '120px' }}>用戶名</th>
              <th style={{ width: '80px' }}>暱稱</th>
              <th style={{ width: '120px' }}>公司組織</th>
              <th style={{ width: '80px' }}>工號</th>
              <th style={{ width: '180px' }}>角色</th>
              <th style={{ width: '150px' }}>郵件</th>
              <th style={{ width: '120px' }}>聯繫電話</th>
              <th style={{ minWidth: '200px' }}>備註</th>
              <th style={{ width: '140px' }}>創建日期</th>
              <th style={{ width: '140px' }}>更新日期</th>
              <th style={{ width: '200px' }}>操作</th>
            </tr>
          </thead>
          <tbody>
            {sortedUsers.map((user) => (
              <tr key={user.uuid}>
                <td>{user.userid}</td>
                <td>{user.nickname}</td>
                <td>{user.org}</td>
                <td>{user.empno}</td>
                <td>{securityLevelMap[user.role] || user.role}</td>
                <td>{user.email}</td>
                <td>{user.phone}</td>
                <td>{user.remark}</td>
                <td>{new Date(user.created_at).toLocaleString()}</td>
                <td>{new Date(user.updated_at).toLocaleString()}</td>
                <td>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <IconButton
                      size="sm"
                      variant="plain"
                      color="neutral"
                      onClick={() => handleEdit(user.userid)}
                    >
                      <EditIcon />
                    </IconButton>
                    <IconButton
                      size="sm"
                      variant="plain"
                      color="danger"
                      onClick={() => handleDelete(user.userid)}
                    >
                      <DeleteIcon />
                    </IconButton>
                    <Button
                      size="sm"
                      variant="soft"
                      color="neutral"
                      onClick={() => handleResetPassword(user.userid)}
                    >
                      密碼初始化
                    </Button>
                  </Box>
                </td>
              </tr>
            ))}
          </tbody>
        </Table>
      </div>

      <Modal open={isDialogOpen} onClose={handleDialogClose}>
        <ModalDialog
          sx={{
            maxWidth: 500,
            borderRadius: 'md',
            p: 3,
            boxShadow: 'lg',
          }}
        >
          <DialogTitle>
            {currentUser ? '編輯用戶' : '新增用戶'}
          </DialogTitle>
          <DialogContent>
            <Stack spacing={2}>
              <FormControl>
                <FormLabel>用戶名</FormLabel>
                <Input
                  autoFocus
                  name="userid"
                  value={userData.userid}
                  onChange={handleUserChange}
                  onBlur={handleUserIdBlur}
                  onKeyDown={handleUserIdKeyDown}
                />
              </FormControl>

              <FormControl>
                <FormLabel>暱稱</FormLabel>
                <Input
                  name="nickname"
                  value={userData.nickname}
                  onChange={handleUserChange}
                />
              </FormControl>

              <FormControl>
                <FormLabel>公司組織</FormLabel>
                <Input
                  name="org"
                  value={userData.org}
                  onChange={handleUserChange}
                />
              </FormControl>

              <FormControl>
                <FormLabel>工號</FormLabel>
                <Input
                  name="empno"
                  value={userData.empno}
                  onChange={handleUserChange}
                />
              </FormControl>

              <FormControl>
                <FormLabel>角色</FormLabel>
                <Select
                  name="role"
                  value={userData.role || ''}
                  onChange={(e) => setUserData({ ...userData, role: e.target.value })}
                >
                  <Option value="1">系統管理員最高權限</Option>
                  <Option value="2">系統管理一般權限</Option>
                  <Option value="3">使用者最高權限</Option>
                  <Option value="4">使用者一般權限</Option>
                </Select>
              </FormControl>

              <FormControl>
                <FormLabel>電子郵件</FormLabel>
                <Input
                  name="email"
                  value={userData.email}
                  onChange={handleUserChange}
                />
              </FormControl>

              <FormControl>
                <FormLabel>聯繫電話</FormLabel>
                <Input
                  name="phone"
                  value={userData.phone}
                  onChange={handleUserChange}
                />
              </FormControl>

              <FormControl>
                <FormLabel>備註</FormLabel>
                <Input
                  name="remark"
                  value={userData.remark}
                  onChange={handleUserChange}
                />
              </FormControl>

              {!currentUser && (
                <>
                  <FormControl error={!!passwordError}>
                    <FormLabel>密碼</FormLabel>
                    <Input
                      name="password"
                      type={showPassword ? 'text' : 'password'}
                      value={userData.password}
                      onChange={handleUserChange}
                      endDecorator={
                        <IconButton
                          onClick={() => setShowPassword(!showPassword)}
                        >
                          {showPassword ? <VisibilityOffIcon /> : <VisibilityIcon />}
                        </IconButton>
                      }
                    />
                  </FormControl>

                  <FormControl error={!!passwordError}>
                    <FormLabel>確認密碼</FormLabel>
                    <Input
                      name="confirmPassword"
                      type={showPassword ? 'text' : 'password'}
                      value={userData.confirmPassword}
                      onChange={handleUserChange}
                      onBlur={handleConfirmPasswordBlur}
                      endDecorator={
                        <>
                          <IconButton
                            onClick={() => setShowPassword(!showPassword)}
                          >
                            {showPassword ? <VisibilityOffIcon /> : <VisibilityIcon />}
                          </IconButton>
                          {passwordError && (
                            <IconButton
                              onClick={handleClearConfirmPassword}
                            >
                              <ClearIcon />
                            </IconButton>
                          )}
                        </>
                      }
                    />
                    {passwordError && (
                      <Typography level="body-xs" color="danger">
                        {passwordError}
                      </Typography>
                    )}
                  </FormControl>
                </>
              )}

              <Box sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end', mt: 2 }}>
                <Button
                  variant="plain"
                  color="neutral"
                  onClick={handleDialogClose}
                >
                  取消
                </Button>
                <Button
                  onClick={handleSaveUser}
                >
                  {currentUser ? '保存' : '新增'}
                </Button>
              </Box>
            </Stack>
          </DialogContent>
        </ModalDialog>
      </Modal>

      {/* 確認對話框 */}
      <Modal open={confirmOpen} onClose={() => setConfirmOpen(false)}>
        <ModalDialog
          variant="outlined"
          role="alertdialog"
        >
          <DialogTitle>
            {alertTitle}
          </DialogTitle>
          <DialogContent>
            {alertMessage}
          </DialogContent>
          <Box sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end', mt: 2 }}>
            <Button
              variant="plain"
              color="neutral"
              onClick={() => setConfirmOpen(false)}
            >
              取消
            </Button>
            <Button
              onClick={handleConfirmReset}
            >
              確認
            </Button>
          </Box>
        </ModalDialog>
      </Modal>

      {/* 結果提示對話框 */}
      {alertOpen && (
        <Alert
          variant="soft"
          color={alertType === 'success' ? 'success' : 'danger'}
          onClose={() => setAlertOpen(false)}
          sx={{
            position: 'fixed',
            bottom: 16,
            right: 16,
            zIndex: 9999,
          }}
        >
          {alertMessage}
        </Alert>
      )}
    </div>
  );
};

export default Accounts;
