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
} from '@mui/joy';
import AddIcon from '@mui/icons-material/Add';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import { v4 as uuidv4 } from 'uuid';
import '../../styles/tableStyles.css';

const Roles = () => {
  const [roles, setRoles] = useState([]);
  const [order, setOrder] = useState('asc');
  const [orderBy, setOrderBy] = useState('role');
  const [isDialogOpen, setDialogOpen] = useState(false);
  const [currentRole, setCurrentRole] = useState(null);
  const [roleData, setRoleData] = useState({ id: '', role: '', desc: '', security_level: '', remark: '' });

  useEffect(() => {
    fetchRoles();
  }, []);

  const fetchRoles = async () => {
    try {
      const response = await fetch('/api/roles/', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
        redirect: 'manual'
      });
      if (!response.ok) {
        throw new Error('Failed to fetch roles');
      }
      const data = await response.json();
      if (data.success) {
        setRoles(data.data);
      } else {
        console.error('API返回錯誤:', data.error);
      }
    } catch (error) {
      console.error('獲取角色列表失敗:', error);
    }
  };

  const handleSort = (property) => {
    const isAsc = orderBy === property && order === 'asc';
    setOrder(isAsc ? 'desc' : 'asc');
    setOrderBy(property);
  };

  const handleEdit = (roleId) => {
    const roleToEdit = roles.find(role => role.id === roleId);
    setRoleData(roleToEdit);
    setCurrentRole(roleId);
    setDialogOpen(true);
  };

  const handleDelete = async (roleId) => {
    const confirmed = window.confirm('確定要刪除這個角色嗎？');
    if (confirmed) {
      try {
        const response = await fetch(`/api/roles/${roleId}`, {
          method: 'DELETE',
          headers: {
            'Content-Type': 'application/json',
          },
        });

        if (!response.ok) {
          throw new Error('Failed to delete role');
        }

        // 刪除成功後重新獲取角色列表
        fetchRoles();
      } catch (error) {
        console.error('刪除角色失敗:', error);
      }
    }
  };

  const handleAddRole = () => {
    setRoleData({ id: uuidv4(), role: '', desc: '', security_level: '', remark: '' });
    setCurrentRole(null);
    setDialogOpen(true);
  };

  const handleDialogClose = () => {
    setDialogOpen(false);
    setCurrentRole(null);
  };

  const handleRoleChange = (e) => {
    const { name, value } = e.target;
    setRoleData({ ...roleData, [name]: value });
  };

  const handleSaveRole = async () => {
    try {
      const method = currentRole ? 'PUT' : 'POST';
      const url = currentRole ? `/api/roles/${currentRole}` : '/api/roles/';
      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(roleData),
      });

      if (!response.ok) {
        throw new Error('Failed to save role');
      }

      fetchRoles(); // 重新獲取角色列表
      handleDialogClose();
    } catch (error) {
      console.error('保存角色失敗:', error);
    }
  };

  const sortedRoles = roles.sort((a, b) => {
    if (a[orderBy] < b[orderBy]) {
      return order === 'asc' ? -1 : 1;
    }
    if (a[orderBy] > b[orderBy]) {
      return order === 'asc' ? 1 : -1;
    }
    return 0;
  });

  // 安全級別映射
  const securityLevelMap = {
    "1": "系統管理員最高權限",
    "2": "系統管理一般權限",
    "3": "使用者最高權限",
    "4": "使用者一般權限"
  };

  return (
    <div className="accounts-table-container">
      <Box sx={{ 
        display: 'flex', 
        alignItems: 'center', 
        gap: 2, 
        mb: 2 
      }}>
        <Box sx={{ flex: 1 }} />
        <Button
          size="sm"
          startDecorator={<AddIcon />}
          onClick={() => {
            setRoleData({ id: '', role: '', desc: '', security_level: '', remark: '' });
            setCurrentRole(null);
            setDialogOpen(true);
          }}
        >
          新增角色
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
              <th>
                <Typography level="body-sm">角色名稱</Typography>
              </th>
              <th>
                <Typography level="body-sm">描述</Typography>
              </th>
              <th>
                <Typography level="body-sm">安全級別</Typography>
              </th>
              <th>
                <Typography level="body-sm">備註</Typography>
              </th>
              <th>
                <Typography level="body-sm">操作</Typography>
              </th>
            </tr>
          </thead>
          <tbody>
            {roles.map((role) => (
              <tr key={role.id}>
                <td>
                  <Typography level="body-sm">{role.role}</Typography>
                </td>
                <td>
                  <Typography level="body-sm">{role.desc}</Typography>
                </td>
                <td>
                  <Typography level="body-sm">
                    {securityLevelMap[role.security_level] || role.security_level}
                  </Typography>
                </td>
                <td>
                  <Typography level="body-sm">{role.remark}</Typography>
                </td>
                <td>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <IconButton
                      size="sm"
                      variant="plain"
                      color="neutral"
                      onClick={() => handleEdit(role.id)}
                    >
                      <EditIcon />
                    </IconButton>
                    <IconButton
                      size="sm"
                      variant="plain"
                      color="danger"
                      onClick={() => handleDelete(role.id)}
                    >
                      <DeleteIcon />
                    </IconButton>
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
            {currentRole ? '編輯角色' : '新增角色'}
          </DialogTitle>
          <DialogContent>
            <Stack spacing={2}>
              <FormControl>
                <FormLabel>角色名稱</FormLabel>
                <Input
                  autoFocus
                  name="role"
                  value={roleData.role}
                  onChange={handleRoleChange}
                />
              </FormControl>

              <FormControl>
                <FormLabel>描述</FormLabel>
                <Input
                  name="desc"
                  value={roleData.desc}
                  onChange={handleRoleChange}
                />
              </FormControl>

              <FormControl>
                <FormLabel>安全級別</FormLabel>
                <Select
                  name="security_level"
                  value={roleData.security_level}
                  onChange={(_, value) => handleRoleChange({ target: { name: 'security_level', value } })}
                >
                  <Option value="1">系統管理員最高權限</Option>
                  <Option value="2">系統管理一般權限</Option>
                  <Option value="3">使用者最高權限</Option>
                  <Option value="4">使用者一般權限</Option>
                </Select>
              </FormControl>

              <FormControl>
                <FormLabel>備註</FormLabel>
                <Input
                  name="remark"
                  value={roleData.remark}
                  onChange={handleRoleChange}
                />
              </FormControl>

              <Box sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end', mt: 2 }}>
                <Button
                  variant="plain"
                  color="neutral"
                  onClick={handleDialogClose}
                >
                  取消
                </Button>
                <Button
                  onClick={handleSaveRole}
                >
                  {currentRole ? '保存' : '新增'}
                </Button>
              </Box>
            </Stack>
          </DialogContent>
        </ModalDialog>
      </Modal>
    </div>
  );
};

export default Roles;
