from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # baca konfigurasi dari file .env (Twelve-Factor: Config)

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.environ.get("DB_PATH", Path(__file__).resolve().parent / "flashmart.db"))
app = Flask(__name__, static_folder=str(ROOT / "frontend"), static_url_path="")
CORS(app, origins=os.environ.get("CORS_ORIGINS", "*").split(","))

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL, role TEXT DEFAULT 'customer')""")
        con.execute("""CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, description TEXT, price INTEGER NOT NULL,
            sale_price INTEGER, stock INTEGER DEFAULT 0, is_flash_sale INTEGER DEFAULT 0)""")
        con.execute("""CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            total INTEGER NOT NULL, status TEXT DEFAULT 'Menunggu pembayaran',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")
        con.execute("""CREATE TABLE IF NOT EXISTS order_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL, quantity INTEGER NOT NULL, price INTEGER NOT NULL)""")
        count = con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            seed = [
                ("Wireless Headphone", "Headphone nirkabel dengan suara jernih", 399000, 249000, 12, 1),
                ("Smart Watch", "Jam pintar untuk aktivitas harian", 599000, 449000, 8, 1),
                ("Mechanical Keyboard", "Keyboard mechanical untuk produktivitas", 750000, 625000, 15, 1),
                ("Portable Speaker", "Speaker bluetooth ringkas", 299000, None, 20, 0),
                ("USB-C Hub", "Hub USB-C multiport", 189000, None, 30, 0),
            ]
            con.executemany("""INSERT INTO products(name,description,price,sale_price,stock,is_flash_sale)
                VALUES(?,?,?,?,?,?)""", seed)

@app.get("/")
def home():
    return send_from_directory(ROOT / "frontend", "index.html")

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "FlashMart API"})

@app.post("/api/register")
def register():
    data = request.get_json(silent=True) or {}
    name, email, password = data.get("name","").strip(), data.get("email","").strip().lower(), data.get("password","")
    if not name or not email or len(password) < 8:
        return jsonify({"error":"Nama, email, dan password minimal 8 karakter wajib diisi."}), 400
    try:
        with db() as con:
            cur = con.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                              (name,email,generate_password_hash(password)))
            return jsonify({"message":"Registrasi berhasil","user_id":cur.lastrowid}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error":"Email sudah terdaftar."}), 409

@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    with db() as con:
        user = con.execute("SELECT * FROM users WHERE email=?", (data.get("email","").lower(),)).fetchone()
    if not user or not check_password_hash(user["password"], data.get("password","")):
        return jsonify({"error":"Email atau password salah."}), 401
    return jsonify({"message":"Login berhasil","user":{"id":user["id"],"name":user["name"],"email":user["email"],"role":user["role"]}})

@app.get("/api/products")
def products():
    with db() as con:
        rows = con.execute("SELECT * FROM products ORDER BY is_flash_sale DESC, id").fetchall()
    return jsonify([dict(r) for r in rows])

@app.get("/api/dashboard")
def dashboard():
    with db() as con:
        product_count = con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        order_count = con.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        revenue = con.execute("SELECT COALESCE(SUM(total),0) FROM orders WHERE status='Dibayar'").fetchone()[0]
    return jsonify({"total_products":product_count,"active_orders":order_count,"revenue":revenue,"flash_sale":"Aktif"})

@app.post("/api/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    user_id, items = data.get("user_id"), data.get("items", [])
    if not user_id or not items:
        return jsonify({"error":"user_id dan items wajib diisi."}), 400
    try:
        with db() as con:
            total = 0
            normalized = []
            for item in items:
                product = con.execute("SELECT * FROM products WHERE id=?", (item.get("product_id"),)).fetchone()
                qty = int(item.get("quantity", 0))
                if not product or qty < 1 or product["stock"] < qty:
                    return jsonify({"error":"Produk tidak tersedia atau stok tidak cukup."}), 400
                price = product["sale_price"] if product["is_flash_sale"] and product["sale_price"] else product["price"]
                total += price * qty
                normalized.append((product["id"], qty, price))
            cur = con.execute("INSERT INTO orders(user_id,total) VALUES(?,?)", (user_id,total))
            order_id = cur.lastrowid
            for pid, qty, price in normalized:
                con.execute("INSERT INTO order_items(order_id,product_id,quantity,price) VALUES(?,?,?,?)",(order_id,pid,qty,price))
                con.execute("UPDATE products SET stock=stock-? WHERE id=?", (qty,pid))
        return jsonify({"message":"Pesanan berhasil dibuat","order_id":order_id,"total":total}), 201
    except (ValueError, TypeError):
        return jsonify({"error":"Format item pesanan tidak valid."}), 400

@app.get("/api/orders/<int:user_id>")
def user_orders(user_id):
    with db() as con:
        rows = con.execute("SELECT id,total,status,created_at FROM orders WHERE user_id=? ORDER BY id DESC",(user_id,)).fetchall()
    return jsonify([dict(r) for r in rows])

if __name__ == "__main__":
    init_db()
    app.run(host=os.environ.get("HOST", "0.0.0.0"),
            port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("FLASK_DEBUG", "0") == "1")
