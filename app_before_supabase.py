
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash, jsonify
)
import sqlite3
import hashlib
from pathlib import Path
from functools import wraps

app = Flask(__name__)
app.secret_key = "smart-campus-local-demo-secret"

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "smart_campus.db"


# ---------------- DATABASE CONNECTION ----------------

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ---------------- DATABASE INITIALIZATION ----------------

def init_db():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'student'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT UNIQUE NOT NULL,
            instructor TEXT DEFAULT 'Not Assigned',
            credits INTEGER DEFAULT 3
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            UNIQUE(student_id, course_id),
            FOREIGN KEY(student_id) REFERENCES users(id),
            FOREIGN KEY(course_id) REFERENCES courses(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY(student_id) REFERENCES users(id),
            FOREIGN KEY(course_id) REFERENCES courses(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add missing course columns without deleting existing records.
    course_columns = [
        row["name"] for row in
        cursor.execute("PRAGMA table_info(courses)").fetchall()
    ]

    if "instructor" not in course_columns:
        cursor.execute("""
            ALTER TABLE courses
            ADD COLUMN instructor TEXT DEFAULT 'Not Assigned'
        """)

    if "credits" not in course_columns:
        cursor.execute("""
            ALTER TABLE courses
            ADD COLUMN credits INTEGER DEFAULT 3
        """)

    # Create admin only when it does not already exist.
    admin = cursor.execute(
        "SELECT id FROM users WHERE email = ?",
        ("admin@smartcampus.local",)
    ).fetchone()

    if not admin:
        cursor.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (?, ?, ?, ?)
        """, (
            "Campus Admin",
            "admin@smartcampus.local",
            hash_password("Campus@123"),
            "admin"
        ))

    # Prevent duplicate course codes, including in older databases
    # where the courses table may not have had a UNIQUE constraint.
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_courses_code_unique
        ON courses(code)
    """)

    # Add sample courses only when their course codes do not already exist.
    # Existing course records and instructor details are never overwritten.
    sample_courses = [
        ("Python Programming", "CS101", "Faculty A", 3),
        ("Data Structures", "CS102", "Faculty B", 4),
        ("Database Management", "CS103", "Faculty C", 3),
        ("Artificial Intelligence", "CS104", "Faculty D", 4),
        ("Computer Networks", "CS105", "Faculty E", 3)
    ]

    for course in sample_courses:
        existing_course = cursor.execute(
            "SELECT id FROM courses WHERE code = ?",
            (course[1],)
        ).fetchone()

        if existing_course is None:
            cursor.execute("""
                INSERT INTO courses (name, code, instructor, credits)
                VALUES (?, ?, ?, ?)
            """, course)

    db.commit()
    db.close()


# ---------------- LOGIN DECORATORS ----------------

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


def admin_required(function):
    @wraps(function)
    @login_required
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Administrator access required.", "danger")
            return redirect(url_for("dashboard"))
        return function(*args, **kwargs)
    return wrapper


# ---------------- HOME ----------------

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.", "danger")
            return redirect(url_for("register"))

        db = get_db()

        try:
            db.execute("""
                INSERT INTO users (name, email, password, role)
                VALUES (?, ?, ?, 'student')
            """, (name, email, hash_password(password)))

            db.commit()
            flash("Registration successful. Please login.", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("This email is already registered.", "danger")

        finally:
            db.close()

    return render_template("index.html", page="register")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = get_db()
        user = db.execute("""
            SELECT * FROM users WHERE email = ?
        """, (email,)).fetchone()
        db.close()

        if user and user["password"] == hash_password(password):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["email"] = user["email"]
            session["role"] = user["role"]

            flash("Welcome to Smart Campus!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("index.html", page="login")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()

    total_students = db.execute("""
        SELECT COUNT(*) FROM users WHERE role = 'student'
    """).fetchone()[0]

    total_courses = db.execute("""
        SELECT COUNT(*) FROM courses
    """).fetchone()[0]

    total_enrollments = db.execute("""
        SELECT COUNT(*) FROM enrollments
    """).fetchone()[0]

    total_announcements = db.execute("""
        SELECT COUNT(*) FROM announcements
    """).fetchone()[0]

    recent_announcements = db.execute("""
        SELECT * FROM announcements
        ORDER BY created_at DESC LIMIT 5
    """).fetchall()

    db.close()

    return render_template(
        "index.html",
        page="dashboard",
        total_students=total_students,
        total_courses=total_courses,
        total_enrollments=total_enrollments,
        total_announcements=total_announcements,
        announcements=recent_announcements
    )


# ---------------- COURSES ----------------

@app.route("/courses")
@login_required
def courses():
    db = get_db()

    course_list = db.execute("""
        SELECT c.*,
        (SELECT COUNT(*) FROM enrollments e
         WHERE e.course_id = c.id) AS student_count
        FROM courses c
        ORDER BY c.id
    """).fetchall()

    db.close()

    return render_template(
        "index.html",
        page="courses",
        courses=course_list
    )


# ---------------- ENROLL COURSE ----------------

@app.route("/enroll/<int:course_id>", methods=["POST"])
@login_required
def enroll(course_id):
    db = get_db()

    course = db.execute(
        "SELECT id FROM courses WHERE id = ?",
        (course_id,)
    ).fetchone()

    if not course:
        db.close()
        flash("Course not found.", "danger")
        return redirect(url_for("courses"))

    try:
        db.execute("""
            INSERT INTO enrollments (student_id, course_id)
            VALUES (?, ?)
        """, (session["user_id"], course_id))

        db.commit()
        flash("Course enrollment successful.", "success")

    except sqlite3.IntegrityError:
        flash("You are already enrolled in this course.", "warning")

    finally:
        db.close()

    return redirect(url_for("courses"))


# ---------------- MY COURSES ----------------

@app.route("/my-courses")
@login_required
def my_courses():
    db = get_db()

    enrolled_courses = db.execute("""
        SELECT c.*
        FROM courses c
        JOIN enrollments e ON c.id = e.course_id
        WHERE e.student_id = ?
        ORDER BY c.name
    """, (session["user_id"],)).fetchall()

    db.close()

    return render_template(
        "index.html",
        page="my_courses",
        courses=enrolled_courses
    )


# ---------------- ATTENDANCE ----------------

@app.route("/attendance")
@login_required
def attendance():
    db = get_db()

    if session.get("role") == "admin":
        records = db.execute("""
            SELECT a.*, u.name AS student_name,
                   c.name AS course_name
            FROM attendance a
            JOIN users u ON a.student_id = u.id
            JOIN courses c ON a.course_id = c.id
            ORDER BY a.date DESC, a.id DESC
        """).fetchall()
    else:
        records = db.execute("""
            SELECT a.*, c.name AS course_name
            FROM attendance a
            JOIN courses c ON a.course_id = c.id
            WHERE a.student_id = ?
            ORDER BY a.date DESC, a.id DESC
        """, (session["user_id"],)).fetchall()

    course_list = db.execute("""
        SELECT * FROM courses ORDER BY name
    """).fetchall()

    students = db.execute("""
        SELECT id, name FROM users
        WHERE role = 'student' ORDER BY name
    """).fetchall()

    db.close()

    return render_template(
        "index.html",
        page="attendance",
        records=records,
        courses=course_list,
        students=students
    )


# ---------------- MARK ATTENDANCE ----------------

@app.route("/admin/attendance", methods=["POST"])
@admin_required
def mark_attendance():
    student_id = request.form.get("student_id")
    course_id = request.form.get("course_id")
    date = request.form.get("date")
    status = request.form.get("status")

    if status not in ("Present", "Absent"):
        flash("Choose a valid attendance status.", "danger")
        return redirect(url_for("attendance"))

    db = get_db()

    student = db.execute(
        "SELECT id FROM users WHERE id = ? AND role = 'student'",
        (student_id,)
    ).fetchone()

    course = db.execute(
        "SELECT id FROM courses WHERE id = ?",
        (course_id,)
    ).fetchone()

    if not student or not course or not date:
        db.close()
        flash("Please provide valid attendance details.", "danger")
        return redirect(url_for("attendance"))

    db.execute("""
        INSERT INTO attendance (student_id, course_id, date, status)
        VALUES (?, ?, ?, ?)
    """, (student_id, course_id, date, status))

    db.commit()
    db.close()

    flash("Attendance saved successfully.", "success")
    return redirect(url_for("attendance"))


# ---------------- ANNOUNCEMENTS ----------------

@app.route("/announcements")
@login_required
def announcements():
    db = get_db()

    announcement_list = db.execute("""
        SELECT * FROM announcements
        ORDER BY created_at DESC
    """).fetchall()

    db.close()

    return render_template(
        "index.html",
        page="announcements",
        announcements=announcement_list
    )


# ---------------- ADD ANNOUNCEMENT ----------------

@app.route("/admin/announcements", methods=["POST"])
@admin_required
def add_announcement():
    title = request.form.get("title", "").strip()
    message = request.form.get("message", "").strip()

    if not title or not message:
        flash("Enter both title and message.", "danger")
        return redirect(url_for("announcements"))

    db = get_db()

    db.execute("""
        INSERT INTO announcements (title, message)
        VALUES (?, ?)
    """, (title, message))

    db.commit()
    db.close()

    flash("Announcement published successfully.", "success")
    return redirect(url_for("announcements"))


# ---------------- ADMIN STUDENT MANAGEMENT ----------------

@app.route("/admin/students")
@admin_required
def students():
    db = get_db()

    student_list = db.execute("""
        SELECT u.id, u.name, u.email,
        (SELECT COUNT(*) FROM enrollments e
         WHERE e.student_id = u.id) AS course_count
        FROM users u
        WHERE u.role = 'student'
        ORDER BY u.name
    """).fetchall()

    db.close()

    return render_template(
        "index.html",
        page="students",
        students=student_list
    )


# ---------------- ADMIN DELETE STUDENT ----------------

@app.route("/admin/students/delete/<int:student_id>", methods=["POST"])
@admin_required
def delete_student(student_id):
    db = get_db()

    db.execute(
        "DELETE FROM attendance WHERE student_id = ?",
        (student_id,)
    )

    db.execute(
        "DELETE FROM enrollments WHERE student_id = ?",
        (student_id,)
    )

    db.execute("""
        DELETE FROM users
        WHERE id = ? AND role = 'student'
    """, (student_id,))

    db.commit()
    db.close()

    flash("Student deleted successfully.", "success")
    return redirect(url_for("students"))


# ---------------- ADMIN ADD COURSE ----------------

@app.route("/admin/courses", methods=["POST"])
@admin_required
def add_course():
    name = request.form.get("name", "").strip()
    code = request.form.get("code", "").strip().upper()
    instructor = request.form.get("instructor", "Not Assigned").strip()
    credits = request.form.get("credits", "3")

    if not name or not code:
        flash("Course name and code are required.", "danger")
        return redirect(url_for("courses"))

    try:
        credits = int(credits)
        if credits < 1 or credits > 10:
            raise ValueError
    except ValueError:
        flash("Credits must be between 1 and 10.", "danger")
        return redirect(url_for("courses"))

    db = get_db()

    try:
        db.execute("""
            INSERT INTO courses (name, code, instructor, credits)
            VALUES (?, ?, ?, ?)
        """, (name, code, instructor, credits))

        db.commit()
        flash("Course added successfully.", "success")

    except sqlite3.IntegrityError:
        flash("This course code already exists.", "danger")

    finally:
        db.close()

    return redirect(url_for("courses"))


# ---------------- ADMIN DELETE COURSE ----------------

@app.route("/admin/courses/delete/<int:course_id>", methods=["POST"])
@admin_required
def delete_course(course_id):
    db = get_db()

    enrollment_count = db.execute("""
        SELECT COUNT(*) FROM enrollments WHERE course_id = ?
    """, (course_id,)).fetchone()[0]

    attendance_count = db.execute("""
        SELECT COUNT(*) FROM attendance WHERE course_id = ?
    """, (course_id,)).fetchone()[0]

    if enrollment_count or attendance_count:
        db.close()
        flash(
            "This course has existing records and cannot be deleted.",
            "warning"
        )
        return redirect(url_for("courses"))

    db.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    db.commit()
    db.close()

    flash("Course deleted successfully.", "success")
    return redirect(url_for("courses"))


# ---------------- ADMIN PERFORMANCE ----------------

@app.route("/admin/performance")
@admin_required
def performance():
    db = get_db()

    results = db.execute("""
        SELECT u.id, u.name, u.email,
        (SELECT COUNT(*) FROM enrollments e
         WHERE e.student_id = u.id) AS course_count,
        (SELECT COUNT(*) FROM attendance a
         WHERE a.student_id = u.id AND a.status = 'Present')
         AS present_count,
        (SELECT COUNT(*) FROM attendance a
         WHERE a.student_id = u.id) AS total_attendance
        FROM users u
        WHERE u.role = 'student'
        ORDER BY u.name
    """).fetchall()

    db.close()

    return render_template(
        "index.html",
        page="performance",
        students=results
    )


# ---------------- COURSE ANALYTICS ----------------

@app.route("/admin/course-analytics")
@admin_required
def course_analytics():
    db = get_db()

    results = db.execute("""
        SELECT c.id, c.name, c.code,
        (SELECT COUNT(*) FROM enrollments e
         WHERE e.course_id = c.id) AS enrollments,
        (SELECT COUNT(*) FROM attendance a
         WHERE a.course_id = c.id) AS total_attendance,
        (SELECT COUNT(*) FROM attendance a
         WHERE a.course_id = c.id AND a.status = 'Present')
         AS present_count
        FROM courses c
        ORDER BY c.name
    """).fetchall()

    db.close()

    return render_template(
        "index.html",
        page="course_analytics",
        courses=results
    )


# ---------------- DASHBOARD API ----------------

@app.route("/api/summary")
@login_required
def api_summary():
    db = get_db()

    course_data = db.execute("""
        SELECT c.name,
        (SELECT COUNT(*) FROM enrollments e
         WHERE e.course_id = c.id) AS total
        FROM courses c
        ORDER BY c.name
    """).fetchall()

    attendance_data = db.execute("""
        SELECT status, COUNT(*) AS total
        FROM attendance
        GROUP BY status
    """).fetchall()

    db.close()

    attendance_counts = {
        row["status"]: row["total"] for row in attendance_data
    }

    return jsonify({
        "course_names": [row["name"] for row in course_data],
        "course_enrollments": [row["total"] for row in course_data],
        "attendance_labels": ["Present", "Absent"],
        "attendance_values": [
            attendance_counts.get("Present", 0),
            attendance_counts.get("Absent", 0)
        ]
    })


# ---------------- PROFILE / DIGITAL ID ----------------

@app.route("/profile")
@login_required
def profile():
    db = get_db()

    user = db.execute("""
        SELECT id, name, email, role
        FROM users WHERE id = ?
    """, (session["user_id"],)).fetchone()

    db.close()

    if not user:
        session.clear()
        flash("Please login again.", "warning")
        return redirect(url_for("login"))

    return render_template(
        "index.html",
        page="profile",
        profile=user
    )


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
