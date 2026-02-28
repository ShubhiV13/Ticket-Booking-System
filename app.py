from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "secure_itism"


# ================= DATABASE =================
def db():
    con = sqlite3.connect("tickets.db", check_same_thread=False)
    return con


def create_tables():
    con = db()
    cur = con.cursor()

    # USERS TABLE (Security Management)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    # BOOKINGS TABLE (Information Management)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS bookings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        category TEXT,
        item TEXT,
        seats INTEGER,
        price INTEGER
    )
    """)

    con.commit()
    con.close()


create_tables()


# ================= LOGIN REQUIRED =================
def login_required():
    if "user" not in session:
        return False
    return True


# ================= SIGNUP =================
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":

        u = request.form["username"]
        p = request.form["password"]

        try:
            con = db()
            cur = con.cursor()
            cur.execute(
                "INSERT INTO users(username,password) VALUES(?,?)", (u, p)
            )
            con.commit()
            con.close()
            return redirect("/")

        except:
            return "User already exists!"

    return render_template("signup.html")


# ================= LOGIN =================
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        u = request.form["username"]
        p = request.form["password"]

        con = db()
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?", (u, p)
        )
        user = cur.fetchone()
        con.close()

        if user:
            session["user"] = u
            return redirect("/dashboard")

        return "Invalid Login!"

    return render_template("login.html")


# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ================= DASHBOARD =================
@app.route("/dashboard")
def dashboard():

    if not login_required():
        return redirect("/")

    services = [
        {"name": "🎬 Movies", "link": "/movies"},
        {"name": "🚌 Bus Tickets", "link": "/buses"},
        {"name": "🚆 Train Tickets", "link": "/trains"},
        {"name": "🎟️ Events", "link": "/events"},
        {"name": "📄 My Bookings", "link": "/mybookings"},
    ]

    return render_template("dashboard.html",
                           user=session["user"],
                           services=services)


# ================= CATALOG MANAGEMENT =================

# MOVIES
movies = [
    ("Avengers", 250),
    ("Spider Man", 200),
    ("Batman", 180),
    ("Iron Man", 220),
    ("Joker", 190),
    ("Doctor Strange", 230),
    ("Fast & Furious", 210),
    ("Interstellar", 240),
]


@app.route("/movies")
def movies_page():
    if not login_required():
        return redirect("/")
    return render_template("movies.html", movies=movies)


# BUSES
buses = [
    ("Mumbai → Pune", 500),
    ("Mumbai → Nashik", 450),
    ("Mumbai → Goa", 900),
    ("Pune → Bangalore", 1200),
    ("Delhi → Jaipur", 600),
    ("Chennai → Hyderabad", 850),
    ("Surat → Ahmedabad", 300),
    ("Nagpur → Mumbai", 750),
]


@app.route("/buses")
def buses_page():
    if not login_required():
        return redirect("/")
    return render_template("buses.html", buses=buses)


# TRAINS
@app.route("/trains")
def trains():
    if not login_required():
        return redirect("/")

    trains = [
        ("Mumbai → Delhi Express", 1200),
        ("Rajdhani Express", 1500),
        ("Shatabdi Express", 1000),
        ("Duronto Express", 1300),
        ("Konkan Railway", 900),
        ("Deccan Queen", 800),
    ]

    return render_template("trains.html", trains=trains)


# EVENTS
@app.route("/events")
def events():
    if not login_required():
        return redirect("/")

    events = [
        ("Music Concert", 700),
        ("Standup Comedy Show", 500),
        ("Tech Conference", 1000),
        ("Food Festival", 400),
        ("College Fest", 300),
        ("Dance Show", 600),
    ]

    return render_template("events.html", events=events)


# ================= BOOKING (Capacity + Availability) =================
@app.route("/book/<category>/<item>/<int:price>", methods=["GET", "POST"])
def book(category, item, price):

    if not login_required():
        return redirect("/")

    if request.method == "POST":

        seats = int(request.form["seats"])
        user = session["user"]

        con = db()
        cur = con.cursor()

        cur.execute("""
            INSERT INTO bookings
            (username, category, item, seats, price)
            VALUES (?, ?, ?, ?, ?)
        """, (user, category, item, seats, price))

        con.commit()
        con.close()

        return redirect("/mybookings")

    return render_template("booking.html",
                           category=category,
                           item=item,
                           price=price)


# ================= BOOKING HISTORY =================
@app.route("/mybookings")
def mybookings():

    if not login_required():
        return redirect("/")

    user = session["user"]

    con = db()
    cur = con.cursor()
    cur.execute("SELECT * FROM bookings WHERE username=?", (user,))
    data = cur.fetchall()
    con.close()

    return render_template("mybookings.html",
                           data=data,
                           user=user)


# ================= CONTINUITY MANAGEMENT =================
@app.errorhandler(404)
def not_found(e):
    return "<h2>Page Not Found</h2>"


# ================= RUN =================
if __name__ == "__main__":
    app.run()