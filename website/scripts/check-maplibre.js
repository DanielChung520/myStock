import fs from 'fs'
import path from 'path'

const requiredFiles = [
  'public/maplibre/maplibre-gl.js',
  'public/maplibre/maplibre-gl.css',
  'public/maplibre/style.json'
]

const checkFiles = () => {
  const missing = []
  for (const file of requiredFiles) {
    if (!fs.existsSync(path.join(process.cwd(), file))) {
      missing.push(file)
    }
  }
  
  if (missing.length > 0) {
    console.error('Missing required maplibre files:', missing)
    process.exit(1)
  }
  
  console.log('All maplibre files present')
}

checkFiles() 