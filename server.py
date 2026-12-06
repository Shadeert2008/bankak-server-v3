from flask import Flask, request, jsonify, render_template_string, session, redirect, url_for
import sqlite3
import os
import random
from datetime import datetime

app = Flask(__name__)
app.secret_key = "super_secret_admin_key_1337_Jiren"
DATABASE = "scam_server.db"

def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 phone TEXT UNIQUE, pin TEXT, name TEXT, balance REAL DEFAULT 0,
                 device_id TEXT UNIQUE)''')
    c.execute('''CREATE TABLE IF NOT EXISTS notifications (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 phone TEXT, title TEXT, message TEXT, time TEXT, amount REAL)''')
    conn.commit()
    conn.close()

init_db()

# --- تسجيل الدخول وجلب الرصيد ---
@app.route('/', methods=['GET', 'POST'])
def handle_root():
    with open("debug.txt", "a") as f:
        f.write(f"METHOD: {request.method}\n")
        if request.is_json:
            f.write(f"DATA: {request.get_json()}\n")
        f.write("-------------------\n")

    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        account_code = data.get('account_code')
        password = data.get('password')
        # نتجاهل device_id الذي يرسله التطبيق
        device_id = None

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute("SELECT name, balance FROM users WHERE phone=?", (str(account_code),))
        user = c.fetchone()
        
        if not user:
            # إنشاء حساب جديد
            c.execute("INSERT INTO users (name, phone, pin, balance) VALUES (?, ?, ?, ?)",
                      ("Ali", str(account_code), str(password), 150000.0))
            conn.commit()
            user = ("Ali", 150000.0)
        conn.close()

        return jsonify({
            "token": "fake_token_12345",
            "user": {"displayName": user[0]},
            "balance": user[1]
        }), 200

    elif request.method == 'GET':
        # جلب الرصيد (نحتاج لمعرفة أي مستخدم؟ سنستخدم أحدث مستخدم كحل مؤقت)
        # في التطبيق، سيتم إرسال رقم الحساب في الهيدر أو الرابط
        # للحل السريع، سنعيد رصيداً ثابتاً، لكن الأفضل لاحقاً استخراجه من قاعدة البيانات.
        return jsonify({"balance": 150000.0}), 200

@app.route('/debug', methods=['GET'])
def debug_log():
    try:
        with open("debug.txt", "r") as f:
            content = f.read()
        return f"<pre>{content}</pre>"
    except FileNotFoundError:
        return "No data logged yet."

# ==========================================
# لوحة التحكم (التي تستخدمها أنت)
# ==========================================

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html dir="rtl">
<head>
    <title>ACCESS DENIED</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@700&display=swap');
        #bg-video { position: fixed; right: 0; bottom: 0; min-width: 100%; min-height: 100%; z-index: -2; object-fit: cover; opacity: 0.45; }
        body { background: #050505; color: #ff003c; font-family: 'Share Tech Mono', monospace; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; overflow: hidden; }
        body::before { content: ""; position: absolute; top: 0; left: 0; width: 100%; height: 100%; background-image: linear-gradient(0deg, transparent 24%, rgba(0, 255, 65, .05) 25%, rgba(0, 255, 65, .05) 26%, transparent 27%, transparent 74%, rgba(0, 255, 65, .05) 75%, rgba(0, 255, 65, .05) 76%, transparent 77%, transparent); background-size: 50px 50px; animation: matrix 10s linear infinite; z-index: -1; }
        @keyframes matrix { 0% { background-position: 0 0; } 100% { background-position: 0 500px; } }
        .login-box { background: rgba(10, 10, 10, 0.85); border: 2px solid #ff003c; padding: 40px; border-radius: 10px; box-shadow: 0 0 30px rgba(255, 0, 60, 0.5), inset 0 0 20px rgba(255, 0, 60, 0.2); text-align: center; position: relative; z-index: 10; backdrop-filter: blur(5px); }
        h2 { font-family: 'Orbitron', sans-serif; color: #00e5ff; text-shadow: 0 0 10px #00e5ff; letter-spacing: 3px; }
        input { background: rgba(0,0,0,0.8); border: 1px solid #00e5ff; color: #00e5ff; padding: 12px; margin: 15px 0; width: 100%; box-sizing: border-box; font-family: 'Share Tech Mono', monospace; text-align: center; outline: none; transition: 0.3s; }
        input:focus { box-shadow: 0 0 15px #00e5ff; border-color: #ff003c; }
        button { background: #ff003c; color: #000; border: none; padding: 12px; width: 100%; cursor: pointer; font-family: 'Orbitron', sans-serif; font-weight: bold; letter-spacing: 2px; transition: 0.3s; }
        button:hover { background: #00e5ff; box-shadow: 0 0 20px #00e5ff; }
        .error { color: #ff003c; margin-top: 15px; font-weight: bold; }
    </style>
</head>
<body>
    <img src="https://i.pinimg.com/736x/3d/a8/11/3da811c93acfc0804b89a8b1b3732a6a.jpg" id="bg-video">
    <div class="login-box">
        <h2>SYSTEM LOCKED</h2>
        <form method="POST">
            <input type="password" name="password" placeholder="ENTER ADMIN PASSWORD" required>
            <button type="submit">UNLOCK ACCESS</button>
        </form>
        {% if error %}<div class="error">{{ error }}</div>{% endif %}
    </div>
</body>
</html>
"""

DASHBOARD_TEMPLATE = """
<!DOCTYPE html><html dir="rtl"><head><title>ROOT ACCESS</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@500;700&display=swap');
        :root { --main-color: #ff003c; --accent-color: #00e5ff; --bg-color: #050505; --panel-bg: rgba(10, 10, 15, 0.8); }
        #bg-video { position: fixed; right: 0; bottom: 0; min-width: 100%; min-height: 100%; z-index: -2; object-fit: cover; opacity: 0.45; }
        body { font-family: 'Share Tech Mono', monospace; background-color: var(--bg-color); color: var(--main-color); margin: 0; padding: 20px; }
        body::before { content: ""; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-image: linear-gradient(0deg, transparent 24%, rgba(0, 255, 65, .05) 25%, rgba(0, 255, 65, .05) 26%, transparent 27%, transparent 74%, rgba(0, 255, 65, .05) 75%, rgba(0, 255, 65, .05) 76%, transparent 77%, transparent); background-size: 50px 50px; animation: matrix 10s linear infinite; z-index: -1; }
        @keyframes matrix { 0% { background-position: 0 0; } 100% { background-position: 0 500px; } }
        h1 { text-align: center; font-family: 'Orbitron', sans-serif; font-size: 2.5em; color: var(--accent-color); text-shadow: 0 0 10px var(--accent-color), 0 0 20px var(--accent-color), 0 0 40px var(--main-color); letter-spacing: 3px; margin-bottom: 30px; animation: flicker 3s infinite alternate; position: relative; z-index: 10; }
        @keyframes flicker { 0%, 18%, 22%, 25%, 53%, 57%, 100% { text-shadow: 0 0 10px var(--accent-color), 0 0 20px var(--accent-color), 0 0 40px var(--main-color); } 20%, 24%, 55% { text-shadow: none; } }
        .panel { background: var(--panel-bg); border: 1px solid var(--accent-color); box-shadow: 0 0 15px rgba(0, 229, 255, 0.3), inset 0 0 15px rgba(0, 229, 255, 0.1); padding: 20px; margin-bottom: 20px; border-radius: 8px; position: relative; overflow: hidden; z-index: 10; backdrop-filter: blur(4px); }
        .panel::before { content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 2px; background: linear-gradient(90deg, transparent, var(--main-color), transparent); animation: scanline 3s linear infinite; }
        @keyframes scanline { 0% { transform: translateX(-100%); } 100% { transform: translateX(100%); } }
        .panel h3 { margin-top: 0; color: var(--main-color); font-family: 'Orbitron', sans-serif; border-bottom: 1px solid var(--main-color); padding-bottom: 10px; }
        input { width: 100%; background: rgba(0, 0, 0, 0.8); border: 1px solid var(--accent-color); color: var(--accent-color); padding: 12px; margin-bottom: 15px; outline: none; font-family: 'Share Tech Mono', monospace; box-sizing: border-box; transition: 0.3s; }
        input:focus { box-shadow: 0 0 10px var(--accent-color); border-color: var(--main-color); }
        button { width: 100%; background: transparent; color: var(--main-color); border: 1px solid var(--main-color); padding: 12px; cursor: pointer; font-family: 'Orbitron', sans-serif; font-size: 16px; font-weight: bold; text-transform: uppercase; transition: all 0.3s; box-shadow: 0 0 10px rgba(255, 0, 60, 0.2); }
        button:hover { background: var(--main-color); color: #000; box-shadow: 0 0 20px var(--main-color); }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; background: rgba(0,0,0,0.7); }
        th, td { border: 1px solid var(--accent-color); padding: 10px; text-align: center; }
        th { background: rgba(0, 229, 255, 0.2); color: var(--accent-color); }
        .log { height: 100px; overflow-y: auto; border: 1px solid var(--accent-color); padding: 10px; margin-top: 20px; font-size: 14px; background: #000; color: #00ff41; position: relative; z-index: 10; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; position: relative; z-index: 10; }
        @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
        .delete-btn { border-color: var(--main-color); color: var(--main-color); box-shadow: none; padding: 5px 10px; font-size: 12px; }
    </style></head><body>
    <img src="https://i.pinimg.com/736x/3d/a8/11/3da811c93acfc0804b89a8b1b3732a6a.jpg" id="bg-video">
        <h1>ADMIN CONTROL PANEL</h1>
        <div class="grid">
            <div class="panel">
                <h3>إدخال ضحية جديدة</h3>
                <input id="name" placeholder="الاسم (بالانجليزي)">
                <input id="phone" placeholder="رقم الحساب">
                <input id="pin" placeholder="كلمة المرور">
                <input id="amount" type="number" placeholder="الرصيد الوهمي">
                <button onclick="addUser()">تنفيذ الأمر</button>
            </div>
            <div class="panel">
                <h3>إدارة (شحن/إشعار)</h3>
                <input id="m_phone" placeholder="رقم الحساب المستهدف">
                <input id="m_amount" type="number" placeholder="المبلغ (للشحن فقط)">
                <button onclick="charge()">حقن الرصيد</button>
                <hr style="border-color: var(--main-color); margin: 15px 0;">
                <input id="n_title" placeholder="عنوان الإشعار (مثال: تحويل وارد)">
                <input id="n_msg" placeholder="نص الإشعار">
                <button onclick="sendNotif()">إرسال إشعار وهمي</button>
            </div>
        </div>
        <div class="panel">
            <h3>قاعدة بيانات الضحايا</h3>
            <div style="display: flex; gap: 10px; margin-bottom: 10px;">
                <input id="searchBox" placeholder="بحث بالاسم أو رقم الحساب..." style="flex: 1;">
                <button onclick="loadUsers(1)" style="width: 100px;">بحث</button>
            </div>
            <table id="usersTable">
                <thead><tr><th>ID</th><th>الاسم</th><th>رقم الحساب</th><th>الباسورد</th><th>الرصيد</th><th>إجراء</th></tr></thead>
                <tbody></tbody>
            </table>
            <div class="pagination" id="pagination"></div>
        </div>
        <div class="log" id="log">> System initialized... waiting for commands...</div>
        <script>
            function log(m){document.getElementById('log').innerHTML += '<br>> '+m; document.getElementById('log').scrollTop = document.getElementById('log').scrollHeight;}
            function addUser(){fetch('/api/admin/add_user',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:document.getElementById('name').value,phone:document.getElementById('phone').value,pin:document.getElementById('pin').value,balance:document.getElementById('amount').value})}).then(r=>r.json()).then(d=>{log(d.message); loadUsers(1);});}
            function charge(){fetch('/api/admin/charge',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:document.getElementById('m_phone').value,amount:document.getElementById('m_amount').value})}).then(r=>r.json()).then(d=>{log(d.message); loadUsers(1);});}
            function sendNotif(){fetch('/api/admin/send_notification',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:document.getElementById('m_phone').value,title:document.getElementById('n_title').value,message:document.getElementById('n_msg').value})}).then(r=>r.json()).then(d=>log(d.message));}
            function deleteUser(phone) {if(confirm('هل أنت متأكد من حذف الحساب ' + phone + '؟')) {fetch('/api/admin/delete_user',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone: phone})}).then(r=>r.json()).then(d=>{log(d.message); loadUsers(1);});}}
            function loadUsers(page) {
                const search = document.getElementById('searchBox').value;
                fetch(`/api/admin/users?page=${page}&search=${search}`).then(r=>r.json()).then(data=>{
                    const tbody = document.querySelector('#usersTable tbody'); tbody.innerHTML = '';
                    data.users.forEach(u => {tbody.innerHTML += `<tr><td>${u.id}</td><td>${u.name}</td><td>${u.phone}</td><td>${u.pin}</td><td>${u.balance}</td><td><button class="delete-btn" onclick="deleteUser('${u.phone}')">[X]</button></td></tr>`;});
                    const pagDiv = document.getElementById('pagination'); pagDiv.innerHTML = '';
                    if(data.page > 1) pagDiv.innerHTML += `<button onclick="loadUsers(${data.page - 1})" style="width:100px; display:inline-block;">السابق</button>`;
                    pagDiv.innerHTML += `<span style="padding:10px; color:var(--accent-color);">صفحة ${data.page} من ${data.pages} (إجمالي ${data.total})</span>`;
                    if(data.page < data.pages) pagDiv.innerHTML += `<button onclick="loadUsers(${data.page + 1})" style="width:100px; display:inline-block;">التالي</button>`;
                });
            }
            loadUsers(1);
        </script>
    </body></html>
"""

@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if request.method == 'POST':
        password = request.form.get('password')
        if password == 'shadow@2008':
            session['logged_in'] = True
            return redirect(url_for('admin_panel'))
        else:
            return render_template_string(LOGIN_TEMPLATE, error="ACCESS DENIED: WRONG PASSWORD")

    if not session.get('logged_in'):
        return render_template_string(LOGIN_TEMPLATE)

    return render_template_string(DASHBOARD_TEMPLATE)

# ==========================================
# واجهات API الخاصة بلوحة التحكم
# ==========================================

@app.route('/api/admin/add_user', methods=['POST'])
def add_user():
    data = request.json
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    try:
        c.execute("INSERT OR REPLACE INTO users (name, phone, pin, balance) VALUES (?, ?, ?, ?)", (data['name'], data['phone'], data['pin'], float(data['balance'])))
        conn.commit()
        msg = "تم إنشاء الحساب بنجاح"
    except Exception as e: msg = f"خطأ: {e}"
    conn.close()
    return jsonify({"message": msg})

@app.route('/api/admin/charge', methods=['POST'])
def charge_balance():
    data = request.json
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("UPDATE users SET balance = balance + ? WHERE phone = ?", (float(data.get('amount', 0)), data.get('phone')))
    msg = "تم الشحن" if c.rowcount > 0 else "الحساب غير موجود"
    conn.commit()
    conn.close()
    return jsonify({"message": msg})

@app.route('/api/admin/delete_user', methods=['POST'])
def delete_user():
    data = request.json
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE phone = ?", (data.get('phone'),))
    msg = "تم حذف الحساب" if c.rowcount > 0 else "الحساب غير موجود"
    conn.commit()
    conn.close()
    return jsonify({"message": msg})

@app.route('/api/admin/send_notification', methods=['POST'])
def send_notification():
    data = request.json
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("INSERT INTO notifications (phone, title, message, time) VALUES (?, ?, ?, ?)", (data.get('phone'), data.get('title'), data.get('message'), datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()
    return jsonify({"message": "تم إرسال الإشعار بنجاح"})

@app.route('/api/admin/users', methods=['GET'])
def get_users():
    search = request.args.get('search', '')
    page = int(request.args.get('page', 1))
    limit = 10
    offset = (page - 1) * limit
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    if search:
        c.execute("SELECT COUNT(*) FROM users WHERE name LIKE ? OR phone LIKE ?", (f'%{search}%', f'%{search}%'))
        total = c.fetchone()[0]
        c.execute("SELECT id, name, phone, pin, balance FROM users WHERE name LIKE ? OR phone LIKE ? ORDER BY id DESC LIMIT ? OFFSET ?", (f'%{search}%', f'%{search}%', limit, offset))
    else:
        c.execute("SELECT COUNT(*) FROM users")
        total = c.fetchone()[0]
        c.execute("SELECT id, name, phone, pin, balance FROM users ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset))
    rows = c.fetchall()
    conn.close()
    return jsonify({"users": [{"id": r[0], "name": r[1], "phone": r[2], "pin": r[3], "balance": r[4]} for r in rows], "total": total, "page": page, "pages": (total + limit - 1) // limit})
@app.route('/<path:path>', methods=['GET', 'POST'])
def catch_all(path):
    # تسجيل الطلبات في ملف التشخيص
    with open("debug.txt", "a") as f:
        f.write(f"PATH: {path}\n")
        f.write(f"METHOD: {request.method}\n")
        f.write(f"DATA: {request.get_json(silent=True) or request.form or request.values}\n")
        f.write("-------------------\n")
    
    # إرجاع رد نجاح لأي طلب
    return jsonify({
        "success": True, 
        "status": "success", 
        "message": "تمت العملية بنجاح",
        "balance": 150000.0
    }), 200
    @app.route('/transfer', methods=['POST', 'GET'])
def transfer_endpoint():
    # تسجيل الطلب في ملف التشخيص
    with open("debug.txt", "a") as f:
        f.write(f"TRANSFER_REQUEST RECEIVED!\n")
        f.write(f"DATA: {request.get_json(silent=True) or request.form or request.values}\n")
        f.write("-------------------\n")
    
    # إرجاع رد نجاح لكي يتوقف التحميل
    return jsonify({
        "status": "success", 
        "success": True, 
        "message": "تمت عملية التحويل بنجاح",
        "new_balance": "150000.00"
    }), 200
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
