"""
語義分析日誌監控腳本
實時監控語義分析的性能和成本
"""

import time
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any

class SemanticLogMonitor:
    """語義分析日誌監控器"""
    
    def __init__(self, log_file: str = None):
        """初始化監控器"""
        if log_file is None:
            self.log_file = Path(__file__).parent / "semantic.log"
        else:
            self.log_file = Path(log_file)
        
        self.last_position = 0
        self.stats = {
            'total_requests': 0,
            'ai_requests': 0,
            'ai_meaningless_requests': 0,  # AI識別的無意義輸入
            'filtered_requests': 0,
            'cached_requests': 0,
            'error_requests': 0,
            'total_tokens': 0,
            'total_cost': 0.0,
            'performance_data': [],
            'errors': []
        }
    
    def parse_log_line(self, line: str) -> Dict[str, Any]:
        """解析日誌行"""
        # 基本格式: 2024-01-01 12:00:00 - semantic_analyzer - INFO - 消息內容
        timestamp_match = re.match(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
        if not timestamp_match:
            return None
        
        timestamp = timestamp_match.group(1)
        message = line.split(' - ', 3)[-1] if ' - ' in line else line
        
        return {
            'timestamp': timestamp,
            'message': message,
            'raw_line': line
        }
    
    def extract_token_info(self, message: str) -> Dict[str, Any]:
        """提取token信息"""
        # 匹配格式: Tokens:123 成本:$0.000123 模型:gpt-3.5-turbo
        token_match = re.search(r'Tokens:(\d+)', message)
        cost_match = re.search(r'成本:\$([\d.]+)', message)
        model_match = re.search(r'模型:([^\s]+)', message)
        
        return {
            'tokens': int(token_match.group(1)) if token_match else 0,
            'cost': float(cost_match.group(1)) if cost_match else 0.0,
            'model': model_match.group(1) if model_match else 'unknown'
        }
    
    def extract_performance_info(self, message: str) -> Dict[str, Any]:
        """提取性能信息"""
        # 匹配格式: 性能監控 - 操作:語義分析(AI) 耗時:1.234秒 角色:user AI耗時:0.567秒
        duration_match = re.search(r'耗時:([\d.]+)秒', message)
        operation_match = re.search(r'操作:([^ ]+)', message)
        
        return {
            'duration': float(duration_match.group(1)) if duration_match else 0.0,
            'operation': operation_match.group(1) if operation_match else 'unknown'
        }
    
    def process_log_line(self, log_data: Dict[str, Any]):
        """處理日誌行"""
        if not log_data:
            return
        
        message = log_data['message']
        
        # 統計請求類型
        if '語義分析 - 角色:' in message:
            self.stats['total_requests'] += 1
            
            if '方法:ai' in message:
                self.stats['ai_requests'] += 1
            elif '方法:ai_meaningless' in message:
                self.stats['ai_meaningless_requests'] += 1
            elif '方法:filtered' in message:
                self.stats['filtered_requests'] += 1
            elif '方法:default' in message:
                self.stats['error_requests'] += 1
            
            if '緩存:True' in message:
                self.stats['cached_requests'] += 1
            
            # 提取token信息
            token_info = self.extract_token_info(message)
            if token_info['tokens'] > 0:
                self.stats['total_tokens'] += token_info['tokens']
                self.stats['total_cost'] += token_info['cost']
        
        # 統計性能信息
        elif '性能監控' in message:
            perf_info = self.extract_performance_info(message)
            self.stats['performance_data'].append({
                'timestamp': log_data['timestamp'],
                'operation': perf_info['operation'],
                'duration': perf_info['duration']
            })
        
        # 統計錯誤
        elif 'ERROR' in log_data['raw_line'] or '錯誤' in message:
            self.stats['errors'].append({
                'timestamp': log_data['timestamp'],
                'message': message
            })
    
    def read_new_lines(self) -> List[str]:
        """讀取新的日誌行"""
        if not self.log_file.exists():
            return []
        
        with open(self.log_file, 'r', encoding='utf-8') as f:
            f.seek(self.last_position)
            new_lines = f.readlines()
            self.last_position = f.tell()
        
        return new_lines
    
    def monitor(self, interval: int = 5, duration: int = 60):
        """監控日誌文件"""
        print(f"開始監控語義分析日誌: {self.log_file}")
        print(f"監控間隔: {interval}秒, 總時長: {duration}秒")
        print("-" * 80)
        
        start_time = time.time()
        
        while time.time() - start_time < duration:
            new_lines = self.read_new_lines()
            
            for line in new_lines:
                log_data = self.parse_log_line(line.strip())
                self.process_log_line(log_data)
            
            # 顯示實時統計
            self.display_stats()
            
            time.sleep(interval)
        
        print("\n監控結束")
        self.display_final_report()
    
    def display_stats(self):
        """顯示統計信息"""
        total = self.stats['total_requests']
        if total == 0:
            return
        
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 實時統計:")
        print(f"  總請求: {total}")
        print(f"  AI分析: {self.stats['ai_requests']} ({self.stats['ai_requests']/total*100:.1f}%)")
        print(f"  AI識別無意義: {self.stats['ai_meaningless_requests']} ({self.stats['ai_meaningless_requests']/total*100:.1f}%)")
        print(f"  過濾: {self.stats['filtered_requests']} ({self.stats['filtered_requests']/total*100:.1f}%)")
        print(f"  緩存: {self.stats['cached_requests']} ({self.stats['cached_requests']/total*100:.1f}%)")
        print(f"  錯誤: {self.stats['error_requests']} ({self.stats['error_requests']/total*100:.1f}%)")
        print(f"  總Token: {self.stats['total_tokens']:,}")
        print(f"  總成本: ${self.stats['total_cost']:.6f}")
        
        if self.stats['performance_data']:
            recent_perf = self.stats['performance_data'][-5:]  # 最近5次
            avg_duration = sum(p['duration'] for p in recent_perf) / len(recent_perf)
            print(f"  平均響應時間: {avg_duration:.3f}秒")
    
    def display_final_report(self):
        """顯示最終報告"""
        print("\n" + "="*80)
        print("語義分析監控報告")
        print("="*80)
        
        total = self.stats['total_requests']
        if total == 0:
            print("無語義分析活動")
            return
        
        print(f"總請求數: {total}")
        print(f"AI分析請求: {self.stats['ai_requests']} ({self.stats['ai_requests']/total*100:.1f}%)")
        print(f"AI識別無意義: {self.stats['ai_meaningless_requests']} ({self.stats['ai_meaningless_requests']/total*100:.1f}%)")
        print(f"過濾請求: {self.stats['filtered_requests']} ({self.stats['filtered_requests']/total*100:.1f}%)")
        print(f"緩存命中: {self.stats['cached_requests']} ({self.stats['cached_requests']/total*100:.1f}%)")
        print(f"錯誤請求: {self.stats['error_requests']} ({self.stats['error_requests']/total*100:.1f}%)")
        print(f"總Token使用: {self.stats['total_tokens']:,}")
        print(f"總成本: ${self.stats['total_cost']:.6f}")
        print(f"平均每請求成本: ${self.stats['total_cost']/total:.6f}")
        
        if self.stats['performance_data']:
            durations = [p['duration'] for p in self.stats['performance_data']]
            print(f"性能統計:")
            print(f"  平均響應時間: {sum(durations)/len(durations):.3f}秒")
            print(f"  最快響應時間: {min(durations):.3f}秒")
            print(f"  最慢響應時間: {max(durations):.3f}秒")
        
        if self.stats['errors']:
            print(f"錯誤統計: {len(self.stats['errors'])} 個錯誤")
            for error in self.stats['errors'][-3:]:  # 顯示最近3個錯誤
                print(f"  [{error['timestamp']}] {error['message']}")

def main():
    """主函數"""
    import argparse
    
    parser = argparse.ArgumentParser(description='語義分析日誌監控')
    parser.add_argument('--interval', type=int, default=5, help='監控間隔（秒）')
    parser.add_argument('--duration', type=int, default=60, help='監控時長（秒）')
    parser.add_argument('--log-file', type=str, help='日誌文件路徑')
    
    args = parser.parse_args()
    
    monitor = SemanticLogMonitor(args.log_file)
    monitor.monitor(args.interval, args.duration)

if __name__ == "__main__":
    main() 