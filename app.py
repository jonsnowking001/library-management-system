"""
app.py
------
Flask Web Application — Library Book Issue & Return System
Backed by SQLite database via SQLAlchemy.
Run: python app.py
"""

import os
import re
from functools import wraps
from datetime import date, timedelta
import click
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_wtf.csrf import CSRFProtect, CSRFError
from sqlalchemy.exc import IntegrityError
from db_models import (
    db, BookDB, StudentDB, BorrowRecordDB, AdminDB,
    LOAN_PERIOD_DAYS, MAX_BORROW_LIMIT, FINE_PER_DAY
)

# Load environment variables from .env if present
load_dotenv()

app = Flask(__name__)

# ── Environment & Security Configuration ───────────────────────────
flask_env = os.environ.get("FLASK_ENV", "production").lower()
debug_env = os.environ.get("FLASK_DEBUG", "0").lower() in ("1", "true", "yes")

# In production mode, debug mode must NEVER be active
debug_mode = debug_env if flask_env != "production" else False

secret_key = os.environ.get("SECRET_KEY")
if not secret_key:
    if flask_env == "production" and not debug_env:
        raise RuntimeError(
            "CRITICAL SECURITY CONFIGURATION ERROR: SECRET_KEY environment variable is not set. "
            "Production startup aborted to protect application and session data."
        )
    # Generate ephemeral key strictly for development if none configured
    import secrets
    secret_key = secrets.token_hex(32)

app.config["SECRET_KEY"] = secret_key

# Database Config: SQLite file saved inside instance or configured via DATABASE_URL
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///library.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Session Cookie Security
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("SESSION_COOKIE_SECURE", "0").lower() in ("1", "true", "yes")
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=4)

db.init_app(app)
csrf = CSRFProtect(app)


# ═══════════════════════════════════════════════
#  SECURITY & ERROR HANDLERS
# ═══════════════════════════════════════════════
@app.errorhandler(CSRFError)
def handle_csrf_error(e):
    flash("Session security token expired or invalid. Please try again.", "error")
    return redirect(request.referrer or url_for("login"))


def login_required(f):
    """Require an authenticated administrator session for protected routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("admin_id"):
            flash("Please sign in to access the Library Management System.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# ═══════════════════════════════════════════════
#  AUTHENTICATION ROUTES
# ═══════════════════════════════════════════════
@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("admin_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Invalid username or password.", "error")
            return redirect(url_for("login"))

        admin = AdminDB.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            # Regenerate session to prevent session fixation while
            # preserving the CSRF token secret (Flask-WTF stores it
            # in the session under 'csrf_token').
            csrf_secret = session.get("csrf_token")
            session.clear()
            if csrf_secret:
                session["csrf_token"] = csrf_secret
            session.permanent = True
            session["admin_id"] = admin.id
            session["admin_username"] = admin.username
            flash(f"Welcome back, {admin.username}.", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("login"))


# ═══════════════════════════════════════════════
#  COLLISION-SAFE ID GENERATORS
# ═══════════════════════════════════════════════
def next_book_id():
    """Generates next Book ID (B001, B002, ...) avoiding collisions."""
    books = BookDB.query.with_entities(BookDB.book_id).all()
    max_num = 0
    for (bid,) in books:
        if bid:
            match = re.search(r"(\d+)$", bid)
            if match:
                max_num = max(max_num, int(match.group(1)))
    last_pk = db.session.query(db.func.max(BookDB.id)).scalar() or 0
    num = max(max_num, last_pk) + 1
    while BookDB.query.filter_by(book_id=f"B{num:03d}").first() is not None:
        num += 1
    return f"B{num:03d}"


def next_student_id():
    """Generates next Student ID (S001, S002, ...) avoiding collisions."""
    students = StudentDB.query.with_entities(StudentDB.student_id).all()
    max_num = 0
    for (sid,) in students:
        if sid:
            match = re.search(r"(\d+)$", sid)
            if match:
                max_num = max(max_num, int(match.group(1)))
    last_pk = db.session.query(db.func.max(StudentDB.id)).scalar() or 0
    num = max(max_num, last_pk) + 1
    while StudentDB.query.filter_by(student_id=f"S{num:03d}").first() is not None:
        num += 1
    return f"S{num:03d}"


def next_record_id():
    """Generates next Borrow Record ID (R0001, R0002, ...) avoiding collisions."""
    records = BorrowRecordDB.query.with_entities(BorrowRecordDB.record_id).all()
    max_num = 0
    for (rid,) in records:
        if rid:
            match = re.search(r"(\d+)$", rid)
            if match:
                max_num = max(max_num, int(match.group(1)))
    last_pk = db.session.query(db.func.max(BorrowRecordDB.id)).scalar() or 0
    num = max(max_num, last_pk) + 1
    while BorrowRecordDB.query.filter_by(record_id=f"R{num:04d}").first() is not None:
        num += 1
    return f"R{num:04d}"


# ═══════════════════════════════════════════════
#  SEED DATA (runs once if DB is empty)
# ═══════════════════════════════════════════════
def seed_if_empty():
    if BookDB.query.count() > 0:
        return  # Already seeded

    sample_books = [
        ("Python Programming",           "Guido van Rossum",    "Technology",   3),
        ("Data Structures & Algorithms", "Thomas H. Cormen",    "Computer Sci", 2),
        ("Clean Code",                   "Robert C. Martin",    "Technology",   2),
        ("The Great Gatsby",             "F. Scott Fitzgerald", "Fiction",      4),
        ("To Kill a Mockingbird",        "Harper Lee",          "Fiction",      3),
        ("A Brief History of Time",      "Stephen Hawking",     "Science",      2),
        ("Sapiens",                      "Yuval Noah Harari",   "History",      3),
        ("Database Management",          "Ramez Elmasri",       "Computer Sci", 2),
        ("Operating Systems",            "Abraham Silberschatz","Computer Sci", 2),
        ("Introduction to AI",           "Stuart Russell",      "Technology",   1),
    ]

    sample_students = [
        ("Aarav Sharma",   "CS2024001", "Computer Science"),
        ("Priya Patel",    "CS2024002", "Computer Science"),
        ("Rohit Verma",    "EC2024003", "Electronics"),
        ("Sneha Nair",     "ME2024004", "Mechanical"),
        ("Arjun Kumar",    "CS2024005", "Computer Science"),
        ("Divya Reddy",    "IT2024006", "Information Tech"),
        ("Kabir Singh",    "EC2024007", "Electronics"),
        ("Meera Iyer",     "CS2024008", "Computer Science"),
    ]

    try:
        for i, (title, author, genre, copies) in enumerate(sample_books, 1):
            b = BookDB(book_id=f"B{i:03d}", title=title, author=author,
                       genre=genre, total_copies=copies, available_copies=copies)
            db.session.add(b)

        for i, (name, roll, branch) in enumerate(sample_students, 1):
            s = StudentDB(student_id=f"S{i:03d}", name=name,
                          roll_number=roll, branch=branch)
            db.session.add(s)

        db.session.commit()
        print("  ✔  Database seeded with sample data.")
    except Exception as e:
        db.session.rollback()
        print(f"  ✖  Failed to seed database: {e}")


# ═══════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════
def get_stats():
    total_books    = BookDB.query.count()
    total_students = StudentDB.query.count()
    active_records = BorrowRecordDB.query.filter_by(is_returned=False).all()
    today          = date.today()
    overdue        = [r for r in active_records if r.due_date < today]
    total_fine     = db.session.query(
        db.func.sum(BorrowRecordDB.fine_amount)
    ).filter_by(is_returned=True).scalar() or 0.0
    copies_out     = db.session.query(
        db.func.sum(BookDB.total_copies - BookDB.available_copies)
    ).scalar() or 0

    return {
        "Total Books (Titles)" : total_books,
        "Total Students"       : total_students,
        "Active Borrows"       : len(active_records),
        "Overdue Books"        : len(overdue),
        "Total Transactions"   : BorrowRecordDB.query.count(),
        "Copies Currently Out" : copies_out,
        "Total Fines Assessed" : f"₹{total_fine:.2f}",
    }


# ═══════════════════════════════════════════════
#  DASHBOARD
# ═══════════════════════════════════════════════
@app.route("/")
@login_required
def dashboard():
    stats = get_stats()
    recent_records = BorrowRecordDB.query.order_by(BorrowRecordDB.id.desc()).limit(5).all()

    recent_activity = []
    for r in recent_records:
        recent_activity.append({
            "record"      : r,
            "book_title"  : r.book.title  if r.book    else "Unknown",
            "student_name": r.student.name if r.student else "Unknown",
        })

    return render_template(
        "dashboard.html",
        stats          = stats,
        recent_activity= recent_activity,
        total_books    = stats["Total Books (Titles)"],
        total_students = stats["Total Students"],
        active_borrows = stats["Active Borrows"],
        overdue_count  = stats["Overdue Books"],
    )


# ═══════════════════════════════════════════════
#  BOOK ROUTES
# ═══════════════════════════════════════════════
@app.route("/books")
@login_required
def books_page():
    keyword     = request.args.get("search", "").strip()
    filter_type = request.args.get("filter", "all")

    query = BookDB.query
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            (BookDB.title.ilike(like)) | (BookDB.author.ilike(like))
        )
    if filter_type == "available":
        query = query.filter(BookDB.available_copies > 0)
    elif filter_type == "issued":
        query = query.filter(BookDB.available_copies < BookDB.total_copies)

    book_list = query.order_by(BookDB.id).all()
    return render_template("books.html", books=book_list,
                           keyword=keyword, filter_type=filter_type)


@app.route("/books/add", methods=["GET", "POST"])
@login_required
def add_book():
    if request.method == "POST":
        title  = request.form.get("title",  "").strip()
        author = request.form.get("author", "").strip()
        genre  = request.form.get("genre",  "").strip()
        copies_raw = request.form.get("copies", "").strip()

        # Input Validation
        if not title or not author or not genre:
            flash("Book title, author, and genre are required.", "error")
            return redirect(url_for("add_book"))

        if len(title) > 200:
            flash("Book title cannot exceed 200 characters.", "error")
            return redirect(url_for("add_book"))

        if len(author) > 200:
            flash("Author name cannot exceed 200 characters.", "error")
            return redirect(url_for("add_book"))

        if len(genre) > 100:
            flash("Genre cannot exceed 100 characters.", "error")
            return redirect(url_for("add_book"))

        try:
            copies = int(copies_raw)
        except (ValueError, TypeError):
            flash("Number of copies must be a valid whole number.", "error")
            return redirect(url_for("add_book"))

        if copies <= 0:
            flash("Number of copies must be greater than zero.", "error")
            return redirect(url_for("add_book"))

        if copies > 1000:
            flash("Number of copies cannot exceed 1,000.", "error")
            return redirect(url_for("add_book"))

        try:
            book = BookDB(
                book_id         = next_book_id(),
                title           = title,
                author          = author,
                genre           = genre,
                total_copies    = copies,
                available_copies= copies,
            )
            db.session.add(book)
            db.session.commit()
            flash(f"Book '{book.title}' added! (ID: {book.book_id})", "success")
            return redirect(url_for("books_page"))
        except IntegrityError:
            db.session.rollback()
            flash("Database conflict: Book ID already exists. Please try again.", "error")
            return redirect(url_for("add_book"))
        except Exception as e:
            db.session.rollback()
            flash(f"Failed to add book: {str(e)}", "error")
            return redirect(url_for("add_book"))

    return render_template("add_book.html")


@app.route("/books/delete/<book_id>", methods=["POST"])
@login_required
def delete_book(book_id):
    book_id = (book_id or "").strip()
    if not book_id:
        flash("Invalid book ID.", "error")
        return redirect(url_for("books_page"))

    book = BookDB.query.filter_by(book_id=book_id).first()
    if not book:
        flash(f"Book with ID '{book_id}' was not found.", "error")
        return redirect(url_for("books_page"))

    # Security check: cannot delete if copies are currently issued
    if book.available_copies < book.total_copies:
        issued_count = book.total_copies - book.available_copies
        flash(f"Cannot remove '{book.title}' — {issued_count} copy/copies currently issued.", "error")
        return redirect(url_for("books_page"))

    # Active borrows check
    active_borrows = BorrowRecordDB.query.filter_by(book_id=book_id, is_returned=False).count()
    if active_borrows > 0:
        flash(f"Cannot remove '{book.title}' — active borrow records exist.", "error")
        return redirect(url_for("books_page"))

    try:
        db.session.delete(book)
        db.session.commit()
        flash(f"Book '{book.title}' removed.", "success")
    except IntegrityError:
        db.session.rollback()
        flash(f"Cannot remove '{book.title}' because it has related records.", "error")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to remove book: {str(e)}", "error")

    return redirect(url_for("books_page"))


# ═══════════════════════════════════════════════
#  STUDENT ROUTES
# ═══════════════════════════════════════════════
@app.route("/students")
@login_required
def students_page():
    keyword = request.args.get("search", "").strip()
    if keyword:
        like = f"%{keyword}%"
        student_list = StudentDB.query.filter(
            (StudentDB.name.ilike(like)) | (StudentDB.roll_number.ilike(like))
        ).all()
    else:
        student_list = StudentDB.query.order_by(StudentDB.id).all()

    return render_template("students.html", students=student_list, keyword=keyword)


@app.route("/students/add", methods=["GET", "POST"])
@login_required
def add_student():
    if request.method == "POST":
        name   = request.form.get("name",        "").strip()
        roll   = request.form.get("roll_number", "").strip().upper()
        branch = request.form.get("branch",      "").strip()

        # Input Validation
        if not name or not roll or not branch:
            flash("Student name, roll number, and branch are required.", "error")
            return redirect(url_for("add_student"))

        if len(name) > 200:
            flash("Student name cannot exceed 200 characters.", "error")
            return redirect(url_for("add_student"))

        if len(roll) > 50:
            flash("Roll number cannot exceed 50 characters.", "error")
            return redirect(url_for("add_student"))

        if len(branch) > 100:
            flash("Branch cannot exceed 100 characters.", "error")
            return redirect(url_for("add_student"))

        # Case-insensitive duplicate check
        existing_student = StudentDB.query.filter(
            db.func.upper(StudentDB.roll_number) == roll
        ).first()
        if existing_student:
            flash(f"Roll number '{roll}' is already registered (assigned to {existing_student.name}).", "error")
            return redirect(url_for("add_student"))

        try:
            student = StudentDB(
                student_id  = next_student_id(),
                name        = name,
                roll_number = roll,
                branch      = branch,
            )
            db.session.add(student)
            db.session.commit()
            flash(f"Student '{student.name}' registered! (ID: {student.student_id})", "success")
            return redirect(url_for("students_page"))
        except IntegrityError:
            db.session.rollback()
            flash(f"Roll number '{roll}' already exists.", "error")
            return redirect(url_for("add_student"))
        except Exception as e:
            db.session.rollback()
            flash(f"Failed to register student: {str(e)}", "error")
            return redirect(url_for("add_student"))

    return render_template("add_student.html")


@app.route("/students/<student_id>")
@login_required
def student_detail(student_id):
    student = StudentDB.query.filter_by(student_id=student_id).first()
    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("students_page"))

    history = BorrowRecordDB.query.filter_by(student_id=student_id)\
                                  .order_by(BorrowRecordDB.id.desc()).all()
    enriched = [{"record": r, "book_title": r.book.title if r.book else "Unknown"}
                for r in history]

    return render_template("student_detail.html", student=student, history=enriched)


# ═══════════════════════════════════════════════
#  ISSUE ROUTE
# ═══════════════════════════════════════════════
@app.route("/issue", methods=["GET", "POST"])
@login_required
def issue_book():
    if request.method == "POST":
        sid     = request.form.get("student_id", "").strip()
        book_id = request.form.get("book_id",    "").strip()

        if not sid or not book_id:
            flash("Both student and book must be selected.", "error")
            return redirect(url_for("issue_book"))

        student = StudentDB.query.filter_by(student_id=sid).first()
        book    = BookDB.query.filter_by(book_id=book_id).first()

        if not student:
            flash(f"Student '{sid}' not found.", "error")
        elif not book:
            flash(f"Book '{book_id}' not found.", "error")
        elif book_id in student.borrowed_book_ids:
            flash(f"Student '{student.name}' already has '{book.title}' issued.", "error")
        elif not student.can_borrow():
            flash(f"Borrow limit reached ({MAX_BORROW_LIMIT} books max).", "error")
        elif not book.is_available() or book.available_copies <= 0:
            flash(f"No copies of '{book.title}' available.", "error")
        else:
            try:
                # Decrement copy count safely
                issued = book.issue_copy()
                if not issued:
                    flash(f"Cannot issue '{book.title}': no available copies.", "error")
                    return redirect(url_for("issue_book"))

                record = BorrowRecordDB(
                    record_id  = next_record_id(),
                    student_id = student.student_id,
                    book_id    = book.book_id,
                    issue_date = date.today(),
                    due_date   = date.today() + timedelta(days=LOAN_PERIOD_DAYS),
                )
                db.session.add(record)
                db.session.commit()
                flash(f"'{book.title}' issued to {student.name}. Due: {record.due_date}", "success")
            except IntegrityError:
                db.session.rollback()
                flash("Database integrity error while creating borrow record.", "error")
            except Exception as e:
                db.session.rollback()
                flash(f"Failed to issue book: {str(e)}", "error")

        return redirect(url_for("issue_book"))

    available_books     = BookDB.query.filter(BookDB.available_copies > 0).all()
    students_with_space = [s for s in StudentDB.query.all() if s.can_borrow()]
    return render_template("issue.html", books=available_books, students=students_with_space)


# ═══════════════════════════════════════════════
#  RETURN ROUTE
# ═══════════════════════════════════════════════
@app.route("/return", methods=["GET", "POST"])
@login_required
def return_book():
    if request.method == "POST":
        sid     = request.form.get("student_id", "").strip()
        book_id = request.form.get("book_id",    "").strip()

        if not sid or not book_id:
            flash("Student ID and Book ID are required.", "error")
            return redirect(url_for("return_book"))

        student = StudentDB.query.filter_by(student_id=sid).first()
        book    = BookDB.query.filter_by(book_id=book_id).first()

        if not student:
            flash(f"Student '{sid}' not found.", "error")
        elif not book:
            flash(f"Book '{book_id}' not found.", "error")
        else:
            record = BorrowRecordDB.query.filter_by(
                student_id=sid, book_id=book_id, is_returned=False
            ).first()

            if not record:
                # Check if it was already returned
                returned_record = BorrowRecordDB.query.filter_by(
                    student_id=sid, book_id=book_id, is_returned=True
                ).order_by(BorrowRecordDB.id.desc()).first()
                if returned_record:
                    flash(f"Book '{book.title}' was already returned on {returned_record.return_date}.", "error")
                else:
                    flash(f"Student has not borrowed '{book.title}'.", "error")
            else:
                try:
                    fine = record.close()
                    book.return_copy()
                    db.session.commit()
                    fine_msg = f" Fine: ₹{fine:.2f}" if fine > 0 else " No fine."
                    flash(f"'{book.title}' returned by {student.name}.{fine_msg}", "success")
                except Exception as e:
                    db.session.rollback()
                    flash(f"Failed to process return: {str(e)}", "error")

        return redirect(url_for("return_book"))

    active_records = BorrowRecordDB.query.filter_by(is_returned=False).all()
    enriched = [{
        "record"      : r,
        "book_title"  : r.book.title   if r.book    else "Unknown",
        "student_name": r.student.name if r.student else "Unknown",
        "days_left"   : r.days_until_due(),
    } for r in active_records]

    return render_template("return.html", active_records=enriched)


# ═══════════════════════════════════════════════
#  REPORTS ROUTE
# ═══════════════════════════════════════════════
@app.route("/reports")
@login_required
def reports_page():
    stats  = get_stats()
    today  = date.today()

    overdue_records = BorrowRecordDB.query.filter(
        BorrowRecordDB.is_returned == False,
        BorrowRecordDB.due_date < today
    ).all()

    overdue_enriched = []
    for r in overdue_records:
        overdue_enriched.append({
            "record"      : r,
            "book_title"  : r.book.title   if r.book    else "Unknown",
            "student_name": r.student.name if r.student else "Unknown",
            "overdue_days": (today - r.due_date).days,
            "est_fine"    : r.estimate_fine(),
        })

    # Genre distribution
    genre_data = {}
    for book in BookDB.query.all():
        genre_data[book.genre] = genre_data.get(book.genre, 0) + 1

    # Branch distribution
    branch_data = {}
    for s in StudentDB.query.all():
        branch_data[s.branch] = branch_data.get(s.branch, 0) + 1

    total_fine = db.session.query(
        db.func.sum(BorrowRecordDB.fine_amount)
    ).filter_by(is_returned=True).scalar() or 0.0

    return render_template(
        "reports.html",
        stats       = stats,
        overdue     = overdue_enriched,
        active_count= BorrowRecordDB.query.filter_by(is_returned=False).count(),
        genre_data  = genre_data,
        branch_data = branch_data,
        total_fine  = total_fine,
    )


# ═══════════════════════════════════════════════
#  API
# ═══════════════════════════════════════════════
@app.route("/api/stats")
@login_required
def api_stats():
    return jsonify(get_stats())


# ═══════════════════════════════════════════════
#  CLI COMMANDS
# ═══════════════════════════════════════════════
@app.cli.command("create-admin")
def create_admin_command():
    """Create a new administrator account securely via CLI."""
    username = click.prompt("Admin username", type=str).strip()
    if not username:
        click.echo("Error: Username cannot be empty.")
        raise SystemExit(1)
    if len(username) > 80:
        click.echo("Error: Username cannot exceed 80 characters.")
        raise SystemExit(1)

    if AdminDB.query.filter_by(username=username).first():
        click.echo(f"Error: Administrator '{username}' already exists.")
        raise SystemExit(1)

    password = click.prompt("Password", hide_input=True, confirmation_prompt=True)
    if not password or len(password.strip()) == 0:
        click.echo("Error: Password cannot be empty.")
        raise SystemExit(1)
    if len(password) < 8:
        click.echo("Error: Password must be at least 8 characters long.")
        raise SystemExit(1)

    admin = AdminDB(username=username)
    admin.set_password(password)
    try:
        db.session.add(admin)
        db.session.commit()
        click.echo(f"Administrator '{username}' created successfully.")
    except IntegrityError:
        db.session.rollback()
        click.echo(f"Error: Administrator '{username}' already exists.")
        raise SystemExit(1)
    except Exception as e:
        db.session.rollback()
        click.echo(f"Error creating administrator: {e}")
        raise SystemExit(1)


# ═══════════════════════════════════════════════
#  STARTUP
# ═══════════════════════════════════════════════
with app.app_context():
    db.create_all()       # Creates library.db + all tables if they don't exist
    seed_if_empty()       # Loads sample data only on first run

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("\n  📚 Library Management System")
    print("  Database: library.db (SQLite)")
    print(f"  Open in browser: http://127.0.0.1:{port}")
    print(f"  Debug mode: {'ON' if debug_mode else 'OFF'}\n")
    app.run(debug=debug_mode, port=port)
