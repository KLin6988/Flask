from flask import Flask, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import uuid

app = Flask(__name__)


# 自動建立資料庫
def init_db():
    conn = sqlite3.connect("member.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            email TEXT NOT NULL,
            auth_token TEXT,
            role TEXT NOT NULL DEFAULT 'member',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 檢查預設會員是否存在
    cursor.execute("SELECT id FROM users WHERE username = ?", ("admin",))
    row = cursor.fetchone()

    if row is None:
        # 新增 admin/admin role:admin
        username = "admin"
        password = "admin"
        email = "admin@admin.com"
        role = "admin"

        hashed_password = generate_password_hash(password)

        cursor.execute(
            "INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)",
            (username, hashed_password, email, role),
        )

        print("預設管理員建立成功!")

    conn.commit()
    conn.close()


# 驗證 Auth_Token
def check_auth_token():
    # 從Header 取得Auth Token
    auth_token = request.headers.get("Auth-Token")

    if not auth_token:
        return None

    # 查詢這筆auth_token 所對應到的會員
    conn = sqlite3.connect("member.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, role FROM users WHERE auth_token = ?", (auth_token,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None

    user = {
        "id" : row[0],
        "username" : row[1],
        "email": row[2],
        "role" : row[3] 
    }

    return user


@app.route("/info")
def info():
    #身分驗證
    login_user = check_auth_token()

    if login_user is None: 
        return jsonify({"error": "請先登入會員"}), 401

    return jsonify(
        {
            "message": "API運作正常!",
            "user"  : login_user
        }
    ), 200


# 註冊新會員API  /member  POST
@app.route("/member", methods=["POST"])
def member_add():
    # 從前端接收資料(JSON)
    try:
        data = request.get_json()
        if data is None:
            raise ValueError
    except Exception:
        return jsonify({"error": "請傳送JSON格式的資料"}), 400

    # 取得username與password email
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")

    if username is None or not isinstance(username, str):
        return jsonify({"error": "username必須為文字格式"}), 400
    if password is not None and not isinstance(password, str):
        return jsonify({"error": "password必須為文字格式"}), 400
    # 補email 正規表達式
    if email is not None and not isinstance(email, str):
        return jsonify({"error": "email必須為文字格式"}), 400

    conn = sqlite3.connect("member.db")
    cursor = conn.cursor()
    # 檢查帳號是否已經存在
    # 1.解釋什麼是sql injection?
    # 2.專案用在哪裡解決與防止這個攻擊?

    cursor.execute("SELECT username FROM users WHERE username = ?", (username,))
    existing_username = cursor.fetchone()
    if existing_username:
        conn.close()
        return jsonify({"error": "此帳號已經存在"}), 409

    # 密碼雜湊(hash)
    hashed_password = generate_password_hash(password)

    # 新增資料到資料庫
    cursor.execute(
        "INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
        (username, hashed_password, email),
    )
    conn.commit()
    conn.close()

    return (
        jsonify({"message": "會員註冊成功!", "username": username, "role": "member"}),
        201,
    )


# 會員登入 API  /member/id POST
@app.route("/member/login", methods=["POST"])
def member_login():
    # 從前端接收資料(JSON)
    try:
        data = request.get_json()
        if data is None:
            raise ValueError
    except Exception:
        return jsonify({"error": "請傳送JSON格式的資料"}), 400

    # 取得username and password
    username = data.get("username")
    password = data.get("password")

    # 取得username 正規表達式
    if username is not None and not isinstance(username, str):
        return jsonify({"error": "username必須為文字格式"}), 400
    # 取得password 正規表達式
    if password is not None and not isinstance(password, str):
        return jsonify({"error": "password必須為文字格式"}), 400

    # 先查詢帳號存在
    conn = sqlite3.connect("member.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, password, email, role, created_at FROM users WHERE username = ?",
        (username,),
    )
    row = cursor.fetchone()

    if row is None:
        conn.close()
        return jsonify({"error": "帳號密碼錯誤"}), 400

    # 再比對密碼
    # check_password_hash(加密過的密碼, 使用者輸入的密碼)
    if not check_password_hash(row[2], password):
        conn.close()
        return jsonify({"error": "帳號密碼錯誤"}), 400

    # 產生Auth Token
    auth_token = uuid.uuid4().hex

    # 將Auth Token 更新至資料庫
    cursor.execute("UPDATE users SET auth_token = ? WHERE id = ?", (auth_token, row[0]))
    conn.commit()
    conn.close()

    # password : row[2]
    user = {
        "id": row[0],
        "username": row[1],
        "email": row[3],
        "role": row[4],
        "created_at": row[5],
        "auth_token": auth_token,
    }

    return jsonify({"message": "登入成功", "user": user}), 200

# 會員登出 API  /member/logout POST
@app.route("/member/logout", methods=["POST"])
def member_logout():
    #身分驗證
    login_user = check_auth_token()

    if login_user is None:
        return jsonify({"error" : "請先登入會員"}), 401

    conn = sqlite3.connect("member.db")
    cursor = conn.cursor()

    #將目前登入會員的auth_token 設為NULL
    cursor.execute("UPDATE users SET auth_token = NULL WHERE id = ?", (login_user["id"],))
    conn.commit()
    conn.close()
    
    return jsonify({"message" : "登出成功"}), 200


#驗證登入帳態 API / member / checktoken GET

@app.route("/member/checktoken", methods=["GET"])
def member_checktoken():
    #身分驗證
    login_user = check_auth_token

    if login_user is None:
        return jsonify({"error": "登入狀態失效，請重新登入"}),401

    return jsonify(
        {
            "message" : "登出成功",
            "user": login_user
         }
    )

#查詢所有會員API  /member  GET 
@app.route('/member', methods=['GET'])
def member_get_all():
    #身分驗證 確認auth_token 是否合法
    login_id = check_auth_token()

    if login_id is None:
       return jsonify({"error" : "請先登入會員。"}), 401

    conn = sqlite3.connect('member.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, created_at FROM users")
    rows = cursor.fetchall()
    conn.close()

    #將撈取出來的資料 轉成陣列(物件)
    users = []
    for row in rows:
         user = {
              "id" : row[0],
              "username" : row[1],
              "email" : row[2],
              "created_at" : row[3]
         }
         users.append(user)

    return jsonify(
         {
              "message" : "取得所有會員資料成功",
              "members" : users
         }
    ),200


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", debug=True, port=8080)
