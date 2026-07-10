from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import qrcode
import os

app = Flask(__name__)

DB = "traffic.db"

# ---------- QR FOLDER ----------
os.makedirs("static/qr", exist_ok=True)

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS violations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle TEXT,
            violation TEXT,
            location TEXT,
            date TEXT,
            fine TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("home.html")

# ---------- ADD VIOLATION ----------
@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":

        vehicle = request.form["vehicle"]
        violation = request.form["violation"]
        location = request.form["location"]
        date = request.form["date"]
        fine = request.form["fine"]

        conn = sqlite3.connect(DB)
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO violations (vehicle, violation, location, date, fine, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (vehicle, violation, location, date, fine, "Unpaid"))

        vid = cur.lastrowid

        conn.commit()
        conn.close()

        # ---------- QR GENERATION ----------
        url = url_for("status", vid=vid, _external=True)
        img = qrcode.make(url)
        img.save(f"static/qr/{vid}.png")

        return redirect(url_for("challan", vid=vid))

    return render_template("add.html")

# ---------- HISTORY ----------
@app.route("/history")
def history():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT * FROM violations")
    data = cur.fetchall()
    conn.close()
    return render_template("history.html", data=data)

# ---------- CHALLAN ----------
@app.route("/challan/<int:vid>")
def challan(vid):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT * FROM violations WHERE id=?", (vid,))
    data = cur.fetchone()
    conn.close()
    return render_template("challan.html", v=data)

# ---------- STATUS ----------
@app.route("/status/<int:vid>")
def status(vid):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT * FROM violations WHERE id=?", (vid,))
    data = cur.fetchone()
    conn.close()
    return render_template("status.html", v=data, vid=vid)

# ---------- MARK AS PAID ----------
@app.route("/pay/<int:vid>")
def pay(vid):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("UPDATE violations SET status='Paid' WHERE id=?", (vid,))
    conn.commit()
    conn.close()
    return redirect(url_for("status", vid=vid))

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin":
            return redirect(url_for("home"))

    return render_template("login.html")

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)