import os
import time
from datetime import date, datetime, timedelta
from decimal import Decimal

from dotenv import load_dotenv
from flask import Flask, render_template, redirect, request, flash, session
from flask_wtf.csrf import CSRFProtect, CSRFError
from werkzeug.security import check_password_hash

from db import get_conn

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("SESSION_COOKIE_SECURE") == "1",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
)
csrf = CSRFProtect(app)


@app.errorhandler(CSRFError)
def csrf_error(e):
    flash("Your session expired. Please try again.", "error")
    return redirect(request.referrer or "/login")


@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "same-origin"
    return resp


# ---------- LOGIN LIMIT: 5 wrong tries, then a 10-minute wait ----------
FAILED = {}
MAX_TRIES, WINDOW = 5, 600


def too_many(key):
    now = time.time()
    FAILED[key] = [t for t in FAILED.get(key, []) if now - t < WINDOW]
    return len(FAILED[key]) >= MAX_TRIES


# ---------- LOGIN ----------
@app.before_request
def require_login():
    if request.endpoint in (None, "login", "static"):
        return
    if "user_id" not in session:
        return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        key = (request.remote_addr, username.lower())
        if too_many(key):
            flash("Too many failed attempts. Try again in 10 minutes.", "error")
            return render_template("login.html")
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM APP_USER WHERE Username = %s", (username,))
        u = cur.fetchone()
        conn.close()
        if u and check_password_hash(u["PasswordHash"], request.form["password"]):
            FAILED.pop(key, None)
            session.clear()
            session["user_id"] = u["UserID"]
            session["user_name"] = u["FullName"]
            session.permanent = False   # login ends when the browser closes
            return redirect("/")
        FAILED.setdefault(key, []).append(time.time())
        flash("Wrong username or password.", "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "ok")
    return redirect("/login")


@app.route("/")
def home():
    today = date.today()
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT COUNT(DISTINCT s.SaleID) AS n,
               COALESCE(SUM(si.Quantity * si.UnitPrice), 0) AS total
        FROM SALE s LEFT JOIN SALE_ITEM si ON si.SaleID = s.SaleID
        WHERE DATE(s.SaleDateTime) = %s
    """, (today,))
    sales_today = cur.fetchone()

    cur.execute("SELECT COALESCE(SUM(Amount), 0) AS paid FROM PAYMENT "
                "WHERE DATE(PaymentDate) = %s", (today,))
    paid_today = cur.fetchone()["paid"]

    # pending sales: payments (including deposits) don't cover the total yet
    cur.execute("""
        SELECT s.SaleID, s.SaleDateTime, COALESCE(c.FullName, 'Walk-in') AS Customer,
               t.total, t.paid
        FROM SALE s
        LEFT JOIN CUSTOMER c ON c.CustomerID = s.CustomerID
        JOIN LATERAL (
            SELECT COALESCE((SELECT SUM(Quantity * UnitPrice) FROM SALE_ITEM
                              WHERE SaleID = s.SaleID), 0) AS total,
                   COALESCE((SELECT SUM(Amount) FROM PAYMENT
                              WHERE SaleID = s.SaleID
                                 OR ReservationID IN (SELECT ReservationID FROM RESERVATION
                                                       WHERE SaleID = s.SaleID)), 0) AS paid
        ) t ON TRUE
        WHERE t.paid < t.total
        ORDER BY s.SaleDateTime
    """)
    pending = cur.fetchall()
    pending_balance = sum(r["total"] - r["paid"] for r in pending)

    cur.execute("SELECT COUNT(*) AS n FROM RESERVATION WHERE Status = 'Active'")
    active_res = cur.fetchone()["n"]

    cur.execute("SELECT COUNT(*) AS n FROM PRODUCT WHERE Stock <= ReorderLevel")
    low_n = cur.fetchone()["n"]

    # fish whose latest health status needs attention
    cur.execute("""
        SELECT p.ProductID, p.ProductName, h.Status
        FROM PRODUCT p
        JOIN LATERAL (
            SELECT Status FROM FISH_HEALTH_LOG
            WHERE ProductID = p.ProductID
            ORDER BY LogDate DESC, LogID DESC LIMIT 1
        ) h ON TRUE
        WHERE h.Status IN ('Sick', 'Quarantine', 'Observation')
        ORDER BY CASE h.Status WHEN 'Sick' THEN 1 WHEN 'Quarantine' THEN 2 ELSE 3 END,
                 p.ProductName
    """)
    attention = cur.fetchall()
    conn.close()

    return render_template("dashboard.html", today=today,
                           sales_today=sales_today, paid_today=paid_today,
                           pending=pending[:5], pending_n=len(pending),
                           pending_balance=pending_balance,
                           active_res=active_res, low_n=low_n,
                           attention=attention)


# ---------- PRODUCTS ----------
@app.route("/products")
def products():
    search = request.args.get("q", "").strip()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.*, c.CategoryName
        FROM PRODUCT p
        JOIN CATEGORY c ON p.CategoryID = c.CategoryID
        WHERE p.ProductName ILIKE %s
        ORDER BY p.ProductName
    """, ("%" + search + "%",))
    rows = cur.fetchall()
    cur.execute("SELECT * FROM CATEGORY ORDER BY CategoryName")
    categories = cur.fetchall()
    conn.close()
    return render_template("products.html", products=rows,
                           categories=categories, search=search)


@app.route("/products/add", methods=["POST"])
def add_product():
    f = request.form
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO PRODUCT (ProductName, CategoryID, Price, Stock, ReorderLevel)
            VALUES (%s, %s, %s, %s, %s)
        """, (f["name"], f["category"], f["price"], f["stock"], f["reorder"]))
        conn.commit()
        flash("Product added!", "ok")
    except Exception as e:
        conn.rollback()
        flash("Could not add product: " + str(e), "error")
    finally:
        conn.close()
    return redirect(request.referrer or "/products")
    
@app.route("/products/<int:pid>/stock", methods=["POST"])
def update_stock(pid):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE PRODUCT SET Stock = %s WHERE ProductID = %s",
                    (request.form["stock"], pid))
        conn.commit()
        flash("Stock updated.", "ok")
    except Exception as e:
        conn.rollback()
        flash("Could not update stock: " + str(e), "error")
    finally:
        conn.close()
    return redirect("/products")


@app.route("/products/<int:pid>/delete", methods=["POST"])
def delete_product(pid):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM PRODUCT WHERE ProductID = %s", (pid,))
        conn.commit()
        flash("Product deleted.", "ok")
    except Exception:
        conn.rollback()
        flash("Cannot delete: this product is used in a sale or reservation.", "error")
    finally:
        conn.close()
    return redirect("/products")


# ---------- CUSTOMERS ----------
@app.route("/customers")
def customers():
    search = request.args.get("q", "").strip()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM CUSTOMER
        WHERE FullName ILIKE %s OR ContactNo ILIKE %s
        ORDER BY FullName
    """, ("%" + search + "%", "%" + search + "%"))
    rows = cur.fetchall()
    conn.close()
    return render_template("customers.html", customers=rows, search=search)


@app.route("/customers/add", methods=["POST"])
def add_customer():
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO CUSTOMER (FullName, ContactNo) VALUES (%s, %s)",
                    (request.form["name"], request.form["contact"]))
        conn.commit()
        flash("Customer added!", "ok")
    except Exception as e:
        conn.rollback()
        flash("Could not add customer: " + str(e), "error")
    finally:
        conn.close()
    return redirect("/customers")


# ---------- SALES ----------
@app.route("/sales")
def sales():
    conn = get_conn()
    cur = conn.cursor()
    # available stock = stock minus active reservations (BR3)
    cur.execute("""
        SELECT p.ProductID, p.ProductName, p.Price,
               p.Stock - COALESCE((SELECT SUM(r.Quantity) FROM RESERVATION r
                  WHERE r.ProductID = p.ProductID AND r.Status = 'Active'), 0) AS Available
        FROM PRODUCT p ORDER BY p.ProductName
    """)
    prods = cur.fetchall()
    cur.execute("SELECT * FROM CUSTOMER ORDER BY FullName")
    custs = cur.fetchall()
    cur.execute("""
        SELECT s.SaleID, s.SaleDateTime, s.Channel, s.SaleType,
               COALESCE(c.FullName, 'Walk-in') AS Customer,
               u.FullName AS OwnerName,
               (SELECT COALESCE(SUM(Quantity * UnitPrice), 0)
                  FROM SALE_ITEM WHERE SaleID = s.SaleID) AS Total,
               (SELECT COALESCE(SUM(Amount), 0)
                  FROM PAYMENT WHERE SaleID = s.SaleID) AS Paid
        FROM SALE s
        JOIN APP_USER u ON s.UserID = u.UserID
        LEFT JOIN CUSTOMER c ON s.CustomerID = c.CustomerID
        ORDER BY s.SaleID DESC LIMIT 20
    """)
    recent = cur.fetchall()
    conn.close()
    return render_template("sales.html", products=prods,
                           customers=custs, recent=recent)


@app.route("/sales/new", methods=["POST"])
def new_sale():
    f = request.form
    items = []
    for key, val in f.items():
        if key.startswith("qty_") and val.strip() not in ("", "0"):
            items.append((int(key[4:]), int(val)))
    if not items:
        flash("Pick at least one product and quantity.", "error")
        return redirect("/sales")

    conn = get_conn()
    try:
        cur = conn.cursor()
        paid = Decimal(f.get("paid") or "0")
        total = Decimal("0")

        cur.execute("""INSERT INTO SALE (UserID, CustomerID, Channel, SaleType)
                       VALUES (%s, %s, %s, %s) RETURNING SaleID""",
                    (session["user_id"], f.get("customer") or None,
                     f["channel"], f["sale_type"]))
        sale_id = cur.fetchone()["SaleID"]

        for pid, qty in items:
            # lock the product row so two sales can't take the same stock
            cur.execute("SELECT ProductName, Price, Stock FROM PRODUCT "
                        "WHERE ProductID = %s FOR UPDATE", (pid,))
            p = cur.fetchone()
            cur.execute("SELECT COALESCE(SUM(Quantity), 0) AS r FROM RESERVATION "
                        "WHERE ProductID = %s AND Status = 'Active'", (pid,))
            reserved = cur.fetchone()["r"]
            if qty > p["Stock"] - reserved:
                raise ValueError("Not enough available stock for " + p["ProductName"])
            cur.execute("""INSERT INTO SALE_ITEM (SaleID, ProductID, Quantity, UnitPrice)
                           VALUES (%s, %s, %s, %s)""",
                        (sale_id, pid, qty, p["Price"]))
            cur.execute("UPDATE PRODUCT SET Stock = Stock - %s WHERE ProductID = %s",
                        (qty, pid))
            total += p["Price"] * qty

        if paid > total:
            raise ValueError("Payment is more than the sale total.")
        if paid > 0:
            cur.execute("INSERT INTO PAYMENT (SaleID, Amount) VALUES (%s, %s)",
                        (sale_id, paid))

        conn.commit()
        flash(f"Sale #{sale_id} recorded. Total: ₱{total:,.2f}", "ok")
    except Exception as e:
        conn.rollback()   # undo everything: no sale, no stock change
        flash("Sale not saved: " + str(e), "error")
    finally:
        conn.close()
    return redirect("/sales")

# ---------- FISH CARE & HEALTH ----------
HEALTH_STATUSES = ["Healthy", "Observation", "Sick", "Quarantine"]


@app.route("/fish")
def fish():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.ProductID, p.ProductName, p.Stock, c.CategoryName,
               (fc.ProductID IS NOT NULL) AS HasCare,
               (SELECT h.Status FROM FISH_HEALTH_LOG h
                 WHERE h.ProductID = p.ProductID
                 ORDER BY h.LogDate DESC, h.LogID DESC LIMIT 1) AS Health
        FROM PRODUCT p
        JOIN CATEGORY c ON p.CategoryID = c.CategoryID
        LEFT JOIN FISH_CARE fc ON fc.ProductID = p.ProductID
        WHERE c.CategoryName <> 'Supplies'
        ORDER BY p.ProductName
    """)
    rows = cur.fetchall()
    conn.close()
    return render_template("fish.html", fish=rows)


@app.route("/fish/<int:pid>")
def fish_detail(pid):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""SELECT p.*, c.CategoryName FROM PRODUCT p
                   JOIN CATEGORY c ON p.CategoryID = c.CategoryID
                   WHERE p.ProductID = %s""", (pid,))
    p = cur.fetchone()
    if not p:
        conn.close()
        flash("Fish not found.", "error")
        return redirect("/fish")
    cur.execute("SELECT * FROM FISH_CARE WHERE ProductID = %s", (pid,))
    care = cur.fetchone()
    cur.execute("""SELECT h.*, u.FullName FROM FISH_HEALTH_LOG h
                   JOIN APP_USER u ON h.UserID = u.UserID
                   WHERE h.ProductID = %s
                   ORDER BY h.LogDate DESC, h.LogID DESC LIMIT 15""", (pid,))
    logs = cur.fetchall()
    conn.close()
    return render_template("fish_detail.html", p=p, care=care,
                           logs=logs, statuses=HEALTH_STATUSES)


@app.route("/fish/<int:pid>/health", methods=["POST"])
def add_health(pid):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("""INSERT INTO FISH_HEALTH_LOG (ProductID, UserID, Status, Notes)
                       VALUES (%s, %s, %s, %s)""",
                    (pid, session["user_id"], request.form["status"],
                     request.form.get("notes") or None))
        conn.commit()
        flash("Health status recorded.", "ok")
    except Exception as e:
        conn.rollback()
        flash("Could not save: " + str(e), "error")
    finally:
        conn.close()
    return redirect(f"/fish/{pid}")


@app.route("/fish/<int:pid>/care", methods=["POST"])
def save_care(pid):
    f = request.form
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO FISH_CARE (ProductID, TempMin, TempMax, PhMin, PhMax,
                                   CareTips, CauseOfDeath, FunFacts)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (ProductID) DO UPDATE SET
                TempMin = EXCLUDED.TempMin, TempMax = EXCLUDED.TempMax,
                PhMin = EXCLUDED.PhMin, PhMax = EXCLUDED.PhMax,
                CareTips = EXCLUDED.CareTips,
                CauseOfDeath = EXCLUDED.CauseOfDeath,
                FunFacts = EXCLUDED.FunFacts
        """, (pid, f.get("tempmin") or None, f.get("tempmax") or None,
              f.get("phmin") or None, f.get("phmax") or None,
              f["care_tips"], f["cause_of_death"], f["fun_facts"]))
        conn.commit()
        flash("Care guide saved.", "ok")
    except Exception as e:
        conn.rollback()
        flash("Could not save: " + str(e), "error")
    finally:
        conn.close()
    return redirect(f"/fish/{pid}")
# ---------- PAYMENT HELPERS ----------
def sale_totals(cur, sale_id):
    """Total of a sale, and everything paid on it (including deposits on its reservation)."""
    cur.execute("""
        SELECT COALESCE((SELECT SUM(Quantity * UnitPrice) FROM SALE_ITEM
                          WHERE SaleID = %s), 0) AS total,
               COALESCE((SELECT SUM(Amount) FROM PAYMENT
                          WHERE SaleID = %s
                             OR ReservationID IN (SELECT ReservationID FROM RESERVATION
                                                   WHERE SaleID = %s)), 0) AS paid
    """, (sale_id, sale_id, sale_id))
    r = cur.fetchone()
    return r["total"], r["paid"]


@app.route("/sales/<int:sid>/pay", methods=["POST"])
def pay_sale(sid):
    conn = get_conn()
    try:
        cur = conn.cursor()
        amount = Decimal(request.form["amount"])
        cur.execute("SELECT 1 FROM SALE WHERE SaleID = %s FOR UPDATE", (sid,))
        if not cur.fetchone():
            raise ValueError("Sale not found.")
        total, paid = sale_totals(cur, sid)
        if amount <= 0:
            raise ValueError("Payment must be more than 0.")
        if amount > total - paid:
            raise ValueError(f"Payment is more than the balance (₱{total - paid:,.2f}).")
        cur.execute("INSERT INTO PAYMENT (SaleID, Amount) VALUES (%s, %s)", (sid, amount))
        conn.commit()
        if paid + amount >= total:
            flash(f"Sale #{sid} is now fully paid.", "ok")
        else:
            flash(f"Payment of ₱{amount:,.2f} recorded. Balance: ₱{total - paid - amount:,.2f}", "ok")
    except Exception as e:
        conn.rollback()
        flash("Payment not saved: " + str(e), "error")
    finally:
        conn.close()
    return redirect(request.referrer or "/sales")


# ---------- RESERVATIONS ----------
@app.route("/reservations")
def reservations():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.ProductID, p.ProductName, p.Price,
               p.Stock - COALESCE((SELECT SUM(r.Quantity) FROM RESERVATION r
                  WHERE r.ProductID = p.ProductID AND r.Status = 'Active'), 0) AS Available
        FROM PRODUCT p ORDER BY p.ProductName
    """)
    prods = cur.fetchall()
    cur.execute("SELECT * FROM CUSTOMER ORDER BY FullName")
    custs = cur.fetchall()
    cur.execute("""
        SELECT r.ReservationID, r.ReservedDate, r.Quantity, r.Status, r.SaleID,
               c.FullName AS Customer, p.ProductName,
               r.Quantity * p.Price AS Total,
               COALESCE((SELECT SUM(Amount) FROM PAYMENT
                          WHERE ReservationID = r.ReservationID), 0) AS Paid
        FROM RESERVATION r
        JOIN CUSTOMER c ON r.CustomerID = c.CustomerID
        JOIN PRODUCT p ON r.ProductID = p.ProductID
        ORDER BY (r.Status = 'Active') DESC, r.ReservationID DESC
        LIMIT 50
    """)
    rows = cur.fetchall()
    conn.close()
    return render_template("reservations.html", products=prods,
                           customers=custs, reservations=rows)


@app.route("/reservations/new", methods=["POST"])
def new_reservation():
    f = request.form
    conn = get_conn()
    try:
        cur = conn.cursor()
        pid = int(f["product"])
        qty = int(f["quantity"])
        deposit = Decimal(f.get("deposit") or "0")
        if qty <= 0:
            raise ValueError("Quantity must be at least 1.")

        # lock the product so two owners can't hold the same stock (BR3, BR8)
        cur.execute("SELECT ProductName, Price, Stock FROM PRODUCT "
                    "WHERE ProductID = %s FOR UPDATE", (pid,))
        p = cur.fetchone()
        cur.execute("SELECT COALESCE(SUM(Quantity), 0) AS r FROM RESERVATION "
                    "WHERE ProductID = %s AND Status = 'Active'", (pid,))
        reserved = cur.fetchone()["r"]
        if qty > p["Stock"] - reserved:
            raise ValueError("Not enough available stock for " + p["ProductName"])
        total = p["Price"] * qty
        if deposit > total:
            raise ValueError("Deposit is more than the reservation total.")

        cur.execute("""INSERT INTO RESERVATION (CustomerID, ProductID, Quantity)
                       VALUES (%s, %s, %s) RETURNING ReservationID""",
                    (f["customer"], pid, qty))
        rid = cur.fetchone()["ReservationID"]
        if deposit > 0:
            cur.execute("INSERT INTO PAYMENT (ReservationID, Amount) VALUES (%s, %s)",
                        (rid, deposit))
        conn.commit()
        flash(f"Reservation #{rid} created for {p['ProductName']}.", "ok")
    except Exception as e:
        conn.rollback()
        flash("Reservation not saved: " + str(e), "error")
    finally:
        conn.close()
    return redirect("/reservations")


@app.route("/reservations/<int:rid>/pay", methods=["POST"])
def pay_reservation(rid):
    conn = get_conn()
    try:
        cur = conn.cursor()
        amount = Decimal(request.form["amount"])
        cur.execute("""
            SELECT r.Status, r.Quantity * p.Price AS total,
                   COALESCE((SELECT SUM(Amount) FROM PAYMENT
                              WHERE ReservationID = r.ReservationID), 0) AS paid
            FROM RESERVATION r JOIN PRODUCT p ON r.ProductID = p.ProductID
            WHERE r.ReservationID = %s FOR UPDATE OF r
        """, (rid,))
        r = cur.fetchone()
        if not r or r["Status"] != "Active":
            raise ValueError("Payments can only be added to active reservations.")
        if amount <= 0:
            raise ValueError("Payment must be more than 0.")
        if amount > r["total"] - r["paid"]:
            raise ValueError(f"Payment is more than the balance (₱{r['total'] - r['paid']:,.2f}).")
        cur.execute("INSERT INTO PAYMENT (ReservationID, Amount) VALUES (%s, %s)",
                    (rid, amount))
        conn.commit()
        flash(f"Payment of ₱{amount:,.2f} recorded on reservation #{rid}.", "ok")
    except Exception as e:
        conn.rollback()
        flash("Payment not saved: " + str(e), "error")
    finally:
        conn.close()
    return redirect("/reservations")


@app.route("/reservations/<int:rid>/cancel", methods=["POST"])
def cancel_reservation(rid):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE RESERVATION SET Status = 'Cancelled' "
                    "WHERE ReservationID = %s AND Status = 'Active'", (rid,))
        if cur.rowcount == 0:
            raise ValueError("Only active reservations can be cancelled.")
        cur.execute("SELECT COALESCE(SUM(Amount), 0) AS paid FROM PAYMENT "
                    "WHERE ReservationID = %s", (rid,))
        paid = cur.fetchone()["paid"]
        conn.commit()
        msg = f"Reservation #{rid} cancelled. The stock is available again."
        if paid > 0:
            msg += f" ₱{paid:,.2f} in deposits stays on record, so handle any refund separately."
        flash(msg, "ok")
    except Exception as e:
        conn.rollback()
        flash("Could not cancel: " + str(e), "error")
    finally:
        conn.close()
    return redirect("/reservations")


@app.route("/reservations/<int:rid>/complete", methods=["POST"])
def complete_reservation(rid):
    f = request.form
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT r.*, p.Price, p.Stock
            FROM RESERVATION r JOIN PRODUCT p ON r.ProductID = p.ProductID
            WHERE r.ReservationID = %s FOR UPDATE OF r, p
        """, (rid,))
        r = cur.fetchone()
        if not r or r["Status"] != "Active":
            raise ValueError("Only active reservations can be completed.")

        # stock held for other customers must stay untouched
        cur.execute("""SELECT COALESCE(SUM(Quantity), 0) AS o FROM RESERVATION
                       WHERE ProductID = %s AND Status = 'Active' AND ReservationID <> %s""",
                    (r["ProductID"], rid))
        others = cur.fetchone()["o"]
        if r["Quantity"] > r["Stock"] - others:
            raise ValueError("Not enough stock to complete this reservation.")

        cur.execute("""INSERT INTO SALE (UserID, CustomerID, Channel, SaleType)
                       VALUES (%s, %s, %s, %s) RETURNING SaleID""",
                    (session["user_id"], r["CustomerID"], f["channel"], f["sale_type"]))
        sale_id = cur.fetchone()["SaleID"]
        cur.execute("""INSERT INTO SALE_ITEM (SaleID, ProductID, Quantity, UnitPrice)
                       VALUES (%s, %s, %s, %s)""",
                    (sale_id, r["ProductID"], r["Quantity"], r["Price"]))
        cur.execute("UPDATE PRODUCT SET Stock = Stock - %s WHERE ProductID = %s",
                    (r["Quantity"], r["ProductID"]))
        # BR9: link the reservation to the sale that fulfils it
        cur.execute("UPDATE RESERVATION SET Status = 'Completed', SaleID = %s "
                    "WHERE ReservationID = %s", (sale_id, rid))
        conn.commit()
        flash(f"Reservation #{rid} completed as Sale #{sale_id}. Check Sales for the balance.", "ok")
    except Exception as e:
        conn.rollback()
        flash("Could not complete: " + str(e), "error")
    finally:
        conn.close()
    return redirect("/reservations")
# ---------- REPORTS ----------
@app.route("/reports")
def reports():
    try:
        day = datetime.strptime(request.args.get("day", ""), "%Y-%m-%d").date()
    except ValueError:
        day = date.today()
    week_start = day - timedelta(days=6)

    conn = get_conn()
    cur = conn.cursor()

    # BR13: daily totals split by channel and type (always shows all 4 combinations)
    cur.execute("""
        SELECT ch.Channel, ty.SaleType,
               COUNT(DISTINCT s.SaleID) AS sales,
               COALESCE(SUM(si.Quantity * si.UnitPrice), 0) AS total
        FROM (VALUES ('Store'), ('Online')) ch(Channel)
        CROSS JOIN (VALUES ('Retail'), ('Wholesale')) ty(SaleType)
        LEFT JOIN SALE s ON s.Channel = ch.Channel
                        AND s.SaleType = ty.SaleType
                        AND DATE(s.SaleDateTime) = %s
        LEFT JOIN SALE_ITEM si ON si.SaleID = s.SaleID
        GROUP BY ch.Channel, ty.SaleType
        ORDER BY ch.Channel DESC, ty.SaleType ASC
    """, (day,))
    daily = cur.fetchall()

    cur.execute("SELECT COALESCE(SUM(Amount), 0) AS paid FROM PAYMENT "
                "WHERE DATE(PaymentDate) = %s", (day,))
    payments = cur.fetchone()["paid"]

    # BR14: best sellers by quantity over the 7 days ending on the chosen date
    cur.execute("""
        SELECT p.ProductName, SUM(si.Quantity) AS qty,
               SUM(si.Quantity * si.UnitPrice) AS revenue
        FROM SALE_ITEM si
        JOIN SALE s ON s.SaleID = si.SaleID
        JOIN PRODUCT p ON p.ProductID = si.ProductID
        WHERE DATE(s.SaleDateTime) BETWEEN %s AND %s
        GROUP BY p.ProductID, p.ProductName
        ORDER BY qty DESC, p.ProductName
        LIMIT 10
    """, (week_start, day))
    best = cur.fetchall()

    # current stock levels
    cur.execute("""
        SELECT p.ProductName, c.CategoryName, p.Stock, p.ReorderLevel,
               COALESCE((SELECT SUM(r.Quantity) FROM RESERVATION r
                          WHERE r.ProductID = p.ProductID AND r.Status = 'Active'), 0) AS reserved
        FROM PRODUCT p JOIN CATEGORY c ON p.CategoryID = c.CategoryID
        ORDER BY c.CategoryName, p.ProductName
    """)
    stock = cur.fetchall()
    conn.close()

    return render_template("reports.html", day=day, week_start=week_start,
                           daily=daily,
                           day_total=sum(r["total"] for r in daily),
                           day_count=sum(r["sales"] for r in daily),
                           payments=payments, best=best, stock=stock)


# ---------- LOW STOCK (BR15) ----------
@app.route("/low-stock")
def low_stock():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.ProductID, p.ProductName, c.CategoryName, p.Stock, p.ReorderLevel
        FROM PRODUCT p JOIN CATEGORY c ON p.CategoryID = c.CategoryID
        WHERE p.Stock <= p.ReorderLevel
        ORDER BY (p.Stock - p.ReorderLevel), p.ProductName
    """)
    rows = cur.fetchall()
    conn.close()
    return render_template("low_stock.html", products=rows)
# ---------- SALE DETAILS ----------
@app.route("/sales/<int:sid>")
def sale_detail(sid):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.*, COALESCE(c.FullName, 'Walk-in') AS Customer, c.ContactNo,
               u.FullName AS OwnerName
        FROM SALE s
        JOIN APP_USER u ON u.UserID = s.UserID
        LEFT JOIN CUSTOMER c ON c.CustomerID = s.CustomerID
        WHERE s.SaleID = %s
    """, (sid,))
    sale = cur.fetchone()
    if not sale:
        conn.close()
        flash("Sale not found.", "error")
        return redirect("/sales")

    cur.execute("""
        SELECT p.ProductName, si.Quantity, si.UnitPrice,
               si.Quantity * si.UnitPrice AS Subtotal
        FROM SALE_ITEM si JOIN PRODUCT p ON p.ProductID = si.ProductID
        WHERE si.SaleID = %s ORDER BY p.ProductName
    """, (sid,))
    items = cur.fetchall()

    # payments on the sale itself, plus deposits made on the reservation that became it
    cur.execute("""
        SELECT PaymentID, PaymentDate, Amount, ReservationID
        FROM PAYMENT
        WHERE SaleID = %s
           OR ReservationID IN (SELECT ReservationID FROM RESERVATION WHERE SaleID = %s)
        ORDER BY PaymentDate, PaymentID
    """, (sid, sid))
    payments = cur.fetchall()

    cur.execute("SELECT ReservationID, ReservedDate FROM RESERVATION WHERE SaleID = %s", (sid,))
    reservation = cur.fetchone()

    total, paid = sale_totals(cur, sid)
    conn.close()
    return render_template("sale_detail.html", sale=sale, items=items,
                           payments=payments, reservation=reservation,
                           total=total, paid=paid)
if __name__ == "__main__":
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=5000)