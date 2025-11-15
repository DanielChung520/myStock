import React from 'react';
import { Menu, MenuItem } from '@mui/joy';

const MarkerMenu = ({ open, onClose, anchorEl, onSelect }) => {
  const menuItems = [
    { id: 'year', label: '年銷售分析與趨勢' },
    { id: 'quarter', label: '季銷售分析與趨勢' },
    { id: 'month', label: '月銷售分析與趨勢' }
  ];

  return (
    <Menu
      open={open}
      anchorEl={anchorEl}
      onClose={onClose}
      placement="bottom-start"
      variant="outlined"
      sx={{
        zIndex: 3000,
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

export default MarkerMenu; 