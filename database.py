
import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join("instance", "alumni.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    os.makedirs("instance", exist_ok=True)

    conn = get_db_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'alumni', 'student'))
        )
    """)

    # Alumni profiles
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alumni (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            department TEXT,
            batch INTEGER,
            company TEXT,
            designation TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Student profiles
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            department TEXT,
            batch INTEGER,
            current_year TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Events
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            event_date TEXT,
            venue TEXT
        )
    """)

    # Event registrations
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS event_registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            UNIQUE(user_id, event_id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (event_id) REFERENCES events(id)
        )
    """)

    # Assignment 5: Mentor profiles
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mentor_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            expertise_area TEXT NOT NULL,
            years_of_experience INTEGER DEFAULT 0,
            bio TEXT,
            max_mentees INTEGER DEFAULT 3,
            is_available INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Assignment 5: Mentorship requests
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mentorship_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mentor_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            status TEXT DEFAULT 'pending'
                CHECK(status IN ('pending', 'accepted', 'rejected')),
            response_note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (mentor_id) REFERENCES users(id),
            FOREIGN KEY (student_id) REFERENCES users(id),
            UNIQUE(mentor_id, student_id)
        )
    """)

    # Assignment 5: Job opportunities
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            posted_by INTEGER NOT NULL,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT NOT NULL,
            job_type TEXT DEFAULT 'Full-time'
                CHECK(job_type IN ('Full-time', 'Part-time', 'Internship', 'Remote')),
            description TEXT NOT NULL,
            application_info TEXT NOT NULL,
            deadline DATE,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (posted_by) REFERENCES users(id)
        )
    """)

    # Demo accounts
    demo_users = [
        ("admin", "admin123", "admin"),
        ("alumni1", "alumni123", "alumni"),
        ("student1", "student123", "student")
    ]

    for username, password, role in demo_users:
        cursor.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        )

        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO users (username, password_hash, role)
                VALUES (?, ?, ?)
            """, (
                username,
                generate_password_hash(password),
                role
            ))

    conn.commit()
    conn.close()

    print("Database initialized successfully!")


if __name__ == "__main__":
    init_db()

# ==========================================================
# MENTORSHIP MANAGEMENT DATABASE FUNCTIONS
# ==========================================================

def get_mentor_profile_by_user_id(user_id):
    conn = get_db_connection()

    profile = conn.execute(
        "SELECT * FROM mentor_profiles WHERE user_id = ?",
        (user_id,)
    ).fetchone()

    conn.close()
    return profile


def upsert_mentor_profile(user_id, expertise_area, bio, is_available):
    conn = get_db_connection()

    existing = conn.execute(
        "SELECT id FROM mentor_profiles WHERE user_id = ?",
        (user_id,)
    ).fetchone()

    if existing:
        conn.execute("""
            UPDATE mentor_profiles
            SET expertise_area = ?,
                bio = ?,
                is_available = ?
            WHERE user_id = ?
        """, (expertise_area, bio, is_available, user_id))

    else:
        conn.execute("""
            INSERT INTO mentor_profiles
            (user_id, expertise_area, bio, is_available)
            VALUES (?, ?, ?, ?)
        """, (user_id, expertise_area, bio, is_available))

    conn.commit()
    conn.close()

def get_available_mentors():
    conn = get_db_connection()
    mentors = conn.execute("""
        SELECT
            mp.*,
            COALESCE(a.name, u.username) AS name,
            COALESCE(a.email, '') AS email
        FROM mentor_profiles mp
        JOIN users u ON mp.user_id = u.id
        LEFT JOIN alumni a ON mp.user_id = a.user_id
        WHERE mp.is_available = 1
        ORDER BY mp.created_at DESC
    """).fetchall()
    conn.close()
    return mentors


def get_existing_mentorship_request(mentor_id, student_id):
    conn = get_db_connection()

    req = conn.execute("""
        SELECT *
        FROM mentorship_requests
        WHERE mentor_id = ? AND student_id = ?
    """, (mentor_id, student_id)).fetchone()

    conn.close()
    return req


def create_mentorship_request(mentor_id, student_id, message):
    conn = get_db_connection()

    conn.execute("""
        INSERT INTO mentorship_requests
        (mentor_id, student_id, message)
        VALUES (?, ?, ?)
    """, (mentor_id, student_id, message))

    conn.commit()
    conn.close()


def get_requests_for_mentor(mentor_id):
    conn = get_db_connection()
    requests = conn.execute("""
        SELECT
            mr.*,
            COALESCE(s.name, u.username) AS student_name,
            COALESCE(s.email, '') AS student_email
        FROM mentorship_requests mr
        JOIN users u ON mr.student_id = u.id
        LEFT JOIN students s ON mr.student_id = s.user_id
        WHERE mr.mentor_id = ?
        ORDER BY mr.created_at DESC
    """, (mentor_id,)).fetchall()
    conn.close()
    return requests


def get_requests_for_student(student_id):
    conn = get_db_connection()
    requests = conn.execute("""
        SELECT
            mr.*,
            COALESCE(a.name, u.username) AS mentor_name,
            COALESCE(a.email, '') AS mentor_email,
            mp.expertise_area
        FROM mentorship_requests mr
        JOIN users u ON mr.mentor_id = u.id
        LEFT JOIN alumni a ON mr.mentor_id = a.user_id
        LEFT JOIN mentor_profiles mp ON mr.mentor_id = mp.user_id
        WHERE mr.student_id = ?
        ORDER BY mr.created_at DESC
    """, (student_id,)).fetchall()
    conn.close()
    return requests


def get_mentorship_request_by_id(request_id):
    conn = get_db_connection()

    req = conn.execute(
        "SELECT * FROM mentorship_requests WHERE id = ?",
        (request_id,)
    ).fetchone()

    conn.close()
    return req


def update_mentorship_request_status(request_id, status):
    conn = get_db_connection()

    conn.execute("""
        UPDATE mentorship_requests
        SET status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (status, request_id))

    conn.commit()
    conn.close()

# ==========================================================
# JOB OPPORTUNITIES DATABASE FUNCTIONS
# ==========================================================

def create_job(posted_by, title, company, location, job_type,
               description, application_info, deadline=None):

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO jobs
        (posted_by, title, company, location, job_type,
         description, application_info, deadline, is_active)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
    """, (
        posted_by, title, company, location, job_type,
        description, application_info, deadline
    ))

    conn.commit()
    conn.close()


def get_all_active_jobs(search_keyword=None, job_type=None):
    conn = get_db_connection()

    query = """
        SELECT
            j.*,
            COALESCE(a.name, u.username) AS poster_name
        FROM jobs j
        JOIN users u ON j.posted_by = u.id
        LEFT JOIN alumni a ON j.posted_by = a.user_id
        WHERE j.is_active = 1
    """

    params = []

    if search_keyword:
        query += """
            AND (
                j.title LIKE ?
                OR j.company LIKE ?
                OR j.description LIKE ?
            )
        """
        pattern = f"%{search_keyword}%"
        params.extend([pattern, pattern, pattern])

    if job_type:
        query += " AND j.job_type = ?"
        params.append(job_type)

    query += " ORDER BY j.created_at DESC"

    jobs = conn.execute(query, params).fetchall()
    conn.close()
    return jobs

def get_job_by_id(job_id):
    conn = get_db_connection()

    job = conn.execute("""
        SELECT
            j.*,
            COALESCE(a.name, u.username) AS poster_name,
            COALESCE(a.email, '') AS poster_email
        FROM jobs j
        JOIN users u ON j.posted_by = u.id
        LEFT JOIN alumni a ON j.posted_by = a.user_id
        WHERE j.id = ?
    """, (job_id,)).fetchone()

    conn.close()
    return job

def get_jobs_by_user(user_id):

    conn = get_db_connection()

    jobs = conn.execute("""
        SELECT *
        FROM jobs
        WHERE posted_by = ?
        ORDER BY created_at DESC
    """, (user_id,)).fetchall()

    conn.close()
    return jobs


def update_job(job_id, title, company, location, job_type,
               description, application_info, deadline, is_active):

    conn = get_db_connection()

    conn.execute("""
        UPDATE jobs
        SET title = ?,
            company = ?,
            location = ?,
            job_type = ?,
            description = ?,
            application_info = ?,
            deadline = ?,
            is_active = ?
        WHERE id = ?
    """, (
        title, company, location, job_type,
        description, application_info, deadline,
        is_active, job_id
    ))

    conn.commit()
    conn.close()


def delete_job(job_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM jobs WHERE id = ?",
        (job_id,)
    )

    conn.commit()
    conn.close()