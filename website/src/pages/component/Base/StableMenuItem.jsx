import PropTypes from 'prop-types';

const StableMenuItem = ({ children }) => {
  return <li role="menuitem">{children}</li>;
};

StableMenuItem.propTypes = {
  children: PropTypes.node.isRequired
};

export default StableMenuItem; 