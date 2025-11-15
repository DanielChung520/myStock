import { FormControl, FormLabel, Input } from '@mui/joy';
import PropTypes from 'prop-types';

const TextField = ({ 
  label,
  value,
  onChange,
  type = 'text',
  required = false,
  autoFocus = false,
  error = false,
  helperText = '',
  fullWidth = true,
  disabled = false,
  name,
  id,
  placeholder,
  backgroundColor = 'transparent',
  fontSize = '1rem',
  inputProps,
  ...props 
}) => {
  return (
    <FormControl
      error={error}
      required={required}
      className="joy-form-control"
      sx={{
        position: 'relative',
        width: fullWidth ? '100%' : 'auto',
        '--input-font-size': fontSize,
        '&:hover .input-area': {
          backgroundColor: backgroundColor,
        }
      }}
    >
      <Input
        className="input-area"
        id={id}
        name={name}
        type={type}
        value={value}
        onChange={onChange}
        disabled={disabled}
        required={required}
        autoFocus={autoFocus}
        placeholder={placeholder}
        error={error}
        inputProps={inputProps}
        variant="plain"
        sx={{
          '--Input-minHeight': '56px',
          border: 'none',
          borderRadius: '4px',
          backgroundColor: backgroundColor,
          transition: 'all 0.3s ease',
          borderBottom: '1px solid var(--joy-palette-primary-light)',
          '& input': {
            padding: '16px 12px 0px',
            fontSize: 'var(--input-font-size)',
            color: 'var(--joy-palette-neutral-100)',
            '&::placeholder': {
              color: 'transparent',
            },
          },
        }}
        {...props}
      />
      <FormLabel
        htmlFor={id}
        sx={{
          position: 'absolute',
          left: '0',
          top: '0',
          zIndex: 2,
          pointerEvents: 'none',
          color: 'rgba(255, 255, 255, 0.7)',
          transform: 'translate(12px, 20px) scale(1)',
          transformOrigin: 'top left',
          transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
          ...(value && {
            transform: 'translate(12px, 8px) scale(0.75)',
          }),
          ['.joy-form-control:focus-within &']: {
            transform: 'translate(12px, 8px) scale(0.75)',
            color: 'rgba(255, 255, 255, 0.7)',
            transition: 'all 0.1s ease-out'
          },
          ['.joy-form-control:hover &']: {
            color: 'rgba(255, 255, 255, 0.7)',
          },
          ...(disabled && {
            color: 'var(--joy-palette-neutral-500)',
            opacity: 0.6
          })
        }}
      >
        {label}
      </FormLabel>
      {helperText && (
        <FormLabel
          sx={{
            mt: 0.5,
            ml: 0,
            fontSize: '0.75rem',
            color: error 
              ? 'var(--joy-palette-danger-300)'
              : 'var(--joy-palette-neutral-400)',
          }}
        >
          {helperText}
        </FormLabel>
      )}
    </FormControl>
  );
};

TextField.propTypes = {
  label: PropTypes.string.isRequired,
  value: PropTypes.string,
  onChange: PropTypes.func,
  type: PropTypes.string,
  required: PropTypes.bool,
  autoFocus: PropTypes.bool,
  error: PropTypes.bool,
  helperText: PropTypes.string,
  fullWidth: PropTypes.bool,
  disabled: PropTypes.bool,
  name: PropTypes.string,
  id: PropTypes.string,
  placeholder: PropTypes.string,
  backgroundColor: PropTypes.string,
  fontSize: PropTypes.string,
  inputProps: PropTypes.object,
};

export default TextField;
