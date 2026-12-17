import os
import uuid
from datetime import date
from functools import wraps

from flask import Flask, render_template, request, redirect, session, url_for, flash
from werkzeug.utils import secure_filename
from db import get_connection

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
FRONTEND_DIR = os.path.join(PROJECT_DIR, "frontend")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__, template_folder=FRONTEND_DIR)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-ecoshare-demo-key")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}

def db():
    return get_connection()

def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user_id"):
                return redirect(url_for("home"))
            if role and session.get("role") != role:
                flash("You are not allowed to open that page.")
                return redirect(url_for("home"))
            return view(*args, **kwargs)
        return wrapped
    return decorator

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def home():
    if session.get("role") == "owner":
        return redirect(url_for("owner_dashboard"))
    if session.get("role") == "renter":
        return redirect(url_for("renter_dashboard"))
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("name", "").strip()
    password = request.form.get("password", "")
    if not name or not password:
        flash("Enter your name and password.")
        return redirect(url_for("home"))
    conn = db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT user_id, name, password, role FROM users WHERE name=%s", (name,))
        user = cur.fetchone()
        # Demo project uses plain-text seeded passwords. Replace with password hashing before deployment.
        if user and user["password"] == password:
            session.clear()
            session.update(user_id=user["user_id"], name=user["name"], role=user["role"])
            return redirect(url_for("owner_dashboard" if user["role"] == "owner" else "renter_dashboard"))
        flash("Invalid name or password.")
        return redirect(url_for("home"))
    finally:
        cur.close()
        conn.close()

@app.route("/owner-dashboard")
@login_required("owner")
def owner_dashboard():
    return render_template("owner_dashboard.html", name=session["name"])

@app.route("/renter-dashboard")
@login_required("renter")
def renter_dashboard():
    return render_template("renter_dashboard.html", name=session["name"])

@app.route("/upload-item", methods=["GET", "POST"])
@login_required("owner")
def upload_item():
    if request.method == "GET":
        return render_template("upload_item.html")
    name = request.form.get("item_name", "").strip()
    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()
    price = request.form.get("price_per_day", "").strip()
    image = request.files.get("item_image")
    if not all([name, category, description, price, image, image.filename]):
        flash("Please complete all fields and select an image.")
        return redirect(url_for("upload_item"))
    try:
        price = float(price)
        if price <= 0: raise ValueError
    except ValueError:
        flash("Enter a valid daily rental price.")
        return redirect(url_for("upload_item"))
    if not allowed_file(image.filename):
        flash("Only JPG, JPEG, PNG and WEBP images are allowed.")
        return redirect(url_for("upload_item"))
    ext = secure_filename(image.filename).rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(UPLOAD_FOLDER, filename)
    image.save(path)
    conn = db()
    cur = conn.cursor()
    try:
        cur.execute("""INSERT INTO items
            (owner_id, item_name, category, description, image, price_per_day, status)
            VALUES (%s,%s,%s,%s,%s,%s,'Available')""",
            (session["user_id"], name, category, description, filename, price))
        conn.commit()
        flash("Item uploaded successfully.")
        return redirect(url_for("my_items"))
    except Exception:
        conn.rollback()
        if os.path.exists(path): os.remove(path)
        raise
    finally:
        cur.close()
        conn.close()

@app.route("/my-items")
@login_required("owner")
def my_items():
    conn = db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM items WHERE owner_id=%s ORDER BY item_id DESC", (session["user_id"],))
        return render_template("my_items.html", items=cur.fetchall())
    finally:
        cur.close()
        conn.close()

@app.route("/browse-items")
@login_required("renter")
def browse_items():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    sql = """SELECT i.*, u.name AS owner_name FROM items i
             JOIN users u ON i.owner_id=u.user_id WHERE i.status='Available'"""
    params = []
    if search:
        sql += " AND (i.item_name LIKE %s OR i.description LIKE %s)"
        params += [f"%{search}%", f"%{search}%"]
    if category:
        sql += " AND i.category=%s"
        params.append(category)
    sql += " ORDER BY i.item_id DESC"
    conn = db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, tuple(params))
        return render_template("browes_items.html", items=cur.fetchall(), search=search, category=category)
    finally:
        cur.close()
        conn.close()

@app.route("/item-details/<int:item_id>")
@login_required("renter")
def item_details(item_id):
    conn = db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("""SELECT i.*, u.name AS owner_name, u.email AS owner_email
                       FROM items i JOIN users u ON i.owner_id=u.user_id
                       WHERE i.item_id=%s AND i.status='Available'""", (item_id,))
        item = cur.fetchone()
        if not item: return "Item not found or unavailable.", 404
        session["selected_item_id"] = item_id
        return render_template("items_details.html", item=item)
    finally:
        cur.close()
        conn.close()

@app.route("/rental-details")
@login_required("renter")
def rental_details():
    if not session.get("selected_item_id"):
        return redirect(url_for("browse_items"))
    return render_template("rental_details.html", today=date.today().isoformat())

@app.route("/rent", methods=["POST"])
@login_required("renter")
def rent_item():
    item_id = session.get("selected_item_id")
    if not item_id: return redirect(url_for("browse_items"))
    start = request.form.get("from_date", "")
    end = request.form.get("to_date", "")
    if not start or not end or end < start:
        flash("Please select valid rental dates.")
        return redirect(url_for("rental_details"))
    conn = db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT owner_id, status FROM items WHERE item_id=%s", (item_id,))
        item = cur.fetchone()
        if not item or item["status"] != "Available":
            flash("This item is not available.")
            return redirect(url_for("browse_items"))
        if item["owner_id"] == session["user_id"]:
            flash("You cannot rent your own item.")
            return redirect(url_for("browse_items"))
        cur.execute("""INSERT INTO rentals (item_id,renter_id,from_date,to_date,status)
                       VALUES (%s,%s,%s,%s,'Pending')""",
                    (item_id, session["user_id"], start, end))
        conn.commit()
        session.pop("selected_item_id", None)
        flash("Rental request submitted successfully.")
        return redirect(url_for("renter_dashboard"))
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.errorhandler(413)
def file_too_large(error):
    return "Image is too large. Maximum file size is 5 MB.", 413

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
