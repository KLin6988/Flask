from flask import Flask, jsonify, request
from datetime import datetime

app = Flask(__name__)

@app.route('/')
def home():
    return 'Hello Flask! - 我是K.Lin'


@app.route('/about')
def about():
    return '這是關於我的介紹！！！！'

@app.route('/menow')
def menow():
    return jsonify({"message": "A我正在職訓中心受訓！！！！"}) 

@app.route('/info')
def info():
    return jsonify({"message": "API運作正常！！！！"})


#建立一個模擬資料庫
products = [
    {
          "created_at": "2026-11-26 14:57:19",
          "id": 1,
          "name": "咖啡01",
          "price": "60"
        },
        {
          "created_at": "2026-11-26 14:57:19",
          "id": 2,
          "name": "咖啡02",
          "price": "60"
        },
        {
          "created_at": "2026-11-26 14:57:19",
          "id": 3,
          "name": "咖啡03",
          "price": "60"
        },
        {
          "created_at": "2026-11-26 14:57:19",
          "id": 4,
          "name": "咖啡04",
          "price": "60"
        },
        {
          "created_at": "2026-11-26 14:57:19",
          "id": 5,
          "name": "咖啡05",
          "price": "60"
        },
        {
          "created_at": "2026-11-26 14:57:19",
          "id": 6,
          "name": "咖啡06",
          "price": "60"
        },
        {
          "created_at": "2026-11-26 14:57:19",
          "id": 7,
          "name": "咖啡07",
          "price": "60"
        },
        {
          "created_at": "2026-11-26 14:57:19",
          "id": 8,
          "name": "咖啡08",
          "price": "60"
        },
        {
          "created_at": "2026-11-26 14:57:19",
          "id": 9,
          "name": "咖啡09",
          "price": "60"
        },
        {
          "created_at": "2026-11-26 14:57:19",
          "id": 10,
          "name": "咖啡10",
          "price": "60"
        }
]
#用ID找產品的function 
def find_product(id: int):
    for product in products:
          if product["id"] == id:
               return product
    return None



   

#建立 POST API 路由 / product
@app.route('/product', methods = ['POST'])
def product_add():
    #從前端接收資料(JSON)
    try:
        data = request.get_json()
        if data is None:
            raise ValueError
    except Exception:
        return jsonify({"error" : "請傳送)JSON 格式的資料"}),400
    
    #取得產品名稱與價格
    name = data.get("name")
    price = data.get("price")

    #★★★資料驗證★★★
    if not name or not price:
        return jsonify({"error" : "請提供產品與價格"}), 400

    #將資料擺入模擬資料庫 products
    product = {
        "id" : len(products) +1,
        "name" : name, 
        "price": price,
        "create_at" : datetime.now().strftime("%Y-%m-%d %H-%M-%S")

    }

    products.append(product)

    return jsonify({"message": "新增成功", "newdata" : product, "products" : products}), 201

#建立 GET API 路由 / product
@app.route("/product", methods=["GET"])
def product_get_all():
    return jsonify({"message": "產品資料讀取成功", "products":"products"}),200

#建立 GET API 路由 / product/id
@app.route("/product/<int:id>", methods=["GET"])
def product_get(id):
    #尋找指定ID的產品
    for product in products:
        if product["id"] == id:
            return jsonify({
                "message": "產品資料讀取成功",
                "product" : product

            }),200

    return jsonify({"error": "查無此產品"}), 404

#建立 DELETE API 路由 / product/id
@app.route("/product/<int:id>", methods=["DELETE"])
def product_delete(id):
    #尋找指定ID的產品,並且刪除
    for product in products:
            if product["id"] == id:
                #刪除指定產品
                products.remove(product)

                return jsonify({
                    "message": "產品刪除成功",
                    "product" : product
                }),200
    return jsonify({"error": "查無此產品"}), 404


#建立 PUT API 路由 / product/id
@app.route("/product/<int:id>", methods=["PUT"])
def product_update(id):
    #從前端接收資料(JSON)
    try:
            data = request.get_json()
            if data is None:
                raise ValueError
    except Exception:
            return jsonify({"error" : "請傳送)JSON 格式的資料"}),400
        
    #取得產品名稱與價格
    name = data.get("name")
    price = data.get("price")
        
     #★★★資料驗證★★★
    if not name or not price:
            return jsonify({"error" : "請提供產品與價格"}), 400

    if name is not None and not isinstance(name,str):
        return jsonify({"error": "產品名稱必須為文字格式"}), 400
    if price is not None and not isinstance(price,(int, float)):
        return jsonify({"error": "產品價格必須為數字格式"}), 400
    if isinstance(price,(int, float)) and price <0:
        return jsonify({"error": "產品價格不可以是負數"}), 400
  
   #尋找要更新的產品
    target = find_product(id) 
    if target is None:
       return jsonify({"error":"查無此產品"}) 
    if target is not None:
         for product in products:
              if product["id"] != id and product["name"] == name:
                 return jsonify({"error": "產品名稱已存，不可以重覆"}), 409  

              
    #執行更新

    if name is not None:
         target["name"] = name
    if price is not None:
         target["price"] = price

    return jsonify({"message" : "更新成功", "product " : target}),200

#啟動伺服器，port設定為8888

if __name__== '__main__':
    app.run(debug=True, host="0.0.0.0", port=8888)