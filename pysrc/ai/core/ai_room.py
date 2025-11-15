import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
import uuid

logger = logging.getLogger(__name__)

class AiRoleRoomManager:
    """管理 AI 角色房間資料的類"""
    
    def __init__(self):
        self.AI_ROLE_ROOM_PATH = Path(__file__).parent.parent / "data" / "ai_room.json"

    def _load_ai_role_room(self):
        """加載 ai_room.json 的資料"""
        try:
            with open(self.AI_ROLE_ROOM_PATH, 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception as e:
            logger.error(f"加載 ai_room.json 失敗: {e}")
            return []

    def _save_ai_role_room(self, data):
        """保存資料到 ai_room.json"""
        try:
            with open(self.AI_ROLE_ROOM_PATH, 'w', encoding='utf-8') as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"保存 ai_room.json 失敗: {e}")
            return False

    def _check_expired_roles(self, data):
        """檢查並清理過期的角色房間（硬刪除）"""
        current_time = datetime.now()
        thirty_days_ago = current_time - timedelta(days=30)
        
        # 過濾掉已停用且超過30天的角色房間
        result = []
        for item in data:
            if item.get("activate", 1) == 1:
                result.append(item)
            else:
                last_update = datetime.strptime(item.get("lastUpdate", current_time.strftime("%Y-%m-%d %H:%M:%S")), 
                                              "%Y-%m-%d %H:%M:%S")
                if last_update >= thirty_days_ago:
                    result.append(item)
        return result

    def get_title_list_by_role_name(self, role_name):
        """根據 role_name 顯示 title 列表"""
        data = self._load_ai_role_room()
        return [item["title"] for item in data if item["role_name"] == role_name and item.get("activate", 1) == 1]

    def get_content_by_role_name_and_title(self, role_name, title):
        """根據 role_name 和 title 獲取 content 內容"""
        data = self._load_ai_role_room()
        for item in data:
            if item["role_name"] == role_name and item["title"] == title and item.get("activate", 1) == 1:
                return item["content"]
        return None

    def add_new_ai_role_room(self, role_data):
        """新增 AI 角色房間"""
        try:
            data = self._load_ai_role_room()
            
            # 設置預設值
            default_values = {
                "id": str(uuid.uuid4()),
                "role_name": "",
                "createTime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "lastUpdate": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "title": "",
                "content": "",
                "activate": 1
            }
            
            # 合併預設值和傳入的數據
            new_role = default_values.copy()
            new_role.update(role_data)
            
            # 確保必要欄位存在
            if not new_role["role_name"] or not new_role["title"]:
                raise ValueError("缺少必要欄位：role_name 或 title")
                
            data.append(new_role)
            return self._save_ai_role_room(data)
            
        except Exception as e:
            logger.error(f"新增 AI 角色房間失敗: {e}")
            return False

    def update_ai_role_room(self, role_name, title, role_data):
        """更新 AI 角色房間"""
        data = self._load_ai_role_room()
        for item in data:
            if item["role_name"] == role_name and item["title"] == title and item.get("activate", 1) == 1:
                role_data["lastUpdate"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                item.update(role_data)
                return self._save_ai_role_room(data)
        return False

    def soft_delete_ai_role_room(self, role_name, title):
        """軟刪除 AI 角色房間（activate=0）"""
        data = self._load_ai_role_room()
        for item in data:
            if item["role_name"] == role_name and item["title"] == title and item.get("activate", 1) == 1:
                item["activate"] = 0
                item["lastUpdate"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                return self._save_ai_role_room(data)
        return False

    def hard_delete_expired_roles(self):
        """硬刪除過期的角色房間（activate=0 且超過30天）"""
        data = self._load_ai_role_room()
        cleaned_data = self._check_expired_roles(data)
        if len(data) != len(cleaned_data):
            return self._save_ai_role_room(cleaned_data)
        return True

# 實例化 AiRoleRoomManager
ai_room_manager = AiRoleRoomManager() 