import json
import logging
import os
from pathlib import Path
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class AIRolesManager:
    """管理 AI 角色資料的類"""

    def __init__(self):
        # 定義 ai_roles.json 的路徑
        self.AI_ROLES_PATH = Path(__file__).parent.parent / "data" / "ai_roles.json"
        logger.info(f"AI roles file path: {self.AI_ROLES_PATH}")
        
        # 確保目錄存在
        self.AI_ROLES_PATH.parent.mkdir(parents=True, exist_ok=True)
        
        # 如果文件不存在，創建一個空的 JSON 文件
        if not self.AI_ROLES_PATH.exists():
            logger.info("Creating new ai_roles.json file")
            with open(self.AI_ROLES_PATH, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
        else:
            logger.info("ai_roles.json file exists")
            # 驗證文件權限
            if not os.access(self.AI_ROLES_PATH, os.R_OK | os.W_OK):
                logger.error("Insufficient permissions for ai_roles.json")
                raise PermissionError("Insufficient permissions for ai_roles.json")
            # 驗證文件內容
            try:
                with open(self.AI_ROLES_PATH, 'r', encoding='utf-8') as f:
                    json.load(f)
                logger.info("ai_roles.json content is valid JSON")
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON in ai_roles.json: {e}")
                raise

    def _check_expired_roles(self, roles):
        """檢查並清理過期的角色"""
        try:
            current_time = datetime.now()
            thirty_days_ago = current_time - timedelta(days=30)
            
            # 過濾掉已停用且超過30天的角色
            result = []
            for role in roles:
                if role.get("activate", 1) == 1:
                    result.append(role)
                else:
                    role_time = datetime.strptime(role.get("timeStamp", current_time.strftime("%Y-%m-%d %H:%M:%S")), 
                                                "%Y-%m-%d %H:%M:%S")
                    if role_time >= thirty_days_ago:
                        result.append(role)
                    else:
                        # 如果角色已過期，執行強制刪除
                        logger.info(f"Removing expired role: {role.get('role_name')}")
                        self.force_delete_role(role["role_name"])
            return result
        except Exception as e:
            logger.error(f"Error in _check_expired_roles: {e}")
            return roles

    def _load_ai_roles(self):
        """加載 ai_roles.json 的資料"""
        try:
            logger.info(f"Loading AI roles from {self.AI_ROLES_PATH}")
            if not self.AI_ROLES_PATH.exists():
                logger.warning("ai_roles.json does not exist")
                return []
                
            with open(self.AI_ROLES_PATH, 'r', encoding='utf-8') as file:
                roles = json.load(file)
                logger.info(f"Loaded {len(roles)} roles")
                # 在加載時進行清理
                cleaned_roles = self._check_expired_roles(roles)
                # 如果有角色被清理，則保存更新後的檔案
                if len(roles) != len(cleaned_roles):
                    self._save_ai_roles(cleaned_roles)
                return cleaned_roles
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error in ai_roles.json: {e}")
            return []
        except Exception as e:
            logger.error(f"Error loading ai_roles.json: {e}")
            return []

    def _save_ai_roles(self, roles):
        """保存資料到 ai_roles.json"""
        try:
            # 在保存前進行清理
            cleaned_roles = self._check_expired_roles(roles)
            with open(self.AI_ROLES_PATH, 'w', encoding='utf-8') as file:
                json.dump(cleaned_roles, file, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(cleaned_roles)} roles to ai_roles.json")
            return True
        except Exception as e:
            logger.error(f"Error saving ai_roles.json: {e}")
            return False

    def get_all_ai_roles(self, include_inactive=False):
        """獲取所有 AI 角色列表"""
        try:
            roles = self._load_ai_roles()
            if not include_inactive:
                roles = [r for r in roles if r.get("activate", 1) == 1]
            logger.info(f"Retrieved {len(roles)} roles (include_inactive={include_inactive})")
            return roles
        except Exception as e:
            logger.error(f"Error in get_all_ai_roles: {e}")
            return []

    def get_ai_role_by_name(self, role_name):
        """根據角色名稱獲取特定 AI 角色資料"""
        try:
            logger.info(f"Looking for role: {role_name}")
            roles = self._load_ai_roles()
            role = next((r for r in roles if r["role_name"] == role_name and r.get("activate", 1) == 1), None)
            if role:
                logger.info(f"Found role: {role_name}")
            else:
                logger.warning(f"Role not found: {role_name}")
            return role
        except Exception as e:
            logger.error(f"Error in get_ai_role_by_name: {e}")
            return None

    def add_new_ai_role(self, role_data):
        """新增 AI 角色"""
        try:
            roles = self._load_ai_roles()
            
            # 建立預設值字典
            default_values = {
                "role_name": "",
                "systemPrompt": {
                    "roleJob": "",
                    "skill": "",
                    "knowledge": "",
                    "restrict": ""
                },
                "avatar": "https://example.com/avatar.png",
                "activate": 1,
                "timeStamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # 合併預設值和傳入的數據
            new_role = default_values.copy()
            
            # 更新 systemPrompt
            if "systemPrompt" in role_data:
                new_role["systemPrompt"].update(role_data["systemPrompt"])
            
            # 更新其他欄位
            for key, value in role_data.items():
                if key != "systemPrompt":
                    new_role[key] = value
            
            # 確保必要欄位存在
            if not new_role["role_name"]:
                raise ValueError("缺少必要欄位：role_name")
                
            roles.append(new_role)
            return self._save_ai_roles(roles)
            
        except Exception as e:
            logger.error(f"新增 AI 角色失敗: {e}")
            return False

    def update_existing_ai_role(self, role_name, role_data):
        """更新 AI 角色"""
        roles = self._load_ai_roles()
        for role in roles:
            if role["role_name"] == role_name:
                role_data["timeStamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                # 保持原有的 activate 狀態，除非明確要求更改
                if "activate" not in role_data:
                    role_data["activate"] = role.get("activate", 1)
                role.update(role_data)
                return self._save_ai_roles(roles)
        return False

    def delete_ai_role(self, role_name):
        """將 AI 角色標記為已刪除（軟刪除）"""
        roles = self._load_ai_roles()
        for role in roles:
            if role["role_name"] == role_name:
                role["activate"] = 0
                role["timeStamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                return self._save_ai_roles(roles)
        return False

    def force_delete_role(self, role_name):
        """強制刪除 AI 角色（硬刪除）"""
        roles = self._load_ai_roles()
        roles = [r for r in roles if r["role_name"] != role_name]
        return self._save_ai_roles(roles)

# 實例化 AIRolesManager
ai_roles_manager = AIRolesManager() 