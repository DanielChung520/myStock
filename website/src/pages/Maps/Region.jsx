import { useState, useEffect, useMemo } from 'react';
import {
  Box,
  Sheet,
  IconButton,
  Typography,
  Button,
  Modal,
  ModalDialog,
  ModalClose,
  Input,
  CircularProgress,
  Divider,
  Select,
  Option,
  FormControl,
  FormLabel
} from '@mui/joy';
import { DataGrid } from '@mui/x-data-grid';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import AddIcon from '@mui/icons-material/Add';
import mapDataService from './mapDataService';

// 修改 DataGrid 的样式配置
const getDataGridStyles = () => ({
  disableSelectionOnClick: true,
  disableColumnMenu: true,
  disableColumnFilter: true,
  hideFooterSelectedRowCount: true,
  pageSize: 100,
  rowsPerPageOptions: [100],
  sortingMode: 'server',
  initialState: {
    sorting: {
      sortModel: [{ field: 'region', sort: 'asc' }]
    }
  },
  sx: {
    border: '1px solid',
    borderColor: 'divider',
    borderRadius: 'sm',
    '& .MuiDataGrid-columnHeaders': {
      backgroundColor: 'background.level1',
      fontSize: 'var(--joy-fontSize-sm)',
      fontWeight: 'lg'
    }
  }
});

const Region = ({ selectedInfo }) => {
  console.log('Region component rendered with selectedInfo:', selectedInfo);
  
  const [loading, setLoading] = useState(true);
  const [openDialog, setOpenDialog] = useState(false);
  const [editMode, setEditMode] = useState(false);
  const [editingRegion, setEditingRegion] = useState({
    sort_no: '',
    region: '',
    division: '',
    responsable: '',
    contact: ''
  });
  const [deleteConfirmOpen, setDeleteConfirmOpen] = useState(false);
  const [regionToDelete, setRegionToDelete] = useState(null);
  const [mapRegions, setMapRegions] = useState([]);
  const [regions, setRegions] = useState([]);
  const [selectedRegion, setSelectedRegion] = useState(null);
  const [divisions, setDivisions] = useState([]);

  const mapRegionColumns = [
    {
      field: 'path_id',
      headerName: 'ID',
      width: 120,
      sortable: true,
      headerAlign: 'center',
      align: 'center'
    },
    {
      field: 'region_id',
      headerName: '區域ID',
      width: 120,
      sortable: true,
      headerAlign: 'center',
      align: 'center'
    },
    {
      field: 'country',
      headerName: '國家',
      width: 120,
      sortable: true,
      headerAlign: 'center',
      align: 'center'
    },
    {
      field: 'responsable',
      headerName: '負責人',
      width: 120,
      sortable: true,
      headerAlign: 'center',
      align: 'center'
    },
    {
      field: 'contact',
      headerName: '聯繫方式',
      flex: 1,
      sortable: false,
      headerAlign: 'center',
      align: 'center'
    },
    {
      field: 'actions',
      headerName: '操作',
      width: 120,
      sortable: false,
      headerAlign: 'center',
      align: 'center',
      renderCell: (params) => (
        <Box>
          <IconButton size="small" onClick={() => handleEditMapRegion(params.row)}>
            <EditIcon />
          </IconButton>
          <IconButton size="small" onClick={() => handleDeleteMapRegion(params.row)}>
            <DeleteIcon />
          </IconButton>
        </Box>
      )
    }
  ];

  const regionColumns = [
    {
      field: 'id',
      headerName: 'ID',
      width: 120,
      sortable: true,
      headerAlign: 'center',
      align: 'center'
    },
    {
      field: 'name',
      headerName: '區域名稱',
      flex: 1,
      sortable: true,
      headerAlign: 'center',
      align: 'center'
    },
    {
      field: 'division',
      headerName: '部門代號',
      width: 120,
      sortable: true,
      headerAlign: 'center',
      align: 'center'
    },
    {
      field: 'sort_no',
      headerName: '排序號',
      width: 120,
      sortable: true,
      headerAlign: 'center',
      align: 'center'
    },
    {
      field: 'actions',
      headerName: '操作',
      width: 120,
      sortable: false,
      headerAlign: 'center',
      align: 'center',
      renderCell: (params) => (
        <Box>
          <IconButton size="small" onClick={() => handleEditRegion(params.row)}>
            <EditIcon />
          </IconButton>
          <IconButton size="small" onClick={() => handleDeleteRegion(params.row)}>
            <DeleteIcon />
          </IconButton>
        </Box>
      )
    }
  ];

  const filteredMapRegions = useMemo(() => {
    if (!selectedRegion) {
      return mapRegions;
    }
    return mapRegions.filter(mapRegion => 
      mapRegion.region_id === selectedRegion.id
    );
  }, [selectedRegion, mapRegions]);

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const [mapRegionsData, regionsData] = await Promise.all([
          mapDataService.getMapRegions(),
          mapDataService.getRegions()
        ]);
        
        setMapRegions(mapRegionsData);
        setRegions(regionsData);
      } catch (error) {
        console.error('加載數據失敗:', error);
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, []);

  useEffect(() => {
    const loadDivisions = () => {
      try {
        const data = localStorage.getItem('region_data');
        if (data) {
          const jsonData = JSON.parse(data);
          console.log('Loaded divisions:', jsonData.regions);
          if (Array.isArray(jsonData.regions)) {
            setDivisions(jsonData.regions);
          }
        }
      } catch (error) {
        console.error('加載區域數據失敗:', error);
      }
    };

    loadDivisions();
  }, []);

  useEffect(() => {
    if (selectedInfo) {
      setEditingRegion({
        id: selectedInfo.id,
        name: selectedInfo.name,
        division: selectedInfo.division,
        sort_no: selectedInfo.sort_no,
        country: selectedInfo.country
      });
    }
  }, [selectedInfo]);

  const handleEditMapRegion = (mapRegion) => {
    setEditMode(true);
    setEditingRegion(mapRegion);
    setOpenDialog(true);
  };

  const handleDeleteMapRegion = (mapRegion) => {
    setRegionToDelete(mapRegion);
    setDeleteConfirmOpen(true);
  };

  const handleEditRegion = (region) => {
    setEditMode(true);
    setEditingRegion(region);
    setOpenDialog(true);
  };

  const handleDeleteRegion = (region) => {
    setRegionToDelete(region);
    setDeleteConfirmOpen(true);
  };

  const handleConfirmDelete = async () => {
    if (regionToDelete) {
      try {
        if (regionToDelete.path_id) {
          await mapDataService.deleteRegion(regionToDelete.path_id);
          setMapRegions(await mapDataService.getMapRegions());
        } else {
          await mapDataService.deleteRegion(regionToDelete.id);
          setRegions(await mapDataService.getRegions());
        }
      } catch (error) {
        console.error('刪除失敗:', error);
      }
    }
    setDeleteConfirmOpen(false);
    setRegionToDelete(null);
  };

  const handleCloseDialog = () => {
    setOpenDialog(false);
    setEditMode(false);
    setEditingRegion({
      sort_no: '',
      region: '',
      division: '',
      responsable: '',
      contact: ''
    });
  };

  const handleSave = async () => {
    try {
      if (editMode) {
        if (regionToDelete && regionToDelete.path_id) {
          await mapDataService.updateRegion(regionToDelete.path_id, editingRegion);
        } else {
          await mapDataService.createRegion(editingRegion);
        }
        const updatedData = await mapDataService.getRegions();
        setRegions(updatedData || []);
      }
      handleCloseDialog();
    } catch (error) {
      console.error('保存區域失敗:', error);
    }
  };

  const handleRegionRowClick = (params) => {
    setSelectedRegion(params.row);
  };

  return (
    <Box sx={{ p: 3, height: 'calc(100vh - 80px)', display: 'flex', flexDirection: 'column' }}>
      <Sheet sx={{ flex: 1, mb: 2, borderRadius: 'sm' }}>
        <Box sx={{ p: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Typography level="h4" color="primary">
            區域管理
            {selectedRegion && (
              <Typography level="body-sm" sx={{ ml: 2 }}>
                (已選擇: {selectedRegion.name})
              </Typography>
            )}
          </Typography>
          <Button
            startDecorator={<AddIcon />}
            onClick={() => {
              setEditMode(false);
              setEditingRegion({});
              setOpenDialog(true);
            }}
          >
            新增區域
          </Button>
        </Box>
        <Box sx={{ height: 'calc(50vh - 140px)', width: '100%', p: 2 }}>
          <DataGrid
            rows={regions}
            columns={regionColumns}
            getRowId={(row) => row.id}
            loading={loading}
            {...getDataGridStyles()}
            onRowClick={handleRegionRowClick}
          />
        </Box>
      </Sheet>

      <Sheet sx={{ flex: 1, borderRadius: 'sm' }}>
        <Box sx={{ p: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Typography level="h4" color="primary">
            地圖區域管理
            {selectedRegion && (
              <Typography level="body-sm" sx={{ ml: 2 }}>
                (顯示 {selectedRegion.name} 的地圖區域)
              </Typography>
            )}
          </Typography>
          <Button
            startDecorator={<AddIcon />}
            onClick={() => {
              setEditMode(false);
              setEditingRegion({
                region_id: selectedRegion?.id || '',
                ...{}
              });
              setOpenDialog(true);
            }}
            disabled={!selectedRegion}
          >
            新增地圖區域
          </Button>
        </Box>
        <Box sx={{ height: 'calc(50vh - 140px)', width: '100%', p: 2 }}>
          <DataGrid
            rows={filteredMapRegions}
            columns={mapRegionColumns}
            getRowId={(row) => row.path_id}
            loading={loading}
            {...getDataGridStyles()}
          />
        </Box>
      </Sheet>

      <Modal open={openDialog} onClose={handleCloseDialog}>
        <ModalDialog>
          <ModalClose />
          <Typography level="h4">{editMode ? '編輯區域' : '新增區域'}</Typography>
          <Box sx={{ mt: 2 }}>
            <FormControl>
              <FormLabel>排序代號</FormLabel>
              <Input
                value={editingRegion.sort_no || ''}
                onChange={(e) => setEditingRegion({ ...editingRegion, sort_no: e.target.value })}
              />
            </FormControl>
            <FormControl sx={{ mt: 2 }}>
              <FormLabel>部門</FormLabel>
              <Select
                value={editingRegion.division || ''}
                onChange={(_, value) => {
                  console.log('Selected division:', value);
                  setEditingRegion({ ...editingRegion, division: value });
                }}
              >
                <Option value="" disabled>請選擇部門</Option>
                {divisions.map((division) => (
                  <Option 
                    key={division.id} 
                    value={division.division}
                  >
                    {`${division.name} (${division.division})`}
                  </Option>
                ))}
              </Select>
            </FormControl>
            <FormControl sx={{ mt: 2 }}>
              <FormLabel>區域名稱</FormLabel>
              <Input
                value={editingRegion.name || ''}
                onChange={(e) => setEditingRegion({ ...editingRegion, name: e.target.value })}
              />
            </FormControl>
            <FormControl sx={{ mt: 2 }}>
              <FormLabel>負責人</FormLabel>
              <Input
                value={editingRegion.responsable || ''}
                onChange={(e) => setEditingRegion({ ...editingRegion, responsable: e.target.value })}
              />
            </FormControl>
            <FormControl sx={{ mt: 2 }}>
              <FormLabel>聯繫方式</FormLabel>
              <Input
                value={editingRegion.contact || ''}
                onChange={(e) => setEditingRegion({ ...editingRegion, contact: e.target.value })}
              />
            </FormControl>
          </Box>
          <Box sx={{ mt: 2, display: 'flex', gap: 1, justifyContent: 'flex-end' }}>
            <Button variant="plain" color="neutral" onClick={handleCloseDialog}>
              取消
            </Button>
            <Button onClick={handleSave}>
              {editMode ? '更新' : '保存'}
            </Button>
          </Box>
        </ModalDialog>
      </Modal>

      <Modal open={deleteConfirmOpen} onClose={() => setDeleteConfirmOpen(false)}>
        <ModalDialog>
          <Typography level="h4">確認刪除</Typography>
          <Typography level="body-sm" sx={{ mt: 2 }}>
            確定要刪除「{regionToDelete?.region}」嗎？
          </Typography>
          <Box sx={{ mt: 2, display: 'flex', gap: 1, justifyContent: 'flex-end' }}>
            <Button variant="plain" color="neutral" onClick={() => setDeleteConfirmOpen(false)}>
              取消
            </Button>
            <Button color="danger" onClick={handleConfirmDelete}>
              確認刪除
            </Button>
          </Box>
        </ModalDialog>
      </Modal>
    </Box>
  );
};

export default Region; 