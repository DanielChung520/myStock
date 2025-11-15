import {
  Sheet,
  ListItemContent,
  ListItemDecorator,
  Input,
  FormControl,
  FormLabel,
  Modal,
  ModalDialog,
  Dropdown,
  MenuButton,
  Menu,
  MenuItem
} from '@mui/joy';

// 映射 Material UI 組件到 Joy UI 組件
export const components = {
  Paper: Sheet,
  ListItemText: ListItemContent,
  ListItemIcon: ListItemDecorator,
  InputBase: Input,
  TablePagination: Sheet, // 需要自定義分頁組件
  FormControlLabel: FormControl,
  Unstable_TrapFocus: Modal,
  ClickAwayListener: ModalDialog,
  Grow: Sheet,
  Popper: Dropdown,
  InputAdornment: FormControl,
  InputLabel: FormLabel
}; 