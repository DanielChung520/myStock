import csv
import os
import logging
from typing import List, Dict
from datetime import datetime

logger = logging.getLogger(__name__)

class CSVHandler:
    @staticmethod
    def ensure_file_exists(file_path: str, headers: List[str]):
        """確保 CSV 文件存在，如果不存在則創建"""
        try:
            logger.info(f"檢查 CSV 檔案: {file_path}")
            if not os.path.exists(os.path.dirname(file_path)):
                logger.info(f"創建目錄: {os.path.dirname(file_path)}")
                os.makedirs(os.path.dirname(file_path))
                
            if not os.path.exists(file_path):
                logger.info(f"創建新的 CSV 檔案: {file_path}")
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(headers)
                logger.info(f"CSV 檔案創建成功，標頭: {headers}")
        except Exception as e:
            logger.error(f"創建 CSV 檔案時發生錯誤: {str(e)}")
            raise

    @staticmethod
    def read_csv(file_path: str) -> List[Dict]:
        """讀取 CSV 文件"""
        if not os.path.exists(file_path):
            return []
            
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            return list(reader)

    @staticmethod
    def write_csv(file_path: str, data: Dict, headers: List[str]) -> bool:
        """寫入 CSV 文件"""
        try:
            # 確保數據包含所有需要的欄位
            row_data = {header: data.get(header, '') for header in headers}
            
            # 檢查檔案是否存在
            file_exists = os.path.exists(file_path)
            logger.info(f"CSV 檔案 {'存在' if file_exists else '不存在'}: {file_path}")
            
            # 設定寫入模式
            mode = 'a' if file_exists else 'w'
            logger.info(f"使用寫入模式: {mode}")
            
            # 寫入數據
            with open(file_path, mode, newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                if mode == 'w':
                    writer.writeheader()
                writer.writerow(row_data)
                f.flush()  # 強制刷新緩衝區
                os.fsync(f.fileno())  # 確保寫入磁碟
            
            # 驗證寫入
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                logger.info(f"CSV 檔案目前有 {len(lines)} 行")
            
            logger.info(f"成功寫入數據: {row_data}")
            return True
            
        except Exception as e:
            logger.error(f"寫入 CSV 檔案時發生錯誤: {str(e)}")
            logger.error(f"檔案路徑: {file_path}")
            logger.error(f"數據: {data}")
            logger.error(f"標頭: {headers}")
            return False

    @staticmethod
    def write_all_csv(file_path: str, data_list: List[Dict], columns: List[str]):
        """重寫整個 CSV 文件"""
        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=columns)
                writer.writeheader()
                for data in data_list:
                    # 確保只寫入指定的列
                    row = {col: data.get(col, '') for col in columns}
                    writer.writerow(row)
            return True
        except Exception as e:
            print(f"Error writing to CSV: {e}")
            return False 

    @staticmethod
    def read_site_performance(file_path: str, site_id: str, year: str = None) -> List[Dict]:
        """讀取特定站點的性能數據，可以指定年份"""
        if not os.path.exists(file_path):
            return []
            
        if year is None:
            year = str(datetime.now().year)
            
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            data = []
            for row in reader:
                # 從 year_mon 中提取年份 (例如從 "Jan-24" 提取 "24")
                row_year = row['year_mon'].split('-')[1]
                # 將兩位數年份轉換為四位數 (例如 "24" -> "2024")
                full_year = "20" + row_year
                
                if row['id'] == site_id and full_year == year:
                    # 格式化月份顯示
                    month = row['year_mon'].split('-')[0]
                    row['year_mon'] = f"{month}"  # 只顯示月份
                    data.append(row)
                    
            return data 

    def write_csv_all(self, data, filename):
        """
        將所有數據寫入CSV文件
        :param data: 要寫入的數據列表
        :param filename: CSV文件名
        """
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = data[0].keys() if data else []
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            return True
        except Exception as e:
            print(f"Error writing CSV: {e}")
            return False 