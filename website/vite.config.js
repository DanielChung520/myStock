import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'
import svgr from 'vite-plugin-svgr'
import { VitePWA } from 'vite-plugin-pwa'
import mime from 'mime-types'
import fs from 'fs'

// 修改 CSP 插件的配置
const cspPlugin = () => ({
  name: 'configure-csp',
  configureServer(server) {
    server.middlewares.use((req, res, next) => {
      res.setHeader('Content-Security-Policy', [
        "default-src 'self'",
        "script-src 'self' 'unsafe-inline' 'unsafe-eval' 'wasm-unsafe-eval' 'inline-speculation-rules' https://.com https://*.bioengy.com https://*.cloudflareinsights.com https://cdn.jsdelivr.net",
        "script-src-elem 'self' 'unsafe-inline' https://hci.bioengy.com https://*.bioengy.com https://*.cloudflareinsights.com https://cdn.jsdelivr.net",
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://unpkg.com https://cdn.jsdelivr.net",
        "style-src-elem 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net",
        "font-src 'self' data: https://fonts.gstatic.com",
        "img-src 'self' data: https: blob:",
        "connect-src 'self' http: https: ws: wss: https://cors-anywhere.herokuapp.com",
        "frame-src 'self' http: https: data: blob: https://hci.bioengy.com https://cors-anywhere.herokuapp.com",
        "worker-src 'self' blob:",
        "child-src 'self' blob:",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'self'",
        "upgrade-insecure-requests"
      ].join('; '));
      res.setHeader('X-Content-Type-Options', 'nosniff');
      res.setHeader('X-Frame-Options', 'SAMEORIGIN');
      res.setHeader('X-XSS-Protection', '1; mode=block');
      res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
      next();
    });
  }
});

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    react(),
    svgr({
      include: '**/*.svg',
      exclude: '',
      exportAsDefault: true,
      svgrOptions: {
        ref: true,
        jsxRuntime: 'classic',
        memo: true,
        svgo: false,
        svgoConfig: {
          plugins: [
            {
              name: 'preset-default',
              params: {
                overrides: {
                  removeViewBox: false,
                  cleanupIds: false,
                  removeUnknownsAndDefaults: false
                }
              }
            }
          ]
        }
      }
    }),
    {
      name: 'log-import',
      transform(code, id) {
        console.log('Transforming:', id);
        return code;
      }
    },
    cspPlugin(),
    VitePWA({
      disable: process.env.NODE_ENV === 'development',
      registerType: 'autoUpdate',
      workbox: {
        maximumFileSizeToCacheInBytes: 5 * 1024 * 1024,
        globPatterns: ['**/*.{js,css,html,ico,png,svg}'],
        runtimeCaching: [
          {
            urlPattern: /^https:\/\/eai\.bioengy\.com\/api/,
            handler: 'NetworkFirst',
            options: {
              cacheName: 'api-cache',
              networkTimeoutSeconds: 5,
              expiration: {
                maxEntries: 50,
                maxAgeSeconds: 24 * 60 * 60 // 24小时
              }
            }
          },
          {
            urlPattern: /^https:\/\/fonts\.googleapis\.com/,
            handler: 'CacheFirst',
            options: {
              cacheName: 'google-fonts-cache',
              expiration: {
                maxEntries: 10,
                maxAgeSeconds: 60 * 60 * 24 * 30 // 30天
              }
            }
          },
          {
            urlPattern: /^https:\/\/unpkg\.com/,
            handler: 'CacheFirst',
            options: {
              cacheName: 'unpkg-cache',
              expiration: {
                maxEntries: 10,
                maxAgeSeconds: 60 * 60 * 24 * 30 // 30天
              }
            }
          }
        ]
      },
      manifest: {
        name: 'My Stock',
        short_name: 'My Stock',
        description: 'My Stock Application',
        theme_color: '#ffffff',
        background_color: '#ffffff',
        display: 'standalone',
        start_url: '/',
        icons: [
          {
            src: '/icon-192x192.png',
            sizes: '192x192',
            type: 'image/png'
          },
          {
            src: '/icon-512x512.png',
            sizes: '512x512',
            type: 'image/png'
          }
        ]
      }
    }),
    {
      name: 'configure-server',
      configureServer(server) {
        server.middlewares.use((req, res, next) => {
          if (req.url?.startsWith('/maplibre/')) {
            const ext = req.url.split('.').pop();
            const mimeType = mime.lookup(ext);
            if (mimeType) {
              res.setHeader('Content-Type', mimeType);
            }
          }
          next();
        });
      }
    }
  ],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
      '@assets': path.resolve(__dirname, './src/assets'),
      '@system': path.resolve(__dirname, './src/pages/system'),
      '@component': path.resolve(__dirname, './src/pages/component'),
      '@locales': path.resolve(__dirname, './src/i18n/locales'),
      '@public': path.resolve(__dirname, './public'),
      '@pages': path.resolve(__dirname, './src/pages'),
      'react-is': path.resolve(__dirname, 'node_modules/react-is'),
      '@mui/material/styles': '@mui/material/styles',
      '@mui/material/Grid': '@mui/material/Grid'
    },
    dedupe: [
      '@emotion/react', 
      '@emotion/styled',
      '@mui/material',
      '@mui/joy'
    ]
  },
  publicDir: 'public',
  server: {
    port: 8085,
    host: '0.0.0.0',
    allowedHosts: [
      'localhost',
      'hci.bioengy.com'
    ],
    proxy: {
      '/proxy': {
        target: 'https://cors-anywhere.herokuapp.com',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/proxy/, ''),
        secure: false,
        headers: {
          Origin: 'http://localhost:8085'
        }
      },
      '/api': {
        target: 'http://localhost:5505',
        changeOrigin: true,
        secure: false,
        configure: (proxy, _options) => {
          proxy.on('error', (err, _req, _res) => {
            console.log('proxy error', err);
          });
          proxy.on('proxyReq', (proxyReq, req, _res) => {
            console.log('Sending Request to the Target:', req.method, req.url);
          });
          proxy.on('proxyRes', (proxyRes, req, _res) => {
            console.log('Received Response from the Target:', proxyRes.statusCode, req.url);
          });
        }
      }
    },
    fs: {
      strict: false,
      allow: [
        'public',
        'src',
        'src/assets',
        'src/pages',
        'src/pages/system',
        './'
      ]
    },
    headers: {
      'Content-Security-Policy': `
        default-src 'self' http://localhost:* https://localhost:*;
        script-src 'self' 'unsafe-inline' 'unsafe-eval' http://localhost:* https://localhost:* https://cdn.jsdelivr.net https://static.cloudflareinsights.com;
        script-src-elem 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://static.cloudflareinsights.com;
        style-src 'self' 'unsafe-inline' http://localhost:* https://localhost:* https://cdn.jsdelivr.net https://fonts.googleapis.com;
        style-src-elem 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com;
        img-src 'self' data: blob: http://localhost:* https://localhost:*;
        font-src 'self' http://localhost:* https://localhost:* https://fonts.gstatic.com;
        connect-src 'self' http://localhost:* https://localhost:* ws: wss: https://cors-anywhere.herokuapp.com;
        frame-src 'self' http://localhost:* https://localhost:*;
        worker-src 'self' blob:;
        child-src 'self' blob:;
        object-src 'none';
        base-uri 'self';
      `.replace(/\s{2,}/g, ' ').trim()
    },
    middlewares: [
      async (req, res, next) => {
        if (req.url?.startsWith('/maplibre/')) {
          try {
            const filePath = path.join(process.cwd(), 'public', req.url)
            if (fs.existsSync(filePath)) {
              const ext = path.extname(filePath)
              const mimeTypes = {
                '.js': 'application/javascript',
                '.css': 'text/css',
                '.json': 'application/json',
                '.png': 'image/png'
              }
              const content = await fs.promises.readFile(filePath)
              res.setHeader('Content-Type', mimeTypes[ext] || 'text/plain')
              res.setHeader('Cache-Control', 'public, max-age=31536000')
              return res.end(content)
            }
          } catch (error) {
            console.error('Error serving maplibre files:', error)
          }
        }
        next()
      }
    ],
    hmr: {
      overlay: true
    },
    watch: {
      usePolling: true,
      interval: 100
    }
  },
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    sourcemap: true,
    chunkSizeWarningLimit: 4500,
    rollupOptions: {
      output: {
        sanitizeFileName: true,
        chunkFileNames: 'assets/js/[name]-[hash].js',
        entryFileNames: 'assets/js/[name]-[hash].js',
        assetFileNames: 'assets/[ext]/[name]-[hash].[ext]',
        manualChunks: {
          vendor: [
            'react',
            'react-dom',
            'react-router-dom',
            '@mui/joy',
            '@emotion/react',
            '@emotion/styled'
          ],
          charts: ['echarts', 'echarts-for-react'],
          utils: ['dayjs', 'axios'],
          icons: [
            '@mui/icons-material',
            '@mui/icons-material/KeyboardArrowDown',
            '@mui/icons-material/Add',
            '@mui/icons-material/Edit',
            '@mui/icons-material/Delete',
            '@mui/icons-material/SearchRounded'
          ]
        }
      },
      external: [
        'react-color',
        '/public/data/wwwMarkers.js'
      ]
    },
    commonjsOptions: {
      include: [/node_modules/],
      transformMixedEsModules: true
    },
    manifest: true,
    assetsInlineLimit: 4096,
    cssCodeSplit: true,
    minify: 'terser',
    terserOptions: {
      compress: {
        drop_console: true,
        drop_debugger: true,
        pure_funcs: ['console.log']
      }
    }
  },
  optimizeDeps: {
    include: [
      '@mui/joy',
      '@emotion/react',
      '@emotion/styled',
      '@mui/material',
      '@mui/material/Grid',
      '@mui/x-data-grid',
      'maplibre-gl',
      '@mui/icons-material',
      '@mui/icons-material/KeyboardArrowDown',
      '@mui/icons-material/Add',
      '@mui/icons-material/Edit',
      '@mui/icons-material/Delete',
      '@mui/icons-material/SearchRounded'
    ],
    exclude: [],
    esbuildOptions: {
      target: 'esnext',
    },
    force: true
  },
  workbox: {
    globPatterns: ['**/*.{js,css,html,ico,png,svg}'],
    runtimeCaching: [
      {
        urlPattern: /^https:\/\/fonts\.googleapis\.com/,
        handler: 'CacheFirst',
        options: {
          cacheName: 'google-fonts-cache',
          expiration: {
            maxEntries: 10,
            maxAgeSeconds: 60 * 60 * 24 * 30 // 30 Days
          }
        }
      },
      {
        urlPattern: /^https:\/\/unpkg\.com/,
        handler: 'CacheFirst',
        options: {
          cacheName: 'unpkg-cache',
          expiration: {
            maxEntries: 10,
            maxAgeSeconds: 60 * 60 * 24 * 30 // 30 Days
          }
        }
      }
    ]
  },
  preview: {
    port: 8085,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://localhost:5505',
        changeOrigin: true,
        secure: false
      }
    }
  },
  assetsInclude: ['**/*.jpg', '**/*.png', '**/*.svg'],
  define: {
    'process.env.NODE_ENV': JSON.stringify(process.env.NODE_ENV)
  }
})
