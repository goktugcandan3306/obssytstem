from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = "obs-gizli-anahtar"

DB_NAME = "obs.db"


def calculate_average(midterm, final, project, presentation):
    """
    Ortalama hesabı:
    Vize %30
    Final %40
    Proje %20
    Sunum %10
    """
    return round((midterm * 0.30) + (final * 0.40) + (project * 0.20) + (presentation * 0.10), 2)


def letter_grade(avg):
    if avg >= 90:
        return "AA"
    elif avg >= 85:
        return "BA"
    elif avg >= 80:
        return "BB"
    elif avg >= 75:
        return "CB"
    elif avg >= 70:
        return "CC"
    elif avg >= 60:
        return "DC"
    elif avg >= 50:
        return "DD"
    else:
        return "FF"


def chart_json(value):
    import json
    return json.dumps(value, ensure_ascii=False)


app.jinja_env.filters["chart_json"] = chart_json


app.jinja_env.globals.update(calculate_average=calculate_average, letter_grade=letter_grade)


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        student_no TEXT,
        name TEXT,
        surname TEXT,
        department TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS teachers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        name TEXT,
        surname TEXT,
        title TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_code TEXT,
        course_name TEXT,
        teacher_id INTEGER,
        FOREIGN KEY(teacher_id) REFERENCES teachers(id)
    );

    CREATE TABLE IF NOT EXISTS enrollments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        course_id INTEGER,
        absence INTEGER DEFAULT 0,
        midterm INTEGER DEFAULT 0,
        final INTEGER DEFAULT 0,
        project INTEGER DEFAULT 0,
        presentation INTEGER DEFAULT 0,
        FOREIGN KEY(student_id) REFERENCES students(id),
        FOREIGN KEY(course_id) REFERENCES courses(id)
    );
    """)

    conn.commit()

    # Örnek veri daha önce eklenmediyse ekle
    cur.execute("SELECT COUNT(*) AS count FROM users")
    if cur.fetchone()["count"] == 0:
        admin_pass = generate_password_hash("1234")
        teacher_pass = generate_password_hash("1234")
        student_pass = generate_password_hash("1234")

        cur.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)", ("admin", admin_pass, "admin"))
        cur.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)", ("hoca", teacher_pass, "teacher"))
        teacher_user_id = cur.lastrowid
        cur.execute("INSERT INTO teachers(user_id,name,surname,title) VALUES(?,?,?,?)",
                    (teacher_user_id, "Ahmet", "Yılmaz", "Dr. Öğr. Üyesi"))
        teacher_id = cur.lastrowid

        cur.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)", ("ogrenci", student_pass, "student"))
        student_user_id = cur.lastrowid
        cur.execute("INSERT INTO students(user_id,student_no,name,surname,department) VALUES(?,?,?,?,?)",
                    (student_user_id, "2025001", "Göktuğ", "Candan", "Web Tasarım ve Kodlama"))
        student_id = cur.lastrowid

        cur.execute("INSERT INTO courses(course_code,course_name,teacher_id) VALUES(?,?,?)",
                    ("PY101", "Python Programlama", teacher_id))
        course_id = cur.lastrowid

        cur.execute("""
            INSERT INTO enrollments(student_id,course_id,absence,midterm,final,project,presentation)
            VALUES(?,?,?,?,?,?,?)
        """, (student_id, course_id, 2, 70, 80, 90, 85))

        conn.commit()

    conn.close()


def login_required(role=None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))
            if role and session.get("role") != role:
                flash("Bu sayfaya erişim yetkiniz yok.")
                return redirect(url_for("login"))
            return func(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            if user["role"] == "student":
                return redirect(url_for("student_dashboard"))
            elif user["role"] == "teacher":
                return redirect(url_for("teacher_dashboard"))
            elif user["role"] == "admin":
                return redirect(url_for("admin_dashboard", page="dashboard"))

        flash("Kullanıcı adı veya şifre hatalı.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- ÖĞRENCİ ----------------

@app.route("/student/dashboard")
@login_required("student")
def student_dashboard():
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE user_id = ?", (session["user_id"],)).fetchone()

    courses = conn.execute("""
        SELECT e.id AS enrollment_id, c.course_code, c.course_name, e.absence,
               e.midterm, e.final, e.project, e.presentation
        FROM enrollments e
        JOIN courses c ON e.course_id = c.id
        WHERE e.student_id = ?
    """, (student["id"],)).fetchall()

    conn.close()
    return render_template("student_dashboard.html", student=student, courses=courses)


@app.route("/student/course/<int:enrollment_id>")
@login_required("student")
def student_course(enrollment_id):
    conn = get_db()
    data = conn.execute("""
        SELECT c.course_code, c.course_name, e.absence,
               e.midterm, e.final, e.project, e.presentation
        FROM enrollments e
        JOIN courses c ON e.course_id = c.id
        WHERE e.id = ?
    """, (enrollment_id,)).fetchone()
    conn.close()
    return render_template("student_course.html", data=data)


@app.route("/student/transcript")
@login_required("student")
def student_transcript():
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE user_id = ?", (session["user_id"],)).fetchone()

    courses = conn.execute("""
        SELECT c.course_code, c.course_name, e.absence,
               e.midterm, e.final, e.project, e.presentation
        FROM enrollments e
        JOIN courses c ON e.course_id = c.id
        WHERE e.student_id = ?
    """, (student["id"],)).fetchall()

    conn.close()
    return render_template("transcript.html", student=student, courses=courses)


# ---------------- AKADEMİSYEN ----------------

@app.route("/teacher/dashboard")
@login_required("teacher")
def teacher_dashboard():
    conn = get_db()
    teacher = conn.execute("SELECT * FROM teachers WHERE user_id = ?", (session["user_id"],)).fetchone()

    courses = conn.execute("""
        SELECT * FROM courses WHERE teacher_id = ?
    """, (teacher["id"],)).fetchall()

    conn.close()
    return render_template("teacher_dashboard.html", teacher=teacher, courses=courses)


@app.route("/teacher/course/<int:course_id>")
@login_required("teacher")
def teacher_course(course_id):
    conn = get_db()
    course = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()

    students = conn.execute("""
        SELECT e.id AS enrollment_id, s.id AS student_id, s.student_no, s.name, s.surname,
               e.absence, e.midterm, e.final, e.project, e.presentation
        FROM enrollments e
        JOIN students s ON e.student_id = s.id
        WHERE e.course_id = ?
    """, (course_id,)).fetchall()

    conn.close()
    return render_template("teacher_course.html", course=course, students=students)


@app.route("/teacher/update-grade/<int:enrollment_id>", methods=["POST"])
@login_required("teacher")
def update_grade(enrollment_id):
    absence = request.form["absence"]
    midterm = request.form["midterm"]
    final = request.form["final"]
    project = request.form["project"]
    presentation = request.form["presentation"]

    conn = get_db()
    conn.execute("""
        UPDATE enrollments
        SET absence=?, midterm=?, final=?, project=?, presentation=?
        WHERE id=?
    """, (absence, midterm, final, project, presentation, enrollment_id))
    conn.commit()
    conn.close()

    flash("Notlar güncellendi.")
    return redirect(request.referrer)


@app.route("/teacher/student/<int:student_id>")
@login_required("teacher")
def teacher_student_page(student_id):
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()

    courses = conn.execute("""
        SELECT e.id AS enrollment_id, c.course_code, c.course_name, e.absence,
               e.midterm, e.final, e.project, e.presentation
        FROM enrollments e
        JOIN courses c ON e.course_id = c.id
        WHERE e.student_id = ?
    """, (student_id,)).fetchall()

    conn.close()
    return render_template("student_dashboard.html", student=student, courses=courses)


# ---------------- ADMIN ----------------

@app.route("/admin/dashboard")
@app.route("/admin/<page>")
@login_required("admin")
def admin_dashboard(page="dashboard"):
    if page not in ["dashboard", "users", "courses"]:
        page = "dashboard"

    conn = get_db()
    students = conn.execute("SELECT * FROM students").fetchall()
    teachers = conn.execute("SELECT * FROM teachers").fetchall()

    courses = conn.execute("""
        SELECT c.*, t.name AS teacher_name, t.surname AS teacher_surname
        FROM courses c
        LEFT JOIN teachers t ON c.teacher_id = t.id
    """).fetchall()

    enrollments = conn.execute("""
        SELECT e.id, s.student_no, s.name, s.surname,
               c.course_code, c.course_name, e.absence,
               e.midterm, e.final, e.project, e.presentation
        FROM enrollments e
        JOIN students s ON e.student_id = s.id
        JOIN courses c ON e.course_id = c.id
        ORDER BY e.id DESC
    """).fetchall()

    conn.close()
    return render_template(
        "admin_dashboard.html",
        page=page,
        students=students,
        teachers=teachers,
        courses=courses,
        enrollments=enrollments
    )


@app.route("/admin/add-student", methods=["POST"])
@login_required("admin")
def add_student():
    username = request.form["username"]
    password = generate_password_hash(request.form["password"])
    student_no = request.form["student_no"]
    name = request.form["name"]
    surname = request.form["surname"]
    department = request.form["department"]

    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)", (username, password, "student"))
        user_id = cur.lastrowid
        cur.execute("""
            INSERT INTO students(user_id,student_no,name,surname,department)
            VALUES(?,?,?,?,?)
        """, (user_id, student_no, name, surname, department))
        conn.commit()
        flash("Öğrenci eklendi.")
    except sqlite3.IntegrityError:
        flash("Bu kullanıcı adı zaten var.")
    finally:
        conn.close()

    return redirect(url_for("admin_dashboard", page="users"))


@app.route("/admin/add-teacher", methods=["POST"])
@login_required("admin")
def add_teacher():
    username = request.form["username"]
    password = generate_password_hash(request.form["password"])
    name = request.form["name"]
    surname = request.form["surname"]
    title = request.form["title"]

    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)", (username, password, "teacher"))
        user_id = cur.lastrowid
        cur.execute("""
            INSERT INTO teachers(user_id,name,surname,title)
            VALUES(?,?,?,?)
        """, (user_id, name, surname, title))
        conn.commit()
        flash("Akademisyen eklendi.")
    except sqlite3.IntegrityError:
        flash("Bu kullanıcı adı zaten var.")
    finally:
        conn.close()

    return redirect(url_for("admin_dashboard", page="users"))


@app.route("/admin/add-course", methods=["POST"])
@login_required("admin")
def add_course():
    course_code = request.form["course_code"]
    course_name = request.form["course_name"]
    teacher_id = request.form["teacher_id"]

    conn = get_db()
    conn.execute("""
        INSERT INTO courses(course_code,course_name,teacher_id)
        VALUES(?,?,?)
    """, (course_code, course_name, teacher_id))
    conn.commit()
    conn.close()

    flash("Ders eklendi ve hocaya atandı.")
    return redirect(url_for("admin_dashboard", page="courses"))


@app.route("/admin/enroll-student", methods=["POST"])
@login_required("admin")
def enroll_student():
    student_id = request.form["student_id"]
    course_id = request.form["course_id"]

    conn = get_db()
    existing = conn.execute("""
        SELECT id FROM enrollments
        WHERE student_id = ? AND course_id = ?
    """, (student_id, course_id)).fetchone()

    if existing:
        flash("Bu öğrenci zaten bu derse kayıtlı.")
    else:
        conn.execute("""
            INSERT INTO enrollments(student_id,course_id,absence,midterm,final,project,presentation)
            VALUES(?,?,0,0,0,0,0)
        """, (student_id, course_id))
        conn.commit()
        flash("Öğrenci derse kaydedildi.")

    conn.close()
    return redirect(url_for("admin_dashboard", page="courses"))


@app.route("/admin/delete-student/<int:student_id>", methods=["POST"])
@login_required("admin")
def delete_student(student_id):
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()

    if student:
        conn.execute("DELETE FROM enrollments WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.execute("DELETE FROM users WHERE id = ?", (student["user_id"],))
        conn.commit()
        flash("Öğrenci silindi.")
    else:
        flash("Öğrenci bulunamadı.")

    conn.close()
    return redirect(url_for("admin_dashboard", page="users"))


@app.route("/admin/delete-teacher/<int:teacher_id>", methods=["POST"])
@login_required("admin")
def delete_teacher(teacher_id):
    conn = get_db()
    teacher = conn.execute("SELECT * FROM teachers WHERE id = ?", (teacher_id,)).fetchone()

    if teacher:
        courses = conn.execute("SELECT id FROM courses WHERE teacher_id = ?", (teacher_id,)).fetchall()
        for course in courses:
            conn.execute("DELETE FROM enrollments WHERE course_id = ?", (course["id"],))

        conn.execute("DELETE FROM courses WHERE teacher_id = ?", (teacher_id,))
        conn.execute("DELETE FROM teachers WHERE id = ?", (teacher_id,))
        conn.execute("DELETE FROM users WHERE id = ?", (teacher["user_id"],))
        conn.commit()
        flash("Akademisyen ve ona bağlı dersler silindi.")
    else:
        flash("Akademisyen bulunamadı.")

    conn.close()
    return redirect(url_for("admin_dashboard", page="users"))


@app.route("/admin/delete-course/<int:course_id>", methods=["POST"])
@login_required("admin")
def delete_course(course_id):
    conn = get_db()
    conn.execute("DELETE FROM enrollments WHERE course_id = ?", (course_id,))
    conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    conn.commit()
    conn.close()
    flash("Ders ve bu derse ait kayıtlar silindi.")
    return redirect(url_for("admin_dashboard", page="courses"))


@app.route("/admin/delete-enrollment/<int:enrollment_id>", methods=["POST"])
@login_required("admin")
def delete_enrollment(enrollment_id):
    conn = get_db()
    conn.execute("DELETE FROM enrollments WHERE id = ?", (enrollment_id,))
    conn.commit()
    conn.close()
    flash("Öğrencinin ders kaydı silindi.")
    return redirect(url_for("admin_dashboard", page="courses"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
