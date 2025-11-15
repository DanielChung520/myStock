import { forwardRef } from 'react';
import MaterialGrid from '@mui/material/Grid';
import PropTypes from 'prop-types';

const Grid = forwardRef(({ children, ...props }, ref) => {
  return <MaterialGrid ref={ref} {...props}>{children || <></>}</MaterialGrid>;
});

Grid.propTypes = {
  children: PropTypes.node
};

export default Grid; 