import os
import sqlite3
from datetime import datetime
from flask import (Flask, g, render_template, request, redirect,
                   url_for, session, flash)

# a small shop. browse products, add them to a cart (kept in the session),
# then checkout which saves an order to the database and empties the cart.

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-key-change-me")
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shop.db")

# some starter products to seed the db on first run
SEED = [
    ("Wireless Headphones", 79.99, "🎧"),
    ("Mechanical Keyboard", 119.00, "⌨️"),
    ("USB-C Hub", 34.50, "🔌"),
    ("Laptop Stand", 45.00, "💻"),
    ("Webcam 1080p", 59.99, "📷"),
    ("Desk Lamp", 27.99, "💡"),
]


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close(exc):
    conn = g.pop("db", None)
    if conn:
        conn.close()


def init_db():
    conn = sqlite3.connect(DB)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, price REAL, emoji TEXT
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            items TEXT, total REAL, created TEXT
        );
    """)
    # only seed if the products table is empty
    if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        conn.executemany("INSERT INTO products (name, price, emoji) VALUES (?,?,?)", SEED)
    conn.commit()
    conn.close()


def get_cart():
    # the cart is a dict of product_id -> quantity, stored in the session
    return session.get("cart", {})


@app.route("/")
def shop():
    products = db().execute("SELECT * FROM products").fetchall()
    cart = get_cart()
    count = sum(cart.values())  # how many items in the cart for the badge
    return render_template("shop.html", products=products, count=count)


@app.route("/add/<int:pid>")
def add(pid):
    cart = get_cart()
    # bump the quantity for this product
    cart[str(pid)] = cart.get(str(pid), 0) + 1
    session["cart"] = cart
    flash("added to cart")
    return redirect(url_for("shop"))


@app.route("/cart")
def cart():
    cart = get_cart()
    items = []
    total = 0
    for pid, qty in cart.items():
        p = db().execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
        if p:
            line = p["price"] * qty
            total += line
            items.append({"name": p["name"], "emoji": p["emoji"],
                          "qty": qty, "price": p["price"], "line": line, "id": pid})
    return render_template("cart.html", items=items, total=total)


@app.route("/remove/<pid>")
def remove(pid):
    cart = get_cart()
    cart.pop(pid, None)  # drop it entirely
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["POST"])
def checkout():
    cart = get_cart()
    if not cart:
        return redirect(url_for("shop"))

    # add up the total and save the order
    total = 0
    names = []
    for pid, qty in cart.items():
        p = db().execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
        if p:
            total += p["price"] * qty
            names.append(f"{qty}x {p['name']}")

    db().execute("INSERT INTO orders (items, total, created) VALUES (?,?,?)",
                 (", ".join(names), total, datetime.now().strftime("%Y-%m-%d %H:%M")))
    db().commit()
    session["cart"] = {}  # empty the cart after ordering
    flash(f"order placed! total ${total:.2f}")
    return redirect(url_for("shop"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
