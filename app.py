
import os
import hashlib
from pathlib import Path
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash, jsonify
)
from dotenv import load_dotenv
from supabase import create_client
from werkzeug.security import generate_password_hash, check_password_hash

# ---------------- CONFIGURATION ----------------

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
    raise RuntimeError("Supabase credentials are missing in .env")

supabase = create_client(SUPABASE_URL, SUPABASE_SECRET_KEY)

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing in .env")


# ---------------- DATABASE HELPERS ----------------

def get_records(table, columns="*"):
    result = supabase.table(table).select(columns).execute()
    return result.data or []


def get_record(table, record_id, columns="*"):
    result = (
        supabase.table(table)
        .select(columns)
        .eq("id", record_id)
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None


def get_count(table, filters=None):
    query = supabase.table(table).select("id", count="exact")

    if filters:
        for column, value in filters.items():
            query = query.eq(column, value)

    result = query.execute()
    return result.count or 0


def hash_password(password):
    return generate_password_hash(password)


def verify_password(stored_password, entered_password):
    # Support existing SHA-256 passwords from the SQLite database.
    legacy_hash = hashlib.sha256(
        entered_password.encode()
    ).hexdigest()

    if stored_password == legacy_hash:
        return True, True

    try:
        return check_password_hash(
            stored_password, entered_password
        ), False
    except (ValueError, TypeError):
        return False, False


def current_user():
    if "user_id" not in session:
        return None
    return get_record(
        "users",
        session["user_id"],
        "id,name,email,role"
    )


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

        try:
            supabase.table("users").insert({
                "name": name,
                "email": email,
                "password": hash_password(password),
                "role": "student"
            }).execute()

            flash("Registration successful. Please login.", "success")
            return redirect(url_for("login"))

        except Exception:
            flash("This email may already be registered. Please try another.", "danger")

    return render_template("index.html", page="register")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        try:
            result = (
                supabase.table("users")
                .select("*")
                .eq("email", email)
                .limit(1)
                .execute()
            )

            user = result.data[0] if result.data else None

            if user:
                valid, is_legacy = verify_password(
                    user["password"], password
                )

                if valid:
                    # Upgrade old SHA-256 hashes after successful login.
                    if is_legacy:
                        supabase.table("users").update({
                            "password": hash_password(password)
                        }).eq("id", user["id"]).execute()

                    session.clear()
                    session["user_id"] = user["id"]
                    session["name"] = user["name"]
                    session["email"] = user["email"]
                    session["role"] = user["role"]

                    flash("Welcome to Smart Campus!", "success")
                    return redirect(url_for("dashboard"))

        except Exception:
            flash("Unable to connect to the database. Please try again.", "danger")
            return render_template("index.html", page="login")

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
    total_students = get_count(
        "users", {"role": "student"}
    )
    total_courses = get_count("courses")
    total_enrollments = get_count("enrollments")
    total_announcements = get_count("announcements")

    recent_announcements = (
        supabase.table("announcements")
        .select("*")
        .order("created_at", desc=True)
        .limit(5)
        .execute()
        .data or []
    )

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
    course_list = get_records("courses")

    enrollments = get_records("enrollments")

    for course in course_list:
        course["student_count"] = sum(
            1 for enrollment in enrollments
            if enrollment["course_id"] == course["id"]
        )

    course_list.sort(key=lambda item: item["id"])

    return render_template(
        "index.html",
        page="courses",
        courses=course_list
    )


# ---------------- ENROLL COURSE ----------------

@app.route("/enroll/<int:course_id>", methods=["POST"])
@login_required
def enroll(course_id):
    course = get_record("courses", course_id, "id")

    if not course:
        flash("Course not found.", "danger")
        return redirect(url_for("courses"))

    try:
        supabase.table("enrollments").insert({
            "student_id": session["user_id"],
            "course_id": course_id
        }).execute()

        flash("Course enrollment successful.", "success")

    except Exception:
        flash("You may already be enrolled in this course.", "warning")

    return redirect(url_for("courses"))


# ---------------- MY COURSES ----------------

@app.route("/my-courses")
@login_required
def my_courses():
    enrollments = (
        supabase.table("enrollments")
        .select("course_id")
        .eq("student_id", session["user_id"])
        .execute()
        .data or []
    )

    course_ids = {
        item["course_id"] for item in enrollments
    }

    enrolled_courses = [
        course for course in get_records("courses")
        if course["id"] in course_ids
    ]

    enrolled_courses.sort(key=lambda item: item["name"])

    return render_template(
        "index.html",
        page="my_courses",
        courses=enrolled_courses
    )


# ---------------- ATTENDANCE ----------------

@app.route("/attendance")
@login_required
def attendance():
    records = get_records("attendance")
    course_list = get_records("courses")

    students = [
        user for user in get_records("users", "id,name,role")
        if user["role"] == "student"
    ]

    courses_by_id = {
        course["id"]: course["name"]
        for course in course_list
    }

    users_by_id = {
        user["id"]: user["name"]
        for user in students
    }

    if session.get("role") == "admin":
        for record in records:
            record["student_name"] = users_by_id.get(
                record["student_id"], "Unknown"
            )
            record["course_name"] = courses_by_id.get(
                record["course_id"], "Unknown"
            )
    else:
        records = [
            record for record in records
            if record["student_id"] == session["user_id"]
        ]

        for record in records:
            record["course_name"] = courses_by_id.get(
                record["course_id"], "Unknown"
            )

    records.sort(
        key=lambda item: (item["date"], item["id"]),
        reverse=True
    )
    course_list.sort(key=lambda item: item["name"])
    students.sort(key=lambda item: item["name"])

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
    student_id = request.form.get("student_id", type=int)
    course_id = request.form.get("course_id", type=int)
    attendance_date = request.form.get("date")
    status = request.form.get("status")

    if status not in ("Present", "Absent"):
        flash("Choose a valid attendance status.", "danger")
        return redirect(url_for("attendance"))

    student = get_record("users", student_id) if student_id else None
    course = get_record("courses", course_id) if course_id else None

    if (
        not student
        or student["role"] != "student"
        or not course
        or not attendance_date
    ):
        flash("Please provide valid attendance details.", "danger")
        return redirect(url_for("attendance"))

    try:
        supabase.table("attendance").insert({
            "student_id": student_id,
            "course_id": course_id,
            "date": attendance_date,
            "status": status
        }).execute()

        flash("Attendance saved successfully.", "success")

    except Exception:
        flash("Unable to save attendance.", "danger")

    return redirect(url_for("attendance"))


# ---------------- ANNOUNCEMENTS ----------------

@app.route("/announcements")
@login_required
def announcements():
    announcement_list = (
        supabase.table("announcements")
        .select("*")
        .order("created_at", desc=True)
        .execute()
        .data or []
    )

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

    try:
        supabase.table("announcements").insert({
            "title": title,
            "message": message
        }).execute()

        flash("Announcement published successfully.", "success")

    except Exception:
        flash("Unable to publish announcement.", "danger")

    return redirect(url_for("announcements"))


# ---------------- ADMIN STUDENT MANAGEMENT ----------------

@app.route("/admin/students")
@admin_required
def students():
    student_list = [
        user for user in get_records("users", "id,name,email,role")
        if user["role"] == "student"
    ]

    enrollments = get_records("enrollments")

    for student in student_list:
        student["course_count"] = sum(
            1 for enrollment in enrollments
            if enrollment["student_id"] == student["id"]
        )

    student_list.sort(key=lambda item: item["name"])

    return render_template(
        "index.html",
        page="students",
        students=student_list
    )


# ---------------- ADMIN DELETE STUDENT ----------------

@app.route("/admin/students/delete/<int:student_id>", methods=["POST"])
@admin_required
def delete_student(student_id):
    student = get_record("users", student_id, "id,role")

    if not student or student["role"] != "student":
        flash("Student not found.", "danger")
        return redirect(url_for("students"))

    try:
        supabase.table("attendance").delete().eq(
            "student_id", student_id
        ).execute()

        supabase.table("enrollments").delete().eq(
            "student_id", student_id
        ).execute()

        supabase.table("users").delete().eq(
            "id", student_id
        ).execute()

        flash("Student deleted successfully.", "success")

    except Exception:
        flash("Unable to delete student.", "danger")

    return redirect(url_for("students"))


# ---------------- ADMIN ADD COURSE ----------------

@app.route("/admin/courses", methods=["POST"])
@admin_required
def add_course():
    name = request.form.get("name", "").strip()
    code = request.form.get("code", "").strip().upper()
    instructor = request.form.get(
        "instructor", "Not Assigned"
    ).strip()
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

    try:
        supabase.table("courses").insert({
            "name": name,
            "code": code,
            "instructor": instructor,
            "credits": credits
        }).execute()

        flash("Course added successfully.", "success")

    except Exception:
        flash("This course code may already exist.", "danger")

    return redirect(url_for("courses"))


# ---------------- ADMIN DELETE COURSE ----------------

@app.route("/admin/courses/delete/<int:course_id>", methods=["POST"])
@admin_required
def delete_course(course_id):
    enrollment_count = get_count(
        "enrollments", {"course_id": course_id}
    )
    attendance_count = get_count(
        "attendance", {"course_id": course_id}
    )

    if enrollment_count or attendance_count:
        flash(
            "This course has existing records and cannot be deleted.",
            "warning"
        )
        return redirect(url_for("courses"))

    try:
        supabase.table("courses").delete().eq(
            "id", course_id
        ).execute()

        flash("Course deleted successfully.", "success")

    except Exception:
        flash("Unable to delete course.", "danger")

    return redirect(url_for("courses"))


# ---------------- ADMIN PERFORMANCE ----------------

@app.route("/admin/performance")
@admin_required
def performance():
    student_list = [
        user for user in get_records("users", "id,name,email,role")
        if user["role"] == "student"
    ]

    enrollments = get_records("enrollments")
    attendance_records = get_records("attendance")

    for student in student_list:
        student_id = student["id"]

        student["course_count"] = sum(
            1 for item in enrollments
            if item["student_id"] == student_id
        )

        student["present_count"] = sum(
            1 for item in attendance_records
            if item["student_id"] == student_id
            and item["status"] == "Present"
        )

        student["total_attendance"] = sum(
            1 for item in attendance_records
            if item["student_id"] == student_id
        )

    student_list.sort(key=lambda item: item["name"])

    return render_template(
        "index.html",
        page="performance",
        students=student_list
    )


# ---------------- COURSE ANALYTICS ----------------

@app.route("/admin/course-analytics")
@admin_required
def course_analytics():
    course_list = get_records("courses")
    enrollments = get_records("enrollments")
    attendance_records = get_records("attendance")

    for course in course_list:
        course_id = course["id"]

        course["enrollments"] = sum(
            1 for item in enrollments
            if item["course_id"] == course_id
        )

        course["total_attendance"] = sum(
            1 for item in attendance_records
            if item["course_id"] == course_id
        )

        course["present_count"] = sum(
            1 for item in attendance_records
            if item["course_id"] == course_id
            and item["status"] == "Present"
        )

    course_list.sort(key=lambda item: item["name"])

    return render_template(
        "index.html",
        page="course_analytics",
        courses=course_list
    )


# ---------------- DASHBOARD API ----------------

@app.route("/api/summary")
@login_required
def api_summary():
    course_list = get_records("courses")
    enrollments = get_records("enrollments")
    attendance_records = get_records("attendance")

    course_list.sort(key=lambda item: item["name"])

    course_names = []
    course_enrollments = []

    for course in course_list:
        course_names.append(course["name"])

        count = sum(
            1 for item in enrollments
            if item["course_id"] == course["id"]
        )
        course_enrollments.append(count)

    attendance_counts = {
        "Present": 0,
        "Absent": 0
    }

    for record in attendance_records:
        if record["status"] in attendance_counts:
            attendance_counts[record["status"]] += 1

    return jsonify({
        "course_names": course_names,
        "course_enrollments": course_enrollments,
        "attendance_labels": ["Present", "Absent"],
        "attendance_values": [
            attendance_counts["Present"],
            attendance_counts["Absent"]
        ]
    })


# ---------------- PROFILE / DIGITAL ID ----------------

@app.route("/profile")
@login_required
def profile():
    user = current_user()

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
    app.run(host="127.0.0.1", port=5000, debug=True)
