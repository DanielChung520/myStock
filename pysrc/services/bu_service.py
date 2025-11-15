from models.bu import BU
from extensions import db
import logging
from decimal import Decimal

logger = logging.getLogger(__name__)

class BUService:
    @staticmethod
    def create_bu(data):
        try:
            # 處理地理位置數據
            latitude = Decimal(str(data.get('latitude'))) if data.get('latitude') else None
            longitude = Decimal(str(data.get('longitude'))) if data.get('longitude') else None
            
            new_bu = BU(
                id=data['id'],
                org_code=data['org_code'],
                parent=data.get('parent'),
                name=data.get('name'),
                name_cn=data.get('name_cn'),
                type=data.get('type'),
                region=data.get('region'),
                latitude=latitude,
                longitude=longitude,
                area=data.get('area'),
                leader=data.get('leader'),
                deputy=data.get('deputy'),
                void=data.get('void')
            )
            db.session.add(new_bu)
            db.session.commit()
            return new_bu.to_dict()
        except Exception as e:
            db.session.rollback()
            raise ValueError(f"Create BU failed: {str(e)}")

    @staticmethod
    def get_all_bus():
        return [bu.to_dict() for bu in BU.query.all()]

    @staticmethod
    def update_bu(bu_id, data):
        bu = BU.query.get(bu_id)
        if not bu:
            return None
            
        try:
            # 處理地理位置數據
            if 'latitude' in data:
                data['latitude'] = Decimal(str(data['latitude'])) if data['latitude'] else None
            if 'longitude' in data:
                data['longitude'] = Decimal(str(data['longitude'])) if data['longitude'] else None

            for key, value in data.items():
                if hasattr(bu, key):
                    setattr(bu, key, value)
            db.session.commit()
            return bu.to_dict()
        except Exception as e:
            db.session.rollback()
            raise ValueError(f"Update BU failed: {str(e)}")

    @staticmethod
    def delete_bu(bu_id):
        bu = BU.query.get(bu_id)
        if not bu:
            return False
        db.session.delete(bu)
        db.session.commit()
        return True

    @staticmethod
    def get_children(bu_id, recursive=True):
        try:
            # 前置检查
            if not bu_id:
                raise ValueError("BU ID cannot be empty")
            
            query = BU.get_hierarchy(bu_id, direction='down', recursive=recursive)
            results = [bu.to_dict() for bu in query.all()]
            
            # 后置过滤
            if recursive:
                results = [r for r in results if r['id'] != bu_id]
            return results
        except ValueError as ve:
            raise ve  # 已知错误直接传递
        except Exception as e:
            # 记录详细错误日志
            logger.error(f"Database query failed: {str(e)}")
            raise ValueError("Failed to retrieve organization hierarchy")

    @staticmethod
    def get_parents(bu_id, recursive=True):
        """获取上级组织链"""
        try:
            query = BU.get_hierarchy(bu_id, direction='up', recursive=recursive)
            results = [bu.to_dict() for bu in query.all()]
            # 过滤掉自身（当需要完整上级链时）
            return [r for r in results if r['id'] != bu_id]
        except Exception as e:
            raise ValueError(f"Query parents failed: {str(e)}")

    @staticmethod
    def get_root_organization():
        """獲取最高層組織（parent 為空的組織）"""
        try:
            root_org = BU.query.filter(BU.parent.is_(None)).first()
            if not root_org:
                raise ValueError("No root organization found")
            return root_org.to_dict()
        except Exception as e:
            logger.error(f"Failed to get root organization: {str(e)}")
            raise ValueError(f"Failed to get root organization: {str(e)}")

    @staticmethod
    def get_full_organization():
        """獲取完整的組織架構"""
        try:
            # 先獲取根組織
            root_org = BU.query.filter(BU.parent.is_(None)).first()
            if not root_org:
                raise ValueError("No root organization found")
            
            # 遞歸獲取所有子組織
            def build_tree(org):
                org_dict = org.to_dict()
                children = BU.query.filter_by(parent=org.id).all()
                if children:
                    org_dict['children'] = [build_tree(child) for child in children]
                return org_dict
            
            return build_tree(root_org)
        except Exception as e:
            logger.error(f"Failed to get full organization: {str(e)}")
            raise ValueError(f"Failed to get full organization: {str(e)}")

    @staticmethod
    def get_organization_locations():
        """獲取所有組織的地理位置信息"""
        try:
            # 查詢所有有經緯度的組織
            organizations = BU.query.filter(
                BU.latitude.isnot(None),
                BU.longitude.isnot(None)
            ).all()

            # 轉換為所需格式
            locations = [{
                'id': org.id,
                'org_code': org.org_code,
                'name_cn': org.name_cn,
                'type': org.type,
                'latitude': float(org.latitude),
                'longitude': float(org.longitude),
                'region': org.region
            } for org in organizations]

            return locations
        except Exception as e:
            logger.error(f"Error getting organization locations: {str(e)}")
            raise ValueError("Failed to get organization locations")
