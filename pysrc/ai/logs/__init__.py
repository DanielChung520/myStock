"""
AI模組日誌配置
"""

import os
import logging
from pathlib import Path

# 確保logs目錄存在
logs_dir = Path(__file__).parent
logs_dir.mkdir(exist_ok=True) 