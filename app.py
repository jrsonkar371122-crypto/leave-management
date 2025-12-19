from flask import Flask, render_template, request, redirect, session
import sqlite3, os

app = Flask(__name__)
app.secret_key = "leave_secret"
DB = "database.db"

def get_db():
    return sqlite3.connect(DB)

def init_db():
    if not os.path.exists(DB):
        db = get_db()
        with open("schema.sql") as f:
            db.executescript(f.read())
        db.commit()
        db.close()

@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))
        user = cur.fetchone()
        db.close()

        if user:
            session["uid"] = user[0]
            session["role"] = user[3]
            return redirect("/admin" if user[3]=="admin" else "/employee")
    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        db = get_db()
        db.execute(
            "INSERT INTO users (username,password,role) VALUES (?,?,?)",
            (request.form["username"], request.form["password"], "employee")
        )
        db.commit()
        db.close()
        return redirect("/")
    return render_template("register.html")

@app.route("/employee")
def employee_dashboard():
    db = get_db()
    leaves = db.execute(
        "SELECT * FROM leaves WHERE user_id=?",
        (session["uid"],)
    ).fetchall()
    db.close()
    return render_template("employee_dashboard.html", leaves=leaves)

@app.route("/apply", methods=["GET","POST"])
def apply_leave():
    if request.method == "POST":
        db = get_db()
        db.execute(
            """INSERT INTO leaves 
               (user_id,leave_type,start_date,end_date,reason)
               VALUES (?,?,?,?,?)""",
            (
                session["uid"],
                request.form["type"],
                request.form["start"],
                request.form["end"],
                request.form["reason"]
            )
        )
        db.commit()
        db.close()
        return redirect("/employee")
    return render_template("apply_leave.html")

@app.route("/admin")
def admin_dashboard():
    db = get_db()
    leaves = db.execute(
        """
        SELECT leaves.*, users.username
        FROM leaves
        JOIN users ON users.id = leaves.user_id
        """
    ).fetchall()  # show all leave requests
    db.close()
    return render_template("admin_dashboard.html", leaves=leaves)

@app.route("/update/<int:id>/<status>")
def update_leave(id, status):
    db = get_db()
    db.execute("UPDATE leaves SET status=? WHERE id=?", (status, id))
    db.commit()
    db.close()
    return redirect("/admin")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
