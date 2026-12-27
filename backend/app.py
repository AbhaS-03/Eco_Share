# # 

# import os
# import uuid
# from datetime import date, datetime
# from functools import wraps

# from flask import (
#     Flask, render_template, request,
#     redirect, session, url_for, flash
# )

# from werkzeug.utils import secure_filename
# from db import get_connection


# # --------------------------------------------------
# # PROJECT CONFIGURATION
# # --------------------------------------------------

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# PROJECT_DIR = os.path.dirname(BASE_DIR)

# FRONTEND_DIR = os.path.join(PROJECT_DIR, "frontend")
# UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# app = Flask(__name__, template_folder=FRONTEND_DIR)

# app.secret_key = os.environ.get(
#     "SECRET_KEY",
#     "change-this-ecoshare-demo-key"
# )

# app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
# app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


# # --------------------------------------------------
# # DATABASE CONNECTION
# # --------------------------------------------------

# def db():
#     return get_connection()


# # --------------------------------------------------
# # LOGIN REQUIRED DECORATOR
# # --------------------------------------------------

# def login_required(role=None):

#     def decorator(view):

#         @wraps(view)
#         def wrapped(*args, **kwargs):

#             if not session.get("user_id"):
#                 return redirect(url_for("home"))

#             if role and session.get("role") != role:
#                 flash("You are not allowed to open that page.")
#                 return redirect(url_for("home"))

#             return view(*args, **kwargs)

#         return wrapped

#     return decorator


# # --------------------------------------------------
# # CHECK IMAGE EXTENSION
# # --------------------------------------------------

# def allowed_file(filename):

#     return (
#         "." in filename
#         and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
#     )


# # --------------------------------------------------
# # HOME PAGE
# # --------------------------------------------------

# @app.route("/")
# def home():

#     if session.get("role") == "owner":
#         return redirect(url_for("owner_dashboard"))

#     if session.get("role") == "renter":
#         return redirect(url_for("renter_dashboard"))

#     return render_template("login.html")


# # --------------------------------------------------
# # LOGIN
# # --------------------------------------------------

# @app.route("/login", methods=["POST"])
# def login():

#     name = request.form.get("name", "").strip()
#     password = request.form.get("password", "")

#     if not name or not password:
#         flash("Enter your name and password.")
#         return redirect(url_for("home"))

#     conn = db()
#     cur = conn.cursor(dictionary=True)

#     try:

#         cur.execute(
#             """
#             SELECT user_id, name, password, role
#             FROM users
#             WHERE name = %s
#             """,
#             (name,)
#         )

#         user = cur.fetchone()

#         # Demo project uses plain-text passwords.
#         # Use password hashing before real deployment.

#         if user and user["password"] == password:

#             session.clear()

#             session.update({
#                 "user_id": user["user_id"],
#                 "name": user["name"],
#                 "role": user["role"]
#             })

#             if user["role"] == "owner":
#                 return redirect(url_for("owner_dashboard"))

#             return redirect(url_for("renter_dashboard"))

#         flash("Invalid name or password.")
#         return redirect(url_for("home"))

#     finally:
#         cur.close()
#         conn.close()


# # --------------------------------------------------
# # OWNER DASHBOARD
# # --------------------------------------------------

# @app.route("/owner-dashboard")
# @login_required("owner")
# def owner_dashboard():

#     conn = db()
#     cur = conn.cursor(dictionary=True)

#     try:

#         cur.execute(
#             """
#             SELECT COUNT(*) AS pending_count
#             FROM rentals r
#             JOIN items i ON r.item_id = i.item_id
#             WHERE i.owner_id = %s
#             AND r.status = 'Pending'
#             """,
#             (session["user_id"],)
#         )

#         pending_count = cur.fetchone()["pending_count"]

#         return render_template(
#             "owner_dashboard.html",
#             name=session["name"],
#             pending_count=pending_count
#         )

#     finally:
#         cur.close()
#         conn.close()


# # --------------------------------------------------
# # OWNER RENTAL REQUESTS
# # ONLY ONE DEFINITION OF THIS ROUTE
# # --------------------------------------------------

# @app.route("/owner-rental-requests")
# @login_required("owner")
# def owner_rental_requests():

#     conn = db()
#     cur = conn.cursor(dictionary=True)

#     try:

#         cur.execute(
#             """
#             SELECT
#                 r.rental_id,
#                 r.item_id,
#                 i.item_name,
#                 i.category,
#                 i.price_per_day,

#                 r.from_date,
#                 r.to_date,
#                 r.total_days,
#                 r.total_price,
#                 r.status,

#                 u.name AS renter_name,
#                 u.email AS renter_email

#             FROM rentals r

#             INNER JOIN items i
#                 ON r.item_id = i.item_id

#             INNER JOIN users u
#                 ON r.renter_id = u.user_id

#             WHERE i.owner_id = %s

#             ORDER BY r.rental_id DESC
#             """,
#             (session["user_id"],)
#         )

#         rentals = cur.fetchall()

#         return render_template(
#             "owner_rental_requests.html",
#             rentals=rentals
#         )

#     finally:
#         cur.close()
#         conn.close()


# # --------------------------------------------------
# # ACCEPT OR REJECT RENTAL REQUEST
# # --------------------------------------------------

# @app.route(
#     "/owner-rental-requests/<int:rental_id>/<action>",
#     methods=["POST"]
# )
# @login_required("owner")
# def update_rental_request(rental_id, action):

#     if action not in ("accept", "reject"):
#         return "Invalid action", 400

#     new_status = (
#         "Accepted" if action == "accept" else "Rejected"
#     )

#     conn = db()
#     cur = conn.cursor()

#     try:

#         cur.execute(
#             """
#             UPDATE rentals r
#             JOIN items i ON r.item_id = i.item_id

#             SET r.status = %s

#             WHERE r.rental_id = %s
#             AND i.owner_id = %s
#             AND r.status = 'Pending'
#             """,
#             (
#                 new_status,
#                 rental_id,
#                 session["user_id"]
#             )
#         )

#         conn.commit()

#         if cur.rowcount:
#             flash("Rental request " + new_status.lower() + ".")
#         else:
#             flash("Request could not be updated.")

#         return redirect(url_for("owner_rental_requests"))

#     except Exception:
#         conn.rollback()
#         raise

#     finally:
#         cur.close()
#         conn.close()


# # --------------------------------------------------
# # RENTER DASHBOARD
# # --------------------------------------------------

# # @app.route("/renter-dashboard")
# # @login_required("renter")
# # def renter_dashboard():

# #     return render_template(
# #         "renter_dashboard.html",
# #         name=session["name"]
# #     )
# @app.route("/renter-dashboard")
# @login_required(role="renter")
# def renter_dashboard():

#     conn = db()
#     cursor = conn.cursor(dictionary=True)

#     renter_id = session["user_id"]

#     # Get all bookings made by this renter
#     cursor.execute("""
#         SELECT
#             r.rental_id,
#             r.item_id,
#             i.item_name,
#             i.category,
#             i.description,
#             i.image,
#             i.price_per_day,
#             r.from_date,
#             r.to_date,
#             r.total_days,
#             r.total_price,
#             r.status
#         FROM rentals r
#         JOIN items i ON r.item_id = i.item_id
#         WHERE r.renter_id = %s
#         ORDER BY r.rental_id DESC
#     """, (renter_id,))

#     bookings = cursor.fetchall()

#     cursor.close()
#     conn.close()

#     return render_template(
#         "renter_dashboard.html",
#         name=session["name"],
#         bookings=bookings
#     )

# # --------------------------------------------------
# # UPLOAD ITEM
# # --------------------------------------------------

# @app.route("/upload-item", methods=["GET", "POST"])
# @login_required("owner")
# def upload_item():

#     if request.method == "GET":
#         return render_template("upload_item.html")

#     name = request.form.get("item_name", "").strip()
#     category = request.form.get("category", "").strip()
#     description = request.form.get("description", "").strip()
#     price = request.form.get("price_per_day", "").strip()

#     image = request.files.get("item_image")

#     if not all([name, category, description, price, image, image.filename]):
#         flash("Please complete all fields and select an image.")
#         return redirect(url_for("upload_item"))

#     try:

#         price = float(price)

#         if price <= 0:
#             raise ValueError

#     except ValueError:

#         flash("Enter a valid daily rental price.")
#         return redirect(url_for("upload_item"))

#     if not allowed_file(image.filename):

#         flash("Only JPG, JPEG, PNG and WEBP images are allowed.")
#         return redirect(url_for("upload_item"))

#     ext = secure_filename(image.filename).rsplit(".", 1)[1].lower()

#     filename = f"{uuid.uuid4().hex}.{ext}"

#     path = os.path.join(UPLOAD_FOLDER, filename)

#     image.save(path)

#     conn = db()
#     cur = conn.cursor()

#     try:

#         cur.execute(
#             """
#             INSERT INTO items
#             (
#                 owner_id,
#                 item_name,
#                 category,
#                 description,
#                 image,
#                 price_per_day,
#                 status
#             )
#             VALUES (%s, %s, %s, %s, %s, %s, 'Available')
#             """,
#             (
#                 session["user_id"],
#                 name,
#                 category,
#                 description,
#                 filename,
#                 price
#             )
#         )

#         conn.commit()

#         flash("Item uploaded successfully.")

#         return redirect(url_for("my_items"))

#     except Exception:

#         conn.rollback()

#         if os.path.exists(path):
#             os.remove(path)

#         raise

#     finally:
#         cur.close()
#         conn.close()


# # --------------------------------------------------
# # OWNER MY ITEMS
# # --------------------------------------------------

# @app.route("/my-items")
# @login_required("owner")
# def my_items():

#     conn = db()
#     cur = conn.cursor(dictionary=True)

#     try:

#         cur.execute(
#             """
#             SELECT *
#             FROM items
#             WHERE owner_id = %s
#             ORDER BY item_id DESC
#             """,
#             (session["user_id"],)
#         )

#         items = cur.fetchall()

#         return render_template(
#             "my_items.html",
#             items=items
#         )

#     finally:
#         cur.close()
#         conn.close()


# # --------------------------------------------------
# # RENTER BROWSE ITEMS
# # --------------------------------------------------

# @app.route("/browse-items")
# @login_required("renter")
# def browse_items():

#     search = request.args.get("search", "").strip()
#     category = request.args.get("category", "").strip()

#     sql = """
#         SELECT
#             i.*,
#             u.name AS owner_name

#         FROM items i

#         JOIN users u
#             ON i.owner_id = u.user_id

#         WHERE i.status = 'Available'
#     """

#     params = []

#     if search:

#         sql += """
#             AND (
#                 i.item_name LIKE %s
#                 OR i.description LIKE %s
#             )
#         """

#         params.extend([
#             f"%{search}%",
#             f"%{search}%"
#         ])

#     if category:

#         sql += " AND i.category = %s"
#         params.append(category)

#     sql += " ORDER BY i.item_id DESC"

#     conn = db()
#     cur = conn.cursor(dictionary=True)

#     try:

#         cur.execute(sql, tuple(params))

#         items = cur.fetchall()

#         return render_template(
#             "browes_items.html",
#             items=items,
#             search=search,
#             category=category
#         )

#     finally:
#         cur.close()
#         conn.close()


# # --------------------------------------------------
# # ITEM DETAILS
# # --------------------------------------------------

# @app.route("/item-details/<int:item_id>")
# @login_required("renter")
# def item_details(item_id):

#     conn = db()
#     cur = conn.cursor(dictionary=True)

#     try:

#         cur.execute(
#             """
#             SELECT
#                 i.*,
#                 u.name AS owner_name,
#                 u.email AS owner_email

#             FROM items i

#             JOIN users u
#                 ON i.owner_id = u.user_id

#             WHERE i.item_id = %s
#             AND i.status = 'Available'
#             """,
#             (item_id,)
#         )

#         item = cur.fetchone()

#         if not item:
#             return "Item not found or unavailable.", 404

#         session["selected_item_id"] = item_id

#         return render_template(
#             "items_details.html",
#             item=item
#         )

#     finally:
#         cur.close()
#         conn.close()


# # --------------------------------------------------
# # RENTAL DETAILS PAGE
# # --------------------------------------------------

# @app.route("/rental-details")
# @login_required("renter")
# def rental_details():

#     if not session.get("selected_item_id"):
#         return redirect(url_for("browse_items"))

#     return render_template(
#         "rental_details.html",
#         today=date.today().isoformat()
#     )


# # --------------------------------------------------
# # RENT ITEM
# # CALCULATE DAYS AND TOTAL PRICE
# # --------------------------------------------------

# @app.route("/rent", methods=["POST"])
# @login_required("renter")
# def rent_item():

#     item_id = session.get("selected_item_id")

#     if not item_id:
#         flash("Please select an item first.")
#         return redirect(url_for("browse_items"))

#     start = request.form.get("from_date", "")
#     end = request.form.get("to_date", "")

#     # Validate rental dates

#     try:

#         start_date = datetime.strptime(
#             start, "%Y-%m-%d"
#         ).date()

#         end_date = datetime.strptime(
#             end, "%Y-%m-%d"
#         ).date()

#         if start_date < date.today() or end_date < start_date:
#             raise ValueError

#     except (ValueError, TypeError):

#         flash("Please select valid rental dates.")
#         return redirect(url_for("rental_details"))

#     # Calculate rental days (inclusive)

#     total_days = (end_date - start_date).days + 1

#     conn = db()
#     cur = conn.cursor(dictionary=True)

#     try:

#         # Get item information

#         cur.execute(
#             """
#             SELECT
#                 owner_id,
#                 status,
#                 price_per_day,
#                 item_name

#             FROM items

#             WHERE item_id = %s
#             """,
#             (item_id,)
#         )

#         item = cur.fetchone()

#         if not item or item["status"] != "Available":

#             flash("This item is not available.")
#             return redirect(url_for("browse_items"))

#         if item["owner_id"] == session["user_id"]:

#             flash("You cannot rent your own item.")
#             return redirect(url_for("browse_items"))

#         # Calculate total amount

#         total_price = round(
#             total_days * float(item["price_per_day"]),
#             2
#         )

#         # Insert rental request

#         cur.execute(
#             """
#             INSERT INTO rentals
#             (
#                 item_id,
#                 renter_id,
#                 from_date,
#                 to_date,
#                 total_days,
#                 total_price,
#                 status
#             )

#             VALUES (%s, %s, %s, %s, %s, %s, 'Pending')
#             """,
#             (
#                 item_id,
#                 session["user_id"],
#                 start_date,
#                 end_date,
#                 total_days,
#                 total_price
#             )
#         )

#         conn.commit()

#         session.pop("selected_item_id", None)

#         flash("Rental request submitted successfully.")

#         return redirect(url_for("renter_dashboard"))

#     except Exception:

#         conn.rollback()
#         raise

#     finally:
#         cur.close()
#         conn.close()


# # --------------------------------------------------
# # LOGOUT
# # --------------------------------------------------

# @app.route("/logout")
# def logout():

#     session.clear()

#     return redirect(url_for("home"))


# # --------------------------------------------------
# # IMAGE SIZE ERROR
# # --------------------------------------------------

# @app.errorhandler(413)
# def file_too_large(error):

#     return "Image is too large. Maximum file size is 5 MB.", 413


# # --------------------------------------------------
# # RUN FLASK APPLICATION
# # --------------------------------------------------

# if __name__ == "__main__":

#     app.run(
#         host="127.0.0.1",
#         # port=5000,
#         debug=True
#     )

# 

import os
import uuid
from datetime import date, datetime
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, session, url_for, flash
)

from werkzeug.utils import secure_filename
from db import get_connection


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

FRONTEND_DIR = os.path.join(PROJECT_DIR, "frontend")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__, template_folder=FRONTEND_DIR)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "change-this-ecoshare-demo-key"
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def db():
    return get_connection()


# --------------------------------------------------
# LOGIN REQUIRED DECORATOR
# --------------------------------------------------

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


# --------------------------------------------------
# CHECK IMAGE EXTENSION
# --------------------------------------------------

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():

    if session.get("role") == "owner":
        return redirect(url_for("owner_dashboard"))

    if session.get("role") == "renter":
        return redirect(url_for("renter_dashboard"))

    return render_template("login.html")


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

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

        cur.execute(
            """
            SELECT user_id, name, password, role
            FROM users
            WHERE name = %s
            """,
            (name,)
        )

        user = cur.fetchone()

        # Demo project uses plain-text passwords.
        # Use password hashing before real deployment.

        if user and user["password"] == password:

            session.clear()

            session.update({
                "user_id": user["user_id"],
                "name": user["name"],
                "role": user["role"]
            })

            if user["role"] == "owner":
                return redirect(url_for("owner_dashboard"))

            return redirect(url_for("renter_dashboard"))

        flash("Invalid name or password.")
        return redirect(url_for("home"))

    finally:
        cur.close()
        conn.close()


# --------------------------------------------------
# OWNER DASHBOARD
# --------------------------------------------------

@app.route("/owner-dashboard")
@login_required("owner")
def owner_dashboard():

    conn = db()
    cur = conn.cursor(dictionary=True)

    try:

        cur.execute(
            """
            SELECT COUNT(*) AS pending_count
            FROM rentals r
            JOIN items i ON r.item_id = i.item_id
            WHERE i.owner_id = %s
            AND r.status = 'Pending'
            """,
            (session["user_id"],)
        )

        pending_count = cur.fetchone()["pending_count"]

        return render_template(
            "owner_dashboard.html",
            name=session["name"],
            pending_count=pending_count
        )

    finally:
        cur.close()
        conn.close()


# --------------------------------------------------
# OWNER RENTAL REQUESTS
# ONLY ONE DEFINITION OF THIS ROUTE
# --------------------------------------------------

@app.route("/owner-rental-requests")
@login_required("owner")
def owner_rental_requests():

    conn = db()
    cur = conn.cursor(dictionary=True)

    try:

        cur.execute(
            """
            SELECT
                r.rental_id,
                r.item_id,
                i.item_name,
                i.category,
                i.price_per_day,

                r.from_date,
                r.to_date,
                r.total_days,
                r.total_price,
                r.status,

                u.name AS renter_name,
                u.email AS renter_email

            FROM rentals r

            INNER JOIN items i
                ON r.item_id = i.item_id

            INNER JOIN users u
                ON r.renter_id = u.user_id

            WHERE i.owner_id = %s

            ORDER BY r.rental_id DESC
            """,
            (session["user_id"],)
        )

        rentals = cur.fetchall()

        return render_template(
            "owner_rental_requests.html",
            rentals=rentals
        )

    finally:
        cur.close()
        conn.close()


# --------------------------------------------------
# ACCEPT OR REJECT RENTAL REQUEST
# --------------------------------------------------

@app.route(
    "/owner-rental-requests/<int:rental_id>/<action>",
    methods=["POST"]
)
@login_required("owner")
def update_rental_request(rental_id, action):

    if action not in ("accept", "reject"):
        return "Invalid action", 400

    new_status = (
        "Accepted" if action == "accept" else "Rejected"
    )

    conn = db()
    cur = conn.cursor()

    try:

        cur.execute(
            """
            UPDATE rentals r
            JOIN items i ON r.item_id = i.item_id

            SET r.status = %s

            WHERE r.rental_id = %s
            AND i.owner_id = %s
            AND r.status = 'Pending'
            """,
            (
                new_status,
                rental_id,
                session["user_id"]
            )
        )

        conn.commit()

        if cur.rowcount:
            flash("Rental request " + new_status.lower() + ".")
        else:
            flash("Request could not be updated.")

        return redirect(url_for("owner_rental_requests"))

    except Exception:
        conn.rollback()
        raise

    finally:
        cur.close()
        conn.close()


# --------------------------------------------------
# RENTER DASHBOARD
# --------------------------------------------------

# @app.route("/renter-dashboard")
# @login_required("renter")
# def renter_dashboard():

#     return render_template(
#         "renter_dashboard.html",
#         name=session["name"]
#     )
@app.route("/renter-dashboard")
@login_required(role="renter")
def renter_dashboard():

    conn = db()
    cursor = conn.cursor(dictionary=True)

    renter_id = session["user_id"]

    # Get all bookings made by this renter
    cursor.execute("""
        SELECT
            r.rental_id,
            r.item_id,
            i.item_name,
            i.category,
            i.description,
            i.image,
            i.price_per_day,
            r.from_date,
            r.to_date,
            r.total_days,
            r.total_price,
            r.status
        FROM rentals r
        JOIN items i ON r.item_id = i.item_id
        WHERE r.renter_id = %s
        ORDER BY r.rental_id DESC
    """, (renter_id,))

    bookings = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "renter_dashboard.html",
        name=session["name"],
        bookings=bookings
    )

# --------------------------------------------------
# UPLOAD ITEM
# --------------------------------------------------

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

        if price <= 0:
            raise ValueError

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

        cur.execute(
            """
            INSERT INTO items
            (
                owner_id,
                item_name,
                category,
                description,
                image,
                price_per_day,
                status
            )
            VALUES (%s, %s, %s, %s, %s, %s, 'Available')
            """,
            (
                session["user_id"],
                name,
                category,
                description,
                filename,
                price
            )
        )

        conn.commit()

        flash("Item uploaded successfully.")

        return redirect(url_for("my_items"))

    except Exception:

        conn.rollback()

        if os.path.exists(path):
            os.remove(path)

        raise

    finally:
        cur.close()
        conn.close()


# --------------------------------------------------
# OWNER MY ITEMS
# --------------------------------------------------

@app.route("/my-items")
@login_required("owner")
def my_items():

    conn = db()
    cur = conn.cursor(dictionary=True)

    try:

        cur.execute(
            """
            SELECT *
            FROM items
            WHERE owner_id = %s
            ORDER BY item_id DESC
            """,
            (session["user_id"],)
        )

        items = cur.fetchall()

        return render_template(
            "my_items.html",
            items=items
        )

    finally:
        cur.close()
        conn.close()


# --------------------------------------------------
# RENTER BROWSE ITEMS
# --------------------------------------------------

@app.route("/browse-items")
@login_required("renter")
def browse_items():

    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()

    sql = """
        SELECT
            i.*,
            u.name AS owner_name

        FROM items i

        JOIN users u
            ON i.owner_id = u.user_id

        WHERE i.status = 'Available'
    """

    params = []

    if search:

        sql += """
            AND (
                i.item_name LIKE %s
                OR i.description LIKE %s
            )
        """

        params.extend([
            f"%{search}%",
            f"%{search}%"
        ])

    if category:

        sql += " AND i.category = %s"
        params.append(category)

    sql += " ORDER BY i.item_id DESC"

    conn = db()
    cur = conn.cursor(dictionary=True)

    try:

        cur.execute(sql, tuple(params))

        items = cur.fetchall()

        return render_template(
            "browes_items.html",
            items=items,
            search=search,
            category=category
        )

    finally:
        cur.close()
        conn.close()


# --------------------------------------------------
# ITEM DETAILS
# --------------------------------------------------

@app.route("/item-details/<int:item_id>")
@login_required("renter")
def item_details(item_id):

    conn = db()
    cur = conn.cursor(dictionary=True)

    try:

        cur.execute(
            """
            SELECT
                i.*,
                u.name AS owner_name,
                u.email AS owner_email

            FROM items i

            JOIN users u
                ON i.owner_id = u.user_id

            WHERE i.item_id = %s
            AND i.status = 'Available'
            """,
            (item_id,)
        )

        item = cur.fetchone()

        if not item:
            return "Item not found or unavailable.", 404

        session["selected_item_id"] = item_id

        return render_template(
            "items_details.html",
            item=item
        )

    finally:
        cur.close()
        conn.close()


# --------------------------------------------------
# RENTAL DETAILS PAGE
# --------------------------------------------------

@app.route("/rental-details")
@login_required("renter")
def rental_details():

    if not session.get("selected_item_id"):
        return redirect(url_for("browse_items"))

    return render_template(
        "rental_details.html",
        today=date.today().isoformat()
    )


# --------------------------------------------------
# RENT ITEM
# CALCULATE DAYS AND TOTAL PRICE
# --------------------------------------------------

@app.route("/rent", methods=["POST"])
@login_required("renter")
def rent_item():

    item_id = session.get("selected_item_id")

    if not item_id:
        flash("Please select an item first.")
        return redirect(url_for("browse_items"))

    start = request.form.get("from_date", "")
    end = request.form.get("to_date", "")

    # Validate rental dates

    try:

        start_date = datetime.strptime(
            start, "%Y-%m-%d"
        ).date()

        end_date = datetime.strptime(
            end, "%Y-%m-%d"
        ).date()

        if start_date < date.today() or end_date < start_date:
            raise ValueError

    except (ValueError, TypeError):

        flash("Please select valid rental dates.")
        return redirect(url_for("rental_details"))

    # Calculate rental days (inclusive)

    total_days = (end_date - start_date).days + 1

    conn = db()
    cur = conn.cursor(dictionary=True)

    try:

        # Get item information

        cur.execute(
            """
            SELECT
                owner_id,
                status,
                price_per_day,
                item_name

            FROM items

            WHERE item_id = %s
            """,
            (item_id,)
        )

        item = cur.fetchone()

        if not item or item["status"] != "Available":

            flash("This item is not available.")
            return redirect(url_for("browse_items"))

        if item["owner_id"] == session["user_id"]:

            flash("You cannot rent your own item.")
            return redirect(url_for("browse_items"))

        # Calculate total amount

        total_price = round(
            total_days * float(item["price_per_day"]),
            2
        )

        # Insert rental request

        cur.execute(
            """
            INSERT INTO rentals
            (
                item_id,
                renter_id,
                from_date,
                to_date,
                total_days,
                total_price,
                status
            )

            VALUES (%s, %s, %s, %s, %s, %s, 'Pending')
            """,
            (
                item_id,
                session["user_id"],
                start_date,
                end_date,
                total_days,
                total_price
            )
        )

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


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


# --------------------------------------------------
# IMAGE SIZE ERROR
# --------------------------------------------------

@app.errorhandler(413)
def file_too_large(error):

    return "Image is too large. Maximum file size is 5 MB.", 413



# --------------------------------------------------
# RENTAL LIFECYCLE WORKFLOW
# Additive routes for delivery, return, inspection and damage payment.
# These routes use the existing users/items/rentals tables and the
# new rental_lifecycle table created by the SQL migration.
# --------------------------------------------------

from decimal import Decimal, InvalidOperation


def _get_lifecycle_rental(rental_id):
    """Fetch one rental with owner/renter details and create its lifecycle row."""
    conn = db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            """
            SELECT
                r.rental_id, r.item_id, r.renter_id, r.status,
                r.from_date, r.to_date, r.total_days, r.total_price,
                i.item_name, i.owner_id,
                owner.name AS owner_name,
                renter.name AS renter_name
            FROM rentals r
            JOIN items i ON i.item_id = r.item_id
            JOIN users owner ON owner.user_id = i.owner_id
            JOIN users renter ON renter.user_id = r.renter_id
            WHERE r.rental_id = %s
            """,
            (rental_id,)
        )
        rental = cur.fetchone()
        if not rental:
            return None

        cur.execute(
            """
            INSERT IGNORE INTO rental_lifecycle (rental_id)
            VALUES (%s)
            """,
            (rental_id,)
        )
        conn.commit()

        cur.execute(
            "SELECT * FROM rental_lifecycle WHERE rental_id = %s",
            (rental_id,)
        )
        rental["lifecycle"] = cur.fetchone()
        return rental
    finally:
        cur.close()
        conn.close()


def _lifecycle_page(rental_id, role, template):
    rental = _get_lifecycle_rental(rental_id)
    if not rental:
        flash("Rental record not found.")
        return redirect(url_for("owner_rental_requests" if role == "owner" else "renter_dashboard"))

    if role == "owner" and rental["owner_id"] != session.get("user_id"):
        flash("You are not allowed to access this rental.")
        return redirect(url_for("owner_rental_requests"))

    if role == "renter" and rental["renter_id"] != session.get("user_id"):
        flash("You are not allowed to access this rental.")
        return redirect(url_for("renter_dashboard"))

    return render_template(
        template,
        rental=rental,
        lifecycle=rental["lifecycle"],
        product_name=rental["item_name"],
        renter_name=rental["renter_name"],
        owner_name=rental["owner_name"]
    )


# Base dashboard links currently point to these endpoint names without a rental ID.
# They lead to the relevant booking/request list; the selected-rental URLs are below.
@app.route("/owner-delivery")
@login_required("owner")
def owner_delivery():
    return redirect(url_for("owner_rental_requests"))


@app.route("/owner-return")
@login_required("owner")
def owner_return():
    return redirect(url_for("owner_rental_requests"))


@app.route("/owner-inspection")
@login_required("owner")
def owner_inspection():
    return redirect(url_for("owner_rental_requests"))


@app.route("/owner-complaint")
@login_required("owner")
def owner_complaint():
    return redirect(url_for("owner_rental_requests"))


@app.route("/owner-bill")
@login_required("owner")
def owner_bill():
    return redirect(url_for("owner_rental_requests"))


@app.route("/owner-payment")
@login_required("owner")
def owner_payment():
    return redirect(url_for("owner_rental_requests"))


@app.route("/renter-delivery")
@login_required("renter")
def renter_delivery():
    return redirect(url_for("renter_dashboard"))


@app.route("/renter-return")
@login_required("renter")
def renter_return():
    return redirect(url_for("renter_dashboard"))


@app.route("/renter-complaint")
@login_required("renter")
def renter_complaint():
    return redirect(url_for("renter_dashboard"))


@app.route("/renter-bill")
@login_required("renter")
def renter_bill():
    return redirect(url_for("renter_dashboard"))


# Selected rental pages
@app.route("/owner-delivery/<int:rental_id>")
@login_required("owner")
def owner_delivery_for_rental(rental_id):
    return _lifecycle_page(rental_id, "owner", "owner_delivery.html")


@app.route("/owner-return/<int:rental_id>")
@login_required("owner")
def owner_return_for_rental(rental_id):
    return _lifecycle_page(rental_id, "owner", "owner_return.html")


@app.route("/owner-inspection/<int:rental_id>")
@login_required("owner")
def owner_inspection_for_rental(rental_id):
    return _lifecycle_page(rental_id, "owner", "owner_inspection.html")


@app.route("/owner-complaint/<int:rental_id>")
@login_required("owner")
def owner_complaint_for_rental(rental_id):
    return _lifecycle_page(rental_id, "owner", "owner_complaint.html")


@app.route("/owner-bill/<int:rental_id>")
@login_required("owner")
def owner_bill_for_rental(rental_id):
    return _lifecycle_page(rental_id, "owner", "owner_bill.html")


@app.route("/owner-payment/<int:rental_id>")
@login_required("owner")
def owner_payment_for_rental(rental_id):
    return _lifecycle_page(rental_id, "owner", "owner_payment.html")


@app.route("/renter-delivery/<int:rental_id>")
@login_required("renter")
def renter_delivery_for_rental(rental_id):
    return _lifecycle_page(rental_id, "renter", "renter_delivery.html")


@app.route("/renter-return/<int:rental_id>")
@login_required("renter")
def renter_return_for_rental(rental_id):
    return _lifecycle_page(rental_id, "renter", "renter_return.html")


@app.route("/renter-complaint/<int:rental_id>")
@login_required("renter")
def renter_complaint_for_rental(rental_id):
    return _lifecycle_page(rental_id, "renter", "renter_complaint.html")


@app.route("/renter-bill/<int:rental_id>")
@login_required("renter")
def renter_bill_for_rental(rental_id):
    return _lifecycle_page(rental_id, "renter", "renter_bill.html")


def _parse_workflow_date(value, label):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError("Please select a valid " + label + ".")


@app.route("/rental-lifecycle/<int:rental_id>/<action>", methods=["POST"])
@login_required()
def update_rental_lifecycle(rental_id, action):
    """Handle lifecycle form submissions after the HTML forms are connected."""
    owner_actions = {
        "owner_delivered", "owner_return_received", "inspection_good",
        "inspection_damaged", "complaint_submit", "bill_submit",
        "owner_payment_yes", "owner_payment_no"
    }
    renter_actions = {
        "renter_received", "request_return", "complaint_accept",
        "complaint_reject", "renter_payment_yes", "renter_payment_no"
    }

    if action in owner_actions:
        required_role = "owner"
    elif action in renter_actions:
        required_role = "renter"
    else:
        return "Invalid workflow action.", 400

    if session.get("role") != required_role:
        flash("You are not allowed to perform this action.")
        return redirect(url_for("home"))

    rental = _get_lifecycle_rental(rental_id)
    if not rental:
        flash("Rental record not found.")
        return redirect(url_for("owner_rental_requests" if required_role == "owner" else "renter_dashboard"))

    expected_user_id = rental["owner_id"] if required_role == "owner" else rental["renter_id"]
    if expected_user_id != session.get("user_id"):
        flash("You are not allowed to update this rental.")
        return redirect(url_for("owner_rental_requests" if required_role == "owner" else "renter_dashboard"))

    lifecycle = rental["lifecycle"]
    values = {}
    redirect_endpoint = {
        "owner_delivered": "owner_delivery_for_rental",
        "renter_received": "renter_delivery_for_rental",
        "request_return": "renter_return_for_rental",
        "owner_return_received": "owner_return_for_rental",
        "inspection_good": "owner_inspection_for_rental",
        "inspection_damaged": "owner_complaint_for_rental",
        "complaint_submit": "owner_complaint_for_rental",
        "complaint_accept": "renter_complaint_for_rental",
        "complaint_reject": "renter_complaint_for_rental",
        "bill_submit": "owner_bill_for_rental",
        "renter_payment_yes": "renter_bill_for_rental",
        "renter_payment_no": "renter_bill_for_rental",
        "owner_payment_yes": "owner_payment_for_rental",
        "owner_payment_no": "owner_payment_for_rental"
    }[action]

    try:
        if action == "owner_delivered":
            if request.form.get("delivered") not in ("on", "1", "true", "yes"):
                raise ValueError("Please confirm that the item has been delivered.")
            values["owner_delivered"] = 1
            values["delivered_date"] = _parse_workflow_date(request.form.get("delivered_date"), "delivery date")

        elif action == "renter_received":
            if not lifecycle["owner_delivered"]:
                raise ValueError("The owner must mark the item delivered first.")
            if request.form.get("delivery_accepted") not in ("on", "1", "true", "yes"):
                raise ValueError("Please acknowledge that you received the item.")
            values["renter_received"] = 1
            values["received_date"] = _parse_workflow_date(request.form.get("received_date"), "received date")

        elif action == "request_return":
            if not lifecycle["renter_received"]:
                raise ValueError("You can request a return after acknowledging delivery.")
            values["return_requested"] = 1
            values["return_request_date"] = date.today()
            values["renter_return_note"] = request.form.get("return_note", "").strip() or None

        elif action == "owner_return_received":
            if not lifecycle["return_requested"]:
                raise ValueError("The renter has not requested a return yet.")
            if request.form.get("return_received") not in ("on", "1", "true", "yes"):
                raise ValueError("Please confirm that you received the returned item.")
            values["owner_return_received"] = 1
            values["owner_return_received_date"] = _parse_workflow_date(request.form.get("return_date"), "return received date")

        elif action == "inspection_good":
            if not lifecycle["owner_return_received"]:
                raise ValueError("Confirm receipt of the returned item before inspection.")
            values["inspection_status"] = "Good"
            values["inspection_note"] = request.form.get("inspection_note", "").strip() or None

        elif action == "inspection_damaged":
            if not lifecycle["owner_return_received"]:
                raise ValueError("Confirm receipt of the returned item before inspection.")
            values["inspection_status"] = "Damaged"
            values["inspection_note"] = request.form.get("inspection_note", "").strip() or None

        elif action == "complaint_submit":
            if lifecycle["inspection_status"] != "Damaged":
                raise ValueError("Mark the item as damaged during inspection first.")
            description = request.form.get("damage_description", "").strip()
            if not description:
                raise ValueError("Enter a description of the damage.")
            values["complaint_description"] = description
            values["renter_complaint_response"] = "Pending"
            evidence = request.files.get("damage_evidence")
            if evidence and evidence.filename:
                if not allowed_file(evidence.filename):
                    raise ValueError("Only JPG, JPEG, PNG and WEBP evidence images are allowed.")
                ext = secure_filename(evidence.filename).rsplit(".", 1)[1].lower()
                filename = f"damage_{rental_id}_{uuid.uuid4().hex}.{ext}"
                evidence.save(os.path.join(UPLOAD_FOLDER, filename))
                values["complaint_image"] = filename

        elif action in ("complaint_accept", "complaint_reject"):
            if not lifecycle["complaint_description"]:
                raise ValueError("There is no damage complaint to respond to.")
            values["renter_complaint_response"] = "Accepted" if action == "complaint_accept" else "Rejected"
            values["renter_complaint_note"] = request.form.get("complaint_note", "").strip() or None

        elif action == "bill_submit":
            if lifecycle["renter_complaint_response"] != "Accepted":
                raise ValueError("The renter must accept the damage complaint before billing.")
            try:
                amount = Decimal(request.form.get("damage_amount", "").strip())
            except (InvalidOperation, AttributeError):
                raise ValueError("Enter a valid damage amount.")
            if amount <= 0:
                raise ValueError("Damage amount must be greater than zero.")
            values["damage_amount"] = amount
            values["damage_bill_description"] = request.form.get("bill_description", "").strip() or None
            values["renter_payment_response"] = "Pending"
            values["owner_payment_confirmation"] = "Pending"

        elif action in ("renter_payment_yes", "renter_payment_no"):
            if lifecycle["damage_amount"] is None:
                raise ValueError("The owner has not submitted a damage bill yet.")
            values["renter_payment_response"] = "Yes" if action.endswith("_yes") else "No"

        elif action in ("owner_payment_yes", "owner_payment_no"):
            if lifecycle["damage_amount"] is None:
                raise ValueError("There is no damage bill to confirm.")
            values["owner_payment_confirmation"] = "Yes" if action.endswith("_yes") else "No"

        conn = db()
        cur = conn.cursor()
        try:
            assignments = ", ".join(f"{column} = %s" for column in values)
            params = list(values.values()) + [rental_id]
            cur.execute(
                f"UPDATE rental_lifecycle SET {assignments} WHERE rental_id = %s",
                tuple(params)
            )
            conn.commit()
        finally:
            cur.close()
            conn.close()

        flash("Rental workflow updated successfully.")

    except ValueError as exc:
        flash(str(exc))

    return redirect(url_for(redirect_endpoint, rental_id=rental_id))


# --------------------------------------------------
# RUN FLASK APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )

