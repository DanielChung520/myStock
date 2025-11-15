import { faker } from '@faker-js/faker';
import { writeFileSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// 生成模擬的新聞數據
const newsData = Array.from({ length: 12 }, (_, i) => ({
  period: `2024-${String(i + 1).padStart(2, '0')}`,
  newsCnt: faker.number.int({ min: 100, max: 1000 }),
  positive: faker.number.int({ min: 0, max: 100 }),
  negative: faker.number.int({ min: 0, max: 100 }),
}));

// 將數據寫入 news.json 文件
const filePath = join(__dirname, 'news.json');
writeFileSync(filePath, JSON.stringify(newsData, null, 2));

console.log('News data has been generated successfully!');