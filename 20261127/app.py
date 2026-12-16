import uuid
import math
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # 啟用 CORS，允許前端跨來源請求（例如 Live Server / 不同 Port）


@app.route('/')
def home():
    return 'Hello Flask! - 我是K.Lin'


@app.route('/about')
def about():
    return '這是關於我的介紹！！！！'


@app.route('/menow')
def menow():
    return jsonify({"message": "我正在職訓中心受訓！！！！"})


@app.route('/info')
def info():
    return jsonify({"message": "API運作正常！！！！"})


# 模擬資料庫：使用 List 搭配 Dictionary 儲存產品資料（至少 5 筆初始資料）
products = [
    {
        "id": "11111111-1111-4111-8111-111111111101",
        "name": "美式黑咖啡",
        "category": "飲品",
        "price": 60,
        "num": 50,
        "remark": "熱飲/冰飲皆可"
    },
    {
        "id": "11111111-1111-4111-8111-111111111102",
        "name": "拿鐵咖啡",
        "category": "飲品",
        "price": 85,
        "num": 40,
        "remark": "使用鮮乳坊鮮奶"
    },
    {
        "id": "11111111-1111-4111-8111-111111111103",
        "name": "原味可頌",
        "category": "烘焙",
        "price": 45,
        "num": 30,
        "remark": "每日現烤出爐"
    },
    {
        "id": "11111111-1111-4111-8111-111111111104",
        "name": "抹茶千層蛋糕",
        "category": "甜點",
        "price": 130,
        "num": 15,
        "remark": "需冷藏保存"
    },
    {
        "id": "11111111-1111-4111-8111-111111111105",
        "name": "手沖濾掛禮盒",
        "category": "禮盒",
        "price": 320,
        "num": 20,
        "remark": "內含 10 入濾掛包"
    }
]


# ==========================================
# 共用輔助函式：查詢、重複檢查與欄位驗證
# ==========================================

def find_product(product_id):
    """依據字串 id 尋找產品，找到回傳 Dict，找不到回傳 None"""
    for product in products:
        if product["id"] == str(product_id):
            return product
    return None


def is_duplicate_name(name, exclude_id=None):
    """檢查產品名稱是否重複（更新時可排除自己的 id）"""
    target_name = name.strip()
    for product in products:
        if exclude_id is not None and product["id"] == str(exclude_id):
            continue
        if product["name"] == target_name:
            return True
    return False


def get_json_body():
    """取得並驗證 Request 的 JSON 格式，無效時回傳 (None, 錯誤回應)"""
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return None, (jsonify({"error": "請傳送有效的 JSON 物件格式資料"}), 400)
        return data, None
    except Exception:
        return None, (jsonify({"error": "請傳送有效的 JSON 格式資料"}), 400)


def validate_product_fields(data, require_all=True):
    """
    驗證產品欄位：
    - require_all=True（用於 POST 與 PUT）：檢查 name, category, price, num 必填與型態
    - require_all=False（用於 PATCH）：僅檢查有傳入的欄位
    回傳 (cleaned_data, error_response)
    """
    cleaned = {}

    # 1. 驗證產品名稱（name）
    if require_all or "name" in data:
        name = data.get("name")
        if not isinstance(name, str) or name.strip() == "":
            return None, (jsonify({"error": "產品名稱不得為空白，且必須為字串"}), 400)
        cleaned["name"] = name.strip()

    # 2. 驗證產品分類（category）
    if require_all or "category" in data:
        category = data.get("category")
        if not isinstance(category, str) or category.strip() == "":
            return None, (jsonify({"error": "產品分類不得為空白，且必須為字串"}), 400)
        cleaned["category"] = category.strip()

    # 3. 驗證產品價格（price）：非負數（排除 Python 中 bool 為 int 子類別的情況）
    # if require_all or "price" in data:
    #     price = data.get("price")
    #     if isinstance(price, bool) or not isinstance(price, (int, float)):
    #         return None, (jsonify({"error": "產品價格必須為數字格式"}), 400)
    #     if price < 0:
    #         return None, (jsonify({"error": "產品價格必須為非負數"}), 400)
    #     cleaned["price"] = price

# 3. 驗證產品價格（price）：非負數（支援數字與數字字串，排除 bool）
    if require_all or "price" in data:
        price = data.get("price")
        
        # 排除布林值，並確保輸入為 int、float 或 str
        if isinstance(price, bool) or not isinstance(price, (int, float, str)):
            return None, (jsonify({"error": "產品價格必須為數字格式"}), 400)
        
        # 嘗試轉換為浮點數（處理數字字串與純數字）
        try:
            numeric_price = float(price)
        except ValueError:
            return None, (jsonify({"error": "產品價格必須為數字格式"}), 400)
        
        # 排除 NaN 或 Infinity（避免字串 "nan" 或 "inf" 通過 float() 轉換）
        if math.isnan(numeric_price) or math.isinf(numeric_price):
            return None, (jsonify({"error": "產品價格必須為有效數字"}), 400)
            
        if numeric_price < 0:
            return None, (jsonify({"error": "產品價格必須為非負數"}), 400)
            
        cleaned["price"] = numeric_price

    # 4. 驗證庫存數量（num）：非負整數（排除 bool）
    # if require_all or "num" in data:
    #     num = data.get("num")
    #     if isinstance(num, bool) or not isinstance(num, int):
    #         return None, (jsonify({"error": "庫存數量必須為整數格式"}), 400)
    #     if num < 0:
    #         return None, (jsonify({"error": "庫存數量必須為非負整數"}), 400)
    #     cleaned["num"] = num

    # 4. 驗證庫存數量（num）：非負整數（支援整數與整數字串，排除 bool 與小數）
    if require_all or "num" in data:
        num = data.get("num")
        
        # 排除布林值，並限制只接受 int 或 str（不接受 float）
        if isinstance(num, bool) or not isinstance(num, (int, str)):
            return None, (jsonify({"error": "庫存數量必須為整數格式"}), 400)
        
        # 嘗試轉換為整數（字串若包含小數點如 "10.5" 會自動觸發 ValueError）
        try:
            int_num = int(num)
        except ValueError:
            return None, (jsonify({"error": "庫存數量必須為整數格式"}), 400)
            
        if int_num < 0:
            return None, (jsonify({"error": "庫存數量必須為非負整數"}), 400)
            
        cleaned["num"] = int_num


    # 5. 驗證產品備註（remark）：選填，若提供需為字串
    if "remark" in data:
        remark = data.get("remark")
        if remark is None:
            cleaned["remark"] = ""
        elif not isinstance(remark, str):
            return None, (jsonify({"error": "產品備註必須為字串格式"}), 400)
        else:
            cleaned["remark"] = remark.strip()
    elif require_all:
        cleaned["remark"] = ""

    return cleaned, None


# ==========================================
# 產品 CRUD API 路由（相容 json-server）
# ==========================================

# GET /product：讀取全部產品（直接回傳 JSON Array）
@app.route("/product", methods=["GET"])
def product_get_all():
    return jsonify(products), 200


# GET /product/<id>：讀取指定產品（直接回傳 JSON Object）
@app.route("/product/<string:product_id>", methods=["GET"])
def product_get(product_id):
    product = find_product(product_id)
    if product is None:
        return jsonify({"error": "查無此產品"}), 404
    return jsonify(product), 200


# POST /product：新增產品（直接回傳新增後的 JSON Object，狀態碼 201）
@app.route("/product", methods=["POST"])
def product_add():
    data, err = get_json_body()
    if err is not None:
        return err

    cleaned, val_err = validate_product_fields(data, require_all=True)
    if val_err is not None:
        return val_err

    if is_duplicate_name(cleaned["name"]):
        return jsonify({"error": "產品名稱已存在，不得重複"}), 409

    # 產生字串格式的 UUID 作為唯一識別碼，不採用前端傳入的 id
    new_product = {
        "id": str(uuid.uuid4()),
        "name": cleaned["name"],
        "category": cleaned["category"],
        "price": cleaned["price"],
        "num": cleaned["num"],
        "remark": cleaned["remark"]
    }

    products.append(new_product)
    return jsonify(new_product), 201


# PUT /product/<id>：完整更新產品（需提供完整可編輯欄位，回傳更新後的 JSON Object）
@app.route("/product/<string:product_id>", methods=["PUT"])
def product_put(product_id):
    target = find_product(product_id)
    if target is None:
        return jsonify({"error": "查無此產品"}), 404

    data, err = get_json_body()
    if err is not None:
        return err

    cleaned, val_err = validate_product_fields(data, require_all=True)
    if val_err is not None:
        return val_err

    if is_duplicate_name(cleaned["name"], exclude_id=product_id):
        return jsonify({"error": "產品名稱已存在，不得重複"}), 409

    # 僅更新可編輯欄位，保留原本的 id
    target["name"] = cleaned["name"]
    target["category"] = cleaned["category"]
    target["price"] = cleaned["price"]
    target["num"] = cleaned["num"]
    target["remark"] = cleaned["remark"]

    return jsonify(target), 200


# PATCH /product/<id>：部分更新產品（僅更新前端傳入的指定欄位，回傳更新後的 JSON Object）
@app.route("/product/<string:product_id>", methods=["PATCH"])
def product_patch(product_id):
    target = find_product(product_id)
    if target is None:
        return jsonify({"error": "查無此產品"}), 404

    data, err = get_json_body()
    if err is not None:
        return err

    # 若前端嘗試修改 id，直接忽略或拒絕；此處採用忽略 id 並驗證其餘欄位
    cleaned, val_err = validate_product_fields(data, require_all=False)
    if val_err is not None:
        return val_err

    if "name" in cleaned and is_duplicate_name(cleaned["name"], exclude_id=product_id):
        return jsonify({"error": "產品名稱已存在，不得重複"}), 409

    for key, value in cleaned.items():
        target[key] = value

    return jsonify(target), 200


# DELETE /product/<id>：刪除指定產品（直接回傳被刪除的 JSON Object）
@app.route("/product/<string:product_id>", methods=["DELETE"])
def product_delete(product_id):
    target = find_product(product_id)
    if target is None:
        return jsonify({"error": "查無此產品"}), 404

    products.remove(target)
    return jsonify(target), 200


if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port=8889)