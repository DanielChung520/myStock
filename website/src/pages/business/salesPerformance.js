// 全球銷售總額數據 - 更真實的波動
export const monthlySales = [
  { month: '一月', sales: 2345.6, cumulative: 2345.6 },
  { month: '二月', sales: 1987.3, cumulative: 4332.9 },
  { month: '三月', sales: 3567.8, cumulative: 7900.7 },
  { month: '四月', sales: 4123.5, cumulative: 12024.2 },
  { month: '五月', sales: 5234.9, cumulative: 17259.1 },
  { month: '六月', sales: 4876.2, cumulative: 22135.3 },
  { month: '七月', sales: 6789.4, cumulative: 28924.7 },
  { month: '八月', sales: 5432.1, cumulative: 34356.8 },
  { month: '九月', sales: 4987.6, cumulative: 39344.4 },
  { month: '十月', sales: 5678.3, cumulative: 45022.7 },
  { month: '十一月', sales: 3987.4, cumulative: 49010.1 },
  { month: '十二月', sales: 4567.8, cumulative: 53577.9 }
].map(item => ({
  ...item,
  sales: Number(item.sales.toFixed(1)),
  cumulative: Number(item.cumulative.toFixed(1))
}));

// 大中華區銷售總額數據 - 更真實的波動
export const greaterChinaSales = [
  { month: '一月', sales: 1234.5, cumulative: 1234.5 },
  { month: '二月', sales: 987.6, cumulative: 2222.1 },
  { month: '三月', sales: 2345.7, cumulative: 4567.8 },
  { month: '四月', sales: 3456.8, cumulative: 8024.6 },
  { month: '五月', sales: 2987.9, cumulative: 11012.5 },
  { month: '六月', sales: 3789.0, cumulative: 14801.5 },
  { month: '七月', sales: 4567.1, cumulative: 19368.6 },
  { month: '八月', sales: 3987.0, cumulative: 23355.6 },
  { month: '九月', sales: 3567.9, cumulative: 26923.5 },
  { month: '十月', sales: 4123.8, cumulative: 31047.3 },
  { month: '十一月', sales: 2987.7, cumulative: 34035.0 },
  { month: '十二月', sales: 3456.6, cumulative: 37491.6 }
].map(item => ({
  ...item,
  sales: Number(item.sales.toFixed(1)),
  cumulative: Number(item.cumulative.toFixed(1))
}));

// 北美銷售總額數據 - 更真實的波動
export const northAmericaSales = [
  { month: '一月', sales: 3456.7, cumulative: 3456.7 },
  { month: '二月', sales: 2987.8, cumulative: 6444.5 },
  { month: '三月', sales: 4567.9, cumulative: 11012.4 },
  { month: '四月', sales: 5234.0, cumulative: 16246.4 },
  { month: '五月', sales: 4876.1, cumulative: 21122.5 },
  { month: '六月', sales: 5789.2, cumulative: 26911.7 },
  { month: '七月', sales: 6234.3, cumulative: 33146.0 },
  { month: '八月', sales: 5678.1, cumulative: 38824.1 },
  { month: '九月', sales: 4987.0, cumulative: 43811.1 },
  { month: '十月', sales: 5432.9, cumulative: 49244.0 },
  { month: '十一月', sales: 4321.8, cumulative: 53565.8 },
  { month: '十二月', sales: 4789.7, cumulative: 58355.5 }
].map(item => ({
  ...item,
  sales: Number(item.sales.toFixed(1)),
  cumulative: Number(item.cumulative.toFixed(1))
}));

// 各地區銷售佔比
export const regionSalesRatio = [
  { name: '台灣', value: 25.5, color: '#f44336' },
  { name: '上海', value: 30.2, color: '#ff9800' },
  { name: '深圳', value: 15.8, color: '#2196f3' },
  { name: '紐約', value: 18.3, color: '#4caf50' },
  { name: '洛杉磯', value: 10.2, color: '#9c27b0' }
];

// 近四周各地區銷售數據
export const recentWeeksSales = [
  {
    week: '第一周',
    '台灣': 234.5,
    '上海': 345.6,
    '深圳': 156.7,
    '紐約': 267.8,
    '洛杉磯': 189.9
  },
  {
    week: '第二周',
    '台灣': 256.7,
    '上海': 367.8,
    '深圳': 178.9,
    '紐約': 289.0,
    '洛杉磯': 201.1
  },
  {
    week: '第三周',
    '台灣': 278.9,
    '上海': 389.0,
    '深圳': 190.1,
    '紐約': 301.2,
    '洛杉磯': 223.3
  },
  {
    week: '第四周',
    '台灣': 301.1,
    '上海': 412.2,
    '深圳': 212.3,
    '紐約': 323.4,
    '洛杉磯': 245.5
  }
];

// 顏色配置
export const regionColors = {
  '台灣': '#f44336',
  '上海': '#ff9800',
  '深圳': '#2196f3',
  '紐約': '#4caf50',
  '洛杉磯': '#9c27b0'
};
