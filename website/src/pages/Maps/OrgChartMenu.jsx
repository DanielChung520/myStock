import React from 'react';
import { Menu, MenuItem } from '@mui/joy';

const OrgChartMenu = ({ open, onClose, anchorEl, onSelect }) => {
  const menuItems = [
    { id: 'year', label: '年度組織分析' },
    { id: 'quarter', label: '季度組織分析' },
    { id: 'month', label: '月度組織分析' }
  ];

  return (
    <Menu
      open={open}
      anchorEl={anchorEl}
      onClose={onClose}
      placement="bottom-start"
      variant="outlined"
      sx={{
        zIndex: 4000,
        minWidth: 180,
        backgroundColor: 'background.surface',
        boxShadow: 'sm',
        borderRadius: 'sm',
        '--Menu-item-radius': '4px',
        '--ListItem-minHeight': '36px',
        '& .MuiMenuItem-root': {
          my: '2px',
          mx: '4px',
          '&:hover': {
            backgroundColor: 'primary.softBg',
            color: 'primary.emphasized',
            fontWeight: 500
          }
        }
      }}
    >
      {menuItems.map((item) => (
        <MenuItem
          key={item.id}
          onClick={() => {
            onSelect(item.id);
            onClose();
          }}
        >
          {item.label}
        </MenuItem>
      ))}
    </Menu>
  );
};

export default OrgChartMenu; 