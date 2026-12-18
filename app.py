from flask import Flask, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "change-this-development-secret"

def get_db():
    conn = sqlite3.connect("students.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return """
    <h1>Student Management Portal</h1>
    <a href='/register'>Register</a><br><br>
    <a href='/login'>Login</a><br><br>
    <a href='/health'>Health Check</a>
    """

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or not email or len(password) < 8:
            return "Enter valid details. Password must be at least 8 characters."

        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO students (name, email, password) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(password))
            )
            conn.commit()
            return redirect("/login")
        except sqlite3.IntegrityError:
            return "Email already registered."
        finally:
            conn.close()

    return """
    <h2>Student Registration</h2>
    <form method="POST">
        Name: <input name="name" required><br><br>
        Email: <input type="email" name="email" required><br><br>
        Password: <input type="password" name="password" minlength="8" required><br><br>
        <button type="submit">Register</button>
    </form>
    <a href="/">Home</a>
    """

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db()
        student = conn.execute(
            "SELECT * FROM students WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if student and check_password_hash(student["password"], password):
            session.clear()
            session["student_id"] = student["id"]
            return redirect("/dashboard")

        return "Invalid email or password."

    return """
    <h2>Student Login</h2>
    <form method="POST">
        Email: <input type="email" name="email" required><br><br>
        Password: <input type="password" name="password" required><br><br>
        <button type="submit">Login</button>
    </form>
    <a href="/">Home</a>
    """

@app.route("/dashboard")
def dashboard():
    if "student_id" not in session:
        return redirect("/login")

    conn = get_db()
    student = conn.execute(
        "SELECT name, email FROM students WHERE id = ?",
        (session["student_id"],)
    ).fetchone()
    conn.close()

    if not student:
        session.clear()
        return redirect("/login")

    return f"""
    <h1>Welcome, {student['name']}!</h1>
    <p>Email: {student['email']}</p>
    <h3>Student Dashboard</h3>
    <a href="/logout">Logout</a>
    """

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/health")
def health():
    return {"status": "healthy"}, 200

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
# webhook test
