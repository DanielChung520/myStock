# API 路由文檔
app.py 裡定義的 API 路由藍圖，詳解如下：

    logger.debug("Registering blueprints...")
    app.register_blueprint(function_bp, url_prefix='/api/system')
    app.register_blueprint(users_bp, url_prefix='/api/users')
    app.register_blueprint(map_bp, url_prefix='/api/map')
    app.register_blueprint(role_bp, url_prefix='/api/roles')
    app.register_blueprint(stk_bp, url_prefix='/api/stock')
    app.register_blueprint(geocoding_bp,url_prefix='/api/geocoding')
    app.register_blueprint(so_bp, url_prefix='/api/sales')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')
    logger.debug("Users blueprint registered with prefix: /api")



## 用戶相關 (Users)

### 用戶認證
- `POST /api/users/auth/login` - 用戶登錄
- `POST /api/users/auth/logout` - 用戶登出
- `POST /api/users/auth/register` - 用戶註冊

### 用戶管理
- `GET /api/users/` - 獲取所有用戶
- `GET /api/users/<user_id>` - 獲取特定用戶信息
- `PUT /api/users/<user_id>` - 更新用戶信息
- `DELETE /api/users/<user_id>` - 刪除用戶

## 系統功能 (Functions)

### 系統操作
- `GET /api/system/functions` - 獲取所有系統功能
- `POST /api/system/functions` - 創建新系統功能
- `GET /api/system/functions/<function_id>` - 獲取特定功能
- `PUT /api/system/functions/<function_id>` - 更新功能
- `DELETE /api/system/functions/<function_id>` - 刪除功能

## 地圖相關 (Map)

### 區域管理 (Regions)
- `GET /api/map/regions` - 獲取所有區域
- `POST /api/map/regions` - 創建新區域
- `GET /api/map/regions/<region_id>` - 獲取特定區域
- `PUT /api/map/regions/<region_id>` - 更新特定區域
- `DELETE /api/map/regions/<region_id>` - 刪除特定區域

### 地圖區域管理 (Map Regions)
- `GET /api/map/map-regions` - 獲取所有地圖區域
- `POST /api/map/map-regions` - 創建新的地圖區域
- `GET /api/map/map-regions/<path_id>` - 獲取特定地圖區域
- `PUT /api/map/map-regions/<path_id>` - 更新特定地圖區域
- `DELETE /api/map/map-regions/<path_id>` - 刪除特定地圖區域

#### 地圖區域詳情
- `GET /api/map/map-regions/<path_id>/details` - 獲取地圖區域詳細信息
- `POST /api/map/map-regions/<path_id>/coordinates` - 更新地圖區域坐標
- `GET /api/map/map-regions/by-region/<region_id>` - 獲取指定區域的所有地圖區域


#### 國家管理
- `GET /api/map/countries` - 獲取所有國家
- `POST /api/map/countries` - 創建新國家
- `GET /api/map/countries/<country_id>` - 獲取特定國家
- `PUT /api/map/countries/<country_id>` - 更新特定國家
- `DELETE /api/map/countries/<country_id>` - 刪除特定國家

## 角色管理 (Roles)

### 基本角色操作
- `POST /api/roles/` - 創建新角色
- `GET /api/roles/` - 獲取所有角色
- `GET /api/roles/<role_id>` - 獲取特定角色
- `PUT /api/roles/<role_id>` - 更新特定角色
- `DELETE /api/roles/<role_id>` - 刪除特定角色

### 角色功能管理
- `POST /api/roles/function` - 創建或更新角色的功能權限
- `GET /api/roles/function` - 獲取所有角色功能
- `GET /api/roles/function/<role_id>` - 獲取特定角色的功能權限
- `PUT /api/roles/function/<role_function_id>` - 更新角色功能
- `DELETE /api/roles/function/<role_function_id>` - 刪除角色功能

## 組織架構相關 (BU)

### 基本組織操作
- `POST /api/bu/` - 創建新組織單位
  - 請求體示例：
    ```json
    {
        "id": "uuid-string",
        "org_code": "ORG001",
        "parent": "parent-uuid",
        "name": "Organization Name",
        "name_cn": "組織名稱",
        "type": "department",
        "region": "Asia",
        "latitude": 25.0374,
        "longitude": 121.5643,
        "area": "North",
        "leader": "Leader Name",
        "deputy": "Deputy Name",
        "void": "N"
    }
    ```

- `GET /api/bu/` - 獲取所有組織單位
  - 返回所有組織單位的列表

- `PUT /api/bu/<bu_id>` - 更新特定組織單位
  - 請求體格式同創建，但所有欄位都是可選的

- `DELETE /api/bu/<bu_id>` - 刪除特定組織單位

### 組織層級查詢
- `GET /api/bu/<bu_id>/children` - 獲取下級組織
  - 查詢參數：
    - `recursive`: boolean (默認 false) - 是否遞歸獲取所有子層級
  - 示例：
    - 獲取直接下級：`GET /api/bu/123/children`
    - 獲取所有下級：`GET /api/bu/123/children?recursive=true`

- `GET /api/bu/<bu_id>/parents` - 獲取上級組織
  - 查詢參數：
    - `recursive`: boolean (默認 true) - 是否遞歸獲取所有父層級
  - 示例：
    - 獲取直接上級：`GET /api/bu/123/parents?recursive=false`
    - 獲取所有上級：`GET /api/bu/123/parents`

### 組織架構查詢
- `GET /api/bu/organization/root` - 獲取最高層組織
  - 返回 parent 為空的根組織

- `GET /api/bu/organization/full` - 獲取完整組織架構
  - 返回從根組織開始的完整組織樹
  - 包含所有層級的子組織

## 地理編碼服務 (Geocoding)

### 地址轉換坐標
- `POST /api/geocoding/address-to-coords` - 將地址轉換為地理坐標
  - 請求體示例：
    ```json
    {
        "address": "台北市信義區市府路1號"
    }
    ```
  - 成功響應示例：
    ```json
    {
        "success": true,
        "data": {
            "latitude": 25.0374,
            "longitude": 121.5643,
            "display_name": "台北市政府, 1, 市府路, 信義區, 台北市, 11008, 台灣",
            "used_address": "台灣台北市信義區市府路1號",
            "attributes": {
                "country": "台灣",
                "country_code": "tw",
                "state": "台北市",
                "city": "台北市",
                "district": "信義區",
                "suburb": "信義區",
                "postcode": "11008",
                "road": "市府路"
            }
        }
    }
    ```
  - 錯誤響應示例：
    ```json
    {
        "success": false,
        "error": "Address not found",
        "searched_addresses": [
            "台灣xxx",
            "xxx",
            "..."
        ],
        "original_address": "原始輸入地址"
    }
    ```

注意事項：
1. 所有 API 響應都包含 `success` 字段表示操作是否成功
2. 錯誤響應會包含具體的錯誤信息
3. 地理編碼服務會嘗試多種地址格式以提高成功率
4. 所有 ID 參數都使用 UUID 格式
5. 經緯度數據使用 decimal(10,4) 格式儲存

## 銷售訂單相關 (Sales Orders)

### 訂單基本操作
- `POST /api/sales/orders/bulk` - 批量創建訂單
  - 請求體示例：
    ```json
    {
        "orders": [
            {
                "order_id": "ORD20240209001",
                "order_date": "2024-02-09T00:00:00",
                "order_status": 1,
                "order_source": 1,
                "total_amount": 1000.00,
                "actual_cost": 700.00,
                "gross_profit": 300.00,
                "customer_id": "C0001",
                "customer_name": "測試客戶",
                "customer_type": 1,
                "customer_level": 1,
                "industry_type": "製造業",
                "dept_id": "1001",
                "dept_name": "銷售總部",
                "sales_id": "S0001",
                "sales_name": "銷售員A",
                "discount_rate": 0.9,
                "payment_method": 1
            }
        ],
        "details": [
            {
                "order_id": "ORD20240209001",
                "product_id": "P0001",
                "product_name": "測試產品",
                "product_category": "電子產品",
                "brand_name": "品牌A",
                "quantity": 2,
                "unit_price": 500.00,
                "total_price": 1000.00,
                "unit_cost": 350.00,
                "gross_profit": 300.00
            }
        ]
    }
    ```

- `GET /api/sales/orders` - 查詢訂單列表
  - 查詢參數：
    - `start_date`: 開始日期 (YYYY-MM-DD)
    - `end_date`: 結束日期 (YYYY-MM-DD)
    - `customer_id`: 客戶ID
    - `dept_id`: 部門ID
  - 示例：
    - 按時間範圍查詢：`GET /api/sales/orders?start_date=2023-01-01&end_date=2023-12-31`
    - 按客戶查詢：`GET /api/sales/orders?customer_id=C0001`
    - 按部門查詢：`GET /api/sales/orders?dept_id=1001`

- `GET /api/sales/orders/<order_id>/details` - 獲取訂單明細
  - 示例：`GET /api/sales/orders/ORD20240209001/details`

### 銷售統計查詢
- `GET /api/sales/summary/customer` - 獲取客戶銷售匯總
  - 查詢參數：
    - `start_date`: 開始日期 (YYYY-MM-DD)
    - `end_date`: 結束日期 (YYYY-MM-DD)
  - 返回數據包含：
    - 客戶ID和名稱
    - 訂單數量
    - 總銷售額
    - 總毛利

- `GET /api/sales/summary/department` - 獲取部門銷售匯總
  - 查詢參數：
    - `start_date`: 開始日期 (YYYY-MM-DD)
    - `end_date`: 結束日期 (YYYY-MM-DD)
  - 返回數據包含：
    - 部門ID和名稱
    - 訂單數量
    - 總銷售額
    - 總毛利

- `GET /api/sales/summary/department/hierarchy` - 獲取部門層級銷售匯總
  - 查詢參數：
    - `dept_id`: 部門ID (必填)
    - `start_date`: 開始日期 (YYYY-MM-DD)
    - `end_date`: 結束日期 (YYYY-MM-DD)
    - `include_subordinates`: 是否包含下屬部門 (true/false)
  - 返回數據包含：
    - 各部門的銷售統計
    - 訂單數量
    - 總銷售額和成本
    - 總毛利
    - 平均折扣率
    - 客戶數量
    - 產品類別數量
    - 當 include_subordinates=true 時，包含部門總計數據
  - 示例：
    - 查詢單個部門：`GET /api/sales/summary/department/hierarchy?dept_id=1001`
    - 查詢部門及下屬：`GET /api/sales/summary/department/hierarchy?dept_id=1001&include_subordinates=true`
    - 帶時間範圍：`GET /api/sales/summary/department/hierarchy?dept_id=1001&include_subordinates=true&start_date=2023-01-01&end_date=2023-12-31`

## 銷售預測 (Sales Prediction)

### 模型訓練
- `POST /api/sales/predict/train` - 訓練預測模型
  - 請求體示例：
    ```json
    {
        "start_date": "2023-01-01",
        "end_date": "2023-12-31",
        "dept_id": "1001",
        "model_params": {
            "n_estimators": 150,
            "max_depth": 6,
            "learning_rate": 0.05
        },
        "test_size": 0.25
    }
    ```
  - 響應示例：
    ```json
    {
        "status": "success",
        "model_version": "20240209153000",
        "metrics": {
            "mse": 1200.45,
            "mae": 28.34,
            "r2": 0.89,
            "explained_variance": 0.91
        },
        "feature_importance": {
            "order_month": 0.15,
            "customer_type_1": 0.12,
            "...": "..."
        }
    }
    ```

### 預測接口
- `POST /api/sales/predict` - 使用指定模型版本進行預測
  - 請求體示例：
    ```json
    {
        "model_version": "20240209153000",
        "features": {
            "order_year": 2024,
            "order_month": 3,
            "customer_type_1": 1,
            "...": "..."
        }
    }
    ```
  - 響應示例：
    ```json
    {
        "prediction": 15000.45,
        "model_version": "20240209153000",
        "confidence": 0.92
    }
    ```

### 模型管理
- `GET /api/sales/predict/models` - 獲取所有模型版本
- `GET /api/sales/predict/models/<version>` - 獲取指定版本模型詳情