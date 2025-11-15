export default {
  plugins: {
    'autoprefixer': {
      overrideBrowserslist: ['> 1%', 'last 2 versions', 'Firefox ESR', 'Safari >= 9']
    },
    'postcss-preset-env': {
      features: {
        'nesting-rules': true
      },
      autoprefixer: {
        flexbox: 'no-2009'
      },
      browsers: ['> 1%', 'last 2 versions', 'Firefox ESR', 'Safari >= 9']
    }
  }
} 