"""
app.py
------
Flask Web Application — Library Book Issue & Return System
Now backed by SQLite database via SQLAlchemy.
Run: python app.py
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import date, timedelta
from db_models import db, BookDB, StudentDB, BorrowRecordDB, LOAN_PERIOD_DAYS, MAX_BORROW_LIMIT, FINE_PER_DAY

app = Flask(__name__)
app.secret_key = "library_secret_key_2024"

# ── Database Config ───────────────────────────
# SQLite file saved inside the project folder as library.db
app.config["SQLALCHEMY_DATABASE_URI"]        = "sqlite:///library.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


# ═══════════════════════════════════════════════
#  ID GENERATORS
# ═══════════════════════════════════════════════
def next_book_id():
    last = BookDB.query.order_by(BookDB.id.desc()).first()
    num  = (last.id + 1) if last else 1
    return f"B{num:03d}"

def next_student_id():
    last = StudentDB.query.order_by(StudentDB.id.desc()).first()
    num  = (last.id + 1) if last else 1
    return f"S{num:03d}"

def next_record_id():
    last = BorrowRecordDB.query.order_by(BorrowRecordDB.id.desc()).first()
    num  = (last.id + 1) if last else 1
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
        "Total Fine Collected" : f"₹{total_fine:.2f}",
    }


# ═══════════════════════════════════════════════
#  DASHBOARD
# ═══════════════════════════════════════════════
@app.route("/")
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
def add_book():
    if request.method == "POST":
        title  = request.form.get("title",  "").strip()
        author = request.form.get("author", "").strip()
        genre  = request.form.get("genre",  "").strip()
        copies = int(request.form.get("copies", 1))

        if not title or not author or not genre:
            flash("All fields are required!", "error")
            return redirect(url_for("add_book"))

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

    return render_template("add_book.html")


@app.route("/books/delete/<book_id>")
def delete_book(book_id):
    book = BookDB.query.filter_by(book_id=book_id).first()
    if not book:
        flash("Book not found.", "error")
    elif book.available_copies < book.total_copies:
        flash(f"Cannot remove '{book.title}' — copies are currently issued.", "error")
    else:
        db.session.delete(book)
        db.session.commit()
        flash(f"Book '{book.title}' removed.", "success")
    return redirect(url_for("books_page"))


# ═══════════════════════════════════════════════
#  STUDENT ROUTES
# ═══════════════════════════════════════════════
@app.route("/students")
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
def add_student():
    if request.method == "POST":
        name   = request.form.get("name",        "").strip()
        roll   = request.form.get("roll_number", "").strip()
        branch = request.form.get("branch",      "").strip()

        if not name or not roll or not branch:
            flash("All fields are required!", "error")
            return redirect(url_for("add_student"))

        if StudentDB.query.filter_by(roll_number=roll).first():
            flash(f"Roll number '{roll}' already registered.", "error")
            return redirect(url_for("add_student"))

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

    return render_template("add_student.html")


@app.route("/students/<student_id>")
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
def issue_book():
    if request.method == "POST":
        sid     = request.form.get("student_id", "").strip()
        book_id = request.form.get("book_id",    "").strip()

        student = StudentDB.query.filter_by(student_id=sid).first()
        book    = BookDB.query.filter_by(book_id=book_id).first()

        if not student:
            flash(f"Student '{sid}' not found.", "error")
        elif not book:
            flash(f"Book '{book_id}' not found.", "error")
        elif book_id in student.borrowed_book_ids:
            flash(f"Student already has '{book.title}'.", "error")
        elif not student.can_borrow():
            flash(f"Borrow limit reached ({MAX_BORROW_LIMIT} books max).", "error")
        elif not book.is_available():
            flash(f"No copies of '{book.title}' available.", "error")
        else:
            # Perform DB transaction
            book.available_copies -= 1
            record = BorrowRecordDB(
                record_id  = next_record_id(),
                student_id = sid,
                book_id    = book_id,
                issue_date = date.today(),
                due_date   = date.today() + timedelta(days=LOAN_PERIOD_DAYS),
            )
            db.session.add(record)
            db.session.commit()
            flash(f"'{book.title}' issued to {student.name}. Due: {record.due_date}", "success")

        return redirect(url_for("issue_book"))

    available_books     = BookDB.query.filter(BookDB.available_copies > 0).all()
    students_with_space = [s for s in StudentDB.query.all() if s.can_borrow()]
    return render_template("issue.html", books=available_books, students=students_with_space)


# ═══════════════════════════════════════════════
#  RETURN ROUTE
# ═══════════════════════════════════════════════
@app.route("/return", methods=["GET", "POST"])
def return_book():
    if request.method == "POST":
        sid     = request.form.get("student_id", "").strip()
        book_id = request.form.get("book_id",    "").strip()

        student = StudentDB.query.filter_by(student_id=sid).first()
        book    = BookDB.query.filter_by(book_id=book_id).first()

        if not student:
            flash(f"Student '{sid}' not found.", "error")
        elif not book:
            flash(f"Book '{book_id}' not found.", "error")
        elif book_id not in student.borrowed_book_ids:
            flash(f"Student has not borrowed '{book.title}'.", "error")
        else:
            record = BorrowRecordDB.query.filter_by(
                student_id=sid, book_id=book_id, is_returned=False
            ).first()
            if not record:
                flash("No active borrow record found.", "error")
            else:
                fine = record.close()
                book.available_copies += 1
                db.session.commit()
                fine_msg = f" Fine: ₹{fine:.2f}" if fine > 0 else " No fine."
                flash(f"'{book.title}' returned by {student.name}.{fine_msg}", "success")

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
def reports_page():
    stats  = get_stats()
    today  = date.today()

    overdue_records = BorrowRecordDB.query.filter(
        BorrowRecordDB.is_returned == False,
        BorrowRecordDB.due_date < today
    ).all()

    overdue_enriched = []
    for r in overdue_records:
        r.calculate_fine()
        overdue_enriched.append({
            "record"      : r,
            "book_title"  : r.book.title   if r.book    else "Unknown",
            "student_name": r.student.name if r.student else "Unknown",
            "overdue_days": (today - r.due_date).days,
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
def api_stats():
    return jsonify(get_stats())


# ═══════════════════════════════════════════════
#  STARTUP
# ═══════════════════════════════════════════════
with app.app_context():
    db.create_all()       # Creates library.db + all tables if they don't exist
    seed_if_empty()       # Loads sample data only on first run

if __name__ == "__main__":
    print("\n  📚 Library Management System")
    print("  Database: library.db (SQLite)")
    print("  Open in browser: http://127.0.0.1:5000\n")
    app.run(debug=True, port=5000)
