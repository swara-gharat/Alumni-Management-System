from flask import Flask, render_template, request, redirect, url_for, session, flash

from functools import wraps
from werkzeug.security import check_password_hash
from database import init_db, get_db_connection
import sqlite3
from datetime import date
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

# Development secret key. Replace before deployment.
app.secret_key = "alumni-management-dev-secret-key"

init_db()


# Check whether the user is logged in
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# Check whether the logged-in user has the required role
def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))

            if session.get("role") != required_role:
                return "Access Denied: You are not authorized.", 403

            return f(*args, **kwargs)
        return decorated_function
    return decorator


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# Authentication: Login
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(
            user["password_hash"], password
        ):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            return redirect(url_for("dashboard"))

        error = "Invalid username or password."

    return render_template("login.html", error=error)


# Registration: Alumni and Students
@app.route("/register", methods=["GET", "POST"])
def register():

    error = None

    if request.method == "POST":
        name = request.form["name"].strip()
        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]
        role = request.form["role"]

        # Validate input
        if not name or not username or not email or not password:
            error = "Please fill in all required fields."

        elif role not in ["alumni", "student"]:
            error = "Invalid account type."

        elif len(password) < 6:
            error = "Password must contain at least 6 characters."

        elif password != confirm_password:
            error = "Passwords do not match."

        else:
            conn = get_db_connection()

            try:
                # Create login account
                cursor = conn.execute("""
                    INSERT INTO users (username, password_hash, role)
                    VALUES (?, ?, ?)
                """, (
                    username,
                    generate_password_hash(password),
                    role
                ))

                user_id = cursor.lastrowid

                # Create corresponding profile
                if role == "alumni":
                    conn.execute("""
                        INSERT INTO alumni (user_id, name, email)
                        VALUES (?, ?, ?)
                    """, (user_id, name, email))

                else:
                    conn.execute("""
                        INSERT INTO students (user_id, name, email)
                        VALUES (?, ?, ?)
                    """, (user_id, name, email))

                conn.commit()
                flash("Account created successfully! Please log in.")
                return redirect(url_for("login"))

            except sqlite3.IntegrityError:
                conn.rollback()
                error = "Username or email already exists."

            finally:
                conn.close()

    return render_template("register.html", error=error)



# Protected dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "dashboard.html",
        username=session["username"],
        role=session["role"]
    )


# Authorization: Only admins can access this route
@app.route("/admin")
@role_required("admin")
def admin_panel():
    return "<h2>Admin Panel: Access granted!</h2>"


# Authentication: Logout
@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/profile", methods=["GET", "POST"])
@role_required("alumni")
def profile():

    conn = get_db_connection()

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        department = request.form["department"].strip()
        batch = request.form["batch"]
        company = request.form["company"].strip()
        designation = request.form["designation"].strip()

        if not name or not email:
            flash("Name and email are required.")
        else:
            try:
                existing = conn.execute(
                    "SELECT id FROM alumni WHERE user_id = ?",
                    (session["user_id"],)
                ).fetchone()

                if existing:
                    conn.execute("""
                        UPDATE alumni
                        SET name=?, email=?, department=?,
                            batch=?, company=?, designation=?
                        WHERE user_id=?
                    """, (
                        name, email, department, batch or None,
                        company, designation, session["user_id"]
                    ))
                else:
                    conn.execute("""
                        INSERT INTO alumni
                        (user_id, name, email, department,
                         batch, company, designation)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        session["user_id"], name, email,
                        department, batch or None,
                        company, designation
                    ))

                conn.commit()
                flash("Profile saved successfully!")

            except sqlite3.IntegrityError:
                flash("This email address is already registered.")

            return redirect(url_for("profile"))

    alumni = conn.execute(
        "SELECT * FROM alumni WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    conn.close()

    return render_template("profile.html", alumni=alumni)


# Student Profile Management
@app.route("/student-profile", methods=["GET", "POST"])
@role_required("student")
def student_profile():

    conn = get_db_connection()

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        department = request.form["department"].strip()
        batch = request.form["batch"]
        current_year = request.form["current_year"].strip()

        if not name or not email:
            flash("Name and email are required.")

        else:
            try:
                conn.execute("""
                    UPDATE students
                    SET name = ?, email = ?, department = ?,
                        batch = ?, current_year = ?
                    WHERE user_id = ?
                """, (
                    name, email, department, batch or None,
                    current_year, session["user_id"]
                ))

                conn.commit()
                flash("Student profile saved successfully!")

            except sqlite3.IntegrityError:
                flash("This email address is already registered.")

            return redirect(url_for("student_profile"))

    student = conn.execute(
        "SELECT * FROM students WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    conn.close()

    return render_template("student_profile.html", student=student)




@app.route("/search")
@login_required
def search_alumni():

    query = request.args.get("q", "").strip()
    user_type = request.args.get("type", "all")

    conn = get_db_connection()

    sql = """
        SELECT * FROM (
            SELECT name, email, department, batch,
                   company, designation, NULL AS current_year,
                   'Alumni' AS user_type
            FROM alumni

            UNION ALL

            SELECT name, email, department, batch,
                   NULL AS company, NULL AS designation,
                   current_year,
                   'Student' AS user_type
            FROM students
        ) AS directory
    """

    conditions = []
    params = []

    if query:
        search_term = f"%{query}%"

        conditions.append("""
            (name LIKE ? OR email LIKE ? OR department LIKE ?
             OR CAST(batch AS TEXT) LIKE ?
             OR company LIKE ? OR designation LIKE ?
             OR current_year LIKE ?)
        """)

        params.extend([search_term] * 7)

    if user_type == "alumni":
        conditions.append("user_type = 'Alumni'")

    elif user_type == "student":
        conditions.append("user_type = 'Student'")

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " ORDER BY name"

    directory_list = conn.execute(sql, params).fetchall()

    conn.close()

    return render_template(
        "search.html",
        directory_list=directory_list,
        query=query,
        user_type=user_type
    )


@app.route("/events", methods=["GET", "POST"])
@login_required
def events():

    conn = get_db_connection()

    if request.method == "POST":

        if session.get("role") != "admin":
            conn.close()
            return "Access Denied", 403

        title = request.form["title"].strip()
        description = request.form["description"].strip()
        event_date = request.form["event_date"]
        venue = request.form["venue"].strip()

        today = date.today().isoformat()

        if not title or not event_date or not venue:
            flash("Please fill all required fields.")

        elif event_date < date.today().isoformat():
            flash("Event date cannot be in the past.")

        else:
            conn.execute("""
        INSERT INTO events (title, description, event_date, venue)
        VALUES (?, ?, ?, ?)
        """, (title, description, event_date, venue))

        conn.commit()
        flash("Event created successfully!")

        conn.close()
        return redirect(url_for("events"))

    event_list = conn.execute("""
    SELECT * FROM events ORDER BY event_date
    """).fetchall()

    registrations = conn.execute("""
        SELECT event_id FROM event_registrations
        WHERE user_id = ?
    """, (session["user_id"],)).fetchall()

    registered_event_ids = [row["event_id"] for row in registrations]

    today = date.today().isoformat()

    upcoming_events = [
        event for event in event_list
        if event["event_date"] >= today
    ]

    past_events = [
        event for event in event_list
        if event["event_date"] < today
    ]

    conn.close()

    return render_template(
        "events.html",
        upcoming_events=upcoming_events,
        past_events=past_events,
        role=session["role"],
        registered_event_ids=registered_event_ids,
        today=today
    )

@app.route("/register-event/<int:event_id>", methods=["POST"])
@login_required
def register_event(event_id):

    if session.get("role") not in ["student", "alumni"]:
        return "Access Denied", 403

    conn = get_db_connection()

    event = conn.execute(
    "SELECT id, event_date FROM events WHERE id = ?",
    (event_id,)
).fetchone()

    if not event:
        conn.close()
        return "Event not found", 404
    if event["event_date"] < date.today().isoformat():
        conn.close()
        flash("Registration is closed for this event.")
        return redirect(url_for("events"))

    try:
        conn.execute("""
            INSERT INTO event_registrations (user_id, event_id)
            VALUES (?, ?)
        """, (session["user_id"], event_id))

        conn.commit()
        flash("Successfully registered for the event!")

    except sqlite3.IntegrityError:
        flash("You are already registered for this event.")

    conn.close()

    return redirect(url_for("events"))

if __name__ == "__main__":
    app.run(debug=True)
