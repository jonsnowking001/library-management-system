"""
db_models.py
------------
SQLAlchemy Database Models — persists all data to library.db (SQLite)
Tables: Book, Student, BorrowRecord
Concepts: Classes, Objects, Functions
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import date, datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

FINE_PER_DAY     = 5     # ₹5 per overdue day
LOAN_PERIOD_DAYS = 14    # 2-week lending window
MAX_BORROW_LIMIT = 3     # books per student at a time


# ═══════════════════════════════════════════════
#  BOOK TABLE
# ═══════════════════════════════════════════════
class BookDB(db.Model):
    __tablename__ = "books"

    id               = db.Column(db.Integer, primary_key=True, autoincrement=True)
    book_id          = db.Column(db.String(10),  unique=True, nullable=False)   # e.g. B001
    title            = db.Column(db.String(200),  nullable=False)
    author           = db.Column(db.String(200),  nullable=False)
    genre            = db.Column(db.String(100),  nullable=False)
    total_copies     = db.Column(db.Integer, default=1, nullable=False)
    available_copies = db.Column(db.Integer, default=1, nullable=False)

    # Back-reference to borrow records
    borrow_records   = db.relationship("BorrowRecordDB", backref="book", lazy=True)

    # ── helpers ──────────────────────────────
    def is_available(self):
        return self.available_copies > 0

    def issue_copy(self):
        """Safely decrement available count. Returns False if none left or invalid."""
        if self.available_copies > 0:
            self.available_copies -= 1
            return True
        return False

    def return_copy(self):
        """Safely increment available count (capped at total_copies)."""
        if self.available_copies < self.total_copies:
            self.available_copies += 1
            return True
        return False

    def to_dict(self):
        return {
            "book_id"         : self.book_id,
            "title"           : self.title,
            "author"          : self.author,
            "genre"           : self.genre,
            "total_copies"    : self.total_copies,
            "available_copies": self.available_copies,
        }

    def __repr__(self):
        return f"<Book {self.book_id}: {self.title}>"


# ═══════════════════════════════════════════════
#  STUDENT TABLE
# ═══════════════════════════════════════════════
class StudentDB(db.Model):
    __tablename__ = "students"

    id          = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id  = db.Column(db.String(10),  unique=True, nullable=False)   # e.g. S001
    name        = db.Column(db.String(200), nullable=False)
    roll_number = db.Column(db.String(50),  unique=True, nullable=False)
    branch      = db.Column(db.String(100), nullable=False)

    # Back-reference to borrow records
    borrow_records = db.relationship("BorrowRecordDB", backref="student", lazy=True)

    # ── helpers ──────────────────────────────
    @property
    def borrowed_book_ids(self):
        """List of book_ids currently borrowed (not yet returned)."""
        return [
            r.book_id for r in self.borrow_records
            if not r.is_returned
        ]

    def can_borrow(self):
        return len(self.borrowed_book_ids) < MAX_BORROW_LIMIT

    def to_dict(self):
        return {
            "student_id"       : self.student_id,
            "name"             : self.name,
            "roll_number"      : self.roll_number,
            "branch"           : self.branch,
            "borrowed_book_ids": self.borrowed_book_ids,
        }

    def __repr__(self):
        return f"<Student {self.student_id}: {self.name}>"


# ═══════════════════════════════════════════════
#  BORROW RECORD TABLE
# ═══════════════════════════════════════════════
class BorrowRecordDB(db.Model):
    __tablename__ = "borrow_records"

    id          = db.Column(db.Integer, primary_key=True, autoincrement=True)
    record_id   = db.Column(db.String(10),  unique=True, nullable=False)   # e.g. R0001
    student_id  = db.Column(db.String(10),  db.ForeignKey("students.student_id"), nullable=False)
    book_id     = db.Column(db.String(10),  db.ForeignKey("books.book_id"),     nullable=False)
    issue_date  = db.Column(db.Date, nullable=False, default=date.today)
    due_date    = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date, nullable=True)
    fine_amount = db.Column(db.Float, default=0.0)
    is_returned = db.Column(db.Boolean, default=False)

    # ── helpers ──────────────────────────────
    def days_until_due(self):
        return (self.due_date - date.today()).days

    def estimate_fine(self):
        """Return computed overdue fine without mutating database state."""
        check_date = self.return_date if self.return_date else date.today()
        overdue_days = (check_date - self.due_date).days
        return max(0.0, float(overdue_days * FINE_PER_DAY))

    def calculate_fine(self):
        self.fine_amount = self.estimate_fine()
        return self.fine_amount

    def close(self):
        if not self.is_returned:
            self.return_date = date.today()
            self.is_returned = True
            return self.calculate_fine()
        return self.fine_amount

    def to_dict(self):
        return {
            "record_id"  : self.record_id,
            "student_id" : self.student_id,
            "book_id"    : self.book_id,
            "issue_date" : str(self.issue_date),
            "due_date"   : str(self.due_date),
            "return_date": str(self.return_date) if self.return_date else "—",
            "fine_amount": self.fine_amount,
            "is_returned": self.is_returned,
        }

    def __repr__(self):
        return f"<BorrowRecord {self.record_id}>"


# ═══════════════════════════════════════════════
#  ADMIN TABLE
# ═══════════════════════════════════════════════
class AdminDB(db.Model):
    __tablename__ = "admins"

    id            = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<Admin {self.username}>"
