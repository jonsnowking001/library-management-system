"""
models.py
---------
Core data classes for the Library Book Issue and Return System.
Concepts: Classes, Objects, Functions
"""

from datetime import datetime, date


# ──────────────────────────────────────────────
#  Book Class
# ──────────────────────────────────────────────
class Book:
    """Represents a single book in the library."""

    # Class-level counter to auto-generate Book IDs
    _id_counter = 1

    def __init__(self, title: str, author: str, genre: str, total_copies: int = 1):
        self.book_id: str = f"B{Book._id_counter:03d}"   # e.g. B001
        Book._id_counter += 1

        self.title: str         = title
        self.author: str        = author
        self.genre: str         = genre
        self.total_copies: int  = total_copies
        self.available_copies: int = total_copies        # tracks live availability

    # ── helpers ──────────────────────────────
    def is_available(self) -> bool:
        """Return True if at least one copy is on the shelf."""
        return self.available_copies > 0

    def issue_copy(self) -> bool:
        """Decrement available count. Returns False if none left."""
        if self.is_available():
            self.available_copies -= 1
            return True
        return False

    def return_copy(self) -> None:
        """Increment available count (capped at total_copies)."""
        if self.available_copies < self.total_copies:
            self.available_copies += 1

    def to_dict(self) -> dict:
        return {
            "book_id"         : self.book_id,
            "title"           : self.title,
            "author"          : self.author,
            "genre"           : self.genre,
            "total_copies"    : self.total_copies,
            "available_copies": self.available_copies,
        }

    def __str__(self) -> str:
        status = "Available" if self.is_available() else "Not Available"
        return (
            f"[{self.book_id}] '{self.title}' by {self.author} "
            f"| Genre: {self.genre} "
            f"| Copies: {self.available_copies}/{self.total_copies} "
            f"| Status: {status}"
        )

    def __repr__(self) -> str:
        return f"Book({self.book_id}, '{self.title}')"


# ──────────────────────────────────────────────
#  Student Class
# ──────────────────────────────────────────────
class Student:
    """Represents a student who can borrow books."""

    MAX_BORROW_LIMIT = 3          # Maximum books a student can hold at once
    _id_counter      = 1

    def __init__(self, name: str, roll_number: str, branch: str):
        self.student_id: str   = f"S{Student._id_counter:03d}"   # e.g. S001
        Student._id_counter   += 1

        self.name: str         = name
        self.roll_number: str  = roll_number
        self.branch: str       = branch

        # Array of currently borrowed book IDs
        self.borrowed_book_ids: list[str] = []

    # ── helpers ──────────────────────────────
    def can_borrow(self) -> bool:
        """Check if student is under borrow limit."""
        return len(self.borrowed_book_ids) < Student.MAX_BORROW_LIMIT

    def borrow(self, book_id: str) -> bool:
        """Add book to student's borrow list."""
        if self.can_borrow() and book_id not in self.borrowed_book_ids:
            self.borrowed_book_ids.append(book_id)
            return True
        return False

    def return_book(self, book_id: str) -> bool:
        """Remove book from student's borrow list."""
        if book_id in self.borrowed_book_ids:
            self.borrowed_book_ids.remove(book_id)
            return True
        return False

    def to_dict(self) -> dict:
        return {
            "student_id"       : self.student_id,
            "name"             : self.name,
            "roll_number"      : self.roll_number,
            "branch"           : self.branch,
            "borrowed_book_ids": self.borrowed_book_ids,
        }

    def __str__(self) -> str:
        return (
            f"[{self.student_id}] {self.name} "
            f"| Roll: {self.roll_number} "
            f"| Branch: {self.branch} "
            f"| Books Borrowed: {len(self.borrowed_book_ids)}/{Student.MAX_BORROW_LIMIT}"
        )

    def __repr__(self) -> str:
        return f"Student({self.student_id}, '{self.name}')"


# ──────────────────────────────────────────────
#  BorrowRecord Class
# ──────────────────────────────────────────────
class BorrowRecord:
    """Tracks a single issue/return transaction."""

    LOAN_PERIOD_DAYS = 14         # 2-week lending window
    FINE_PER_DAY     = 5          # ₹5 per overdue day
    _id_counter      = 1

    def __init__(self, student_id: str, book_id: str):
        self.record_id: str    = f"R{BorrowRecord._id_counter:04d}"
        BorrowRecord._id_counter += 1

        self.student_id: str   = student_id
        self.book_id: str      = book_id
        self.issue_date: date  = date.today()
        self.due_date: date    = date.fromordinal(
            self.issue_date.toordinal() + BorrowRecord.LOAN_PERIOD_DAYS
        )
        self.return_date: date | None = None   # set when book is returned
        self.fine_amount: float        = 0.0
        self.is_returned: bool         = False

    # ── helpers ──────────────────────────────
    def calculate_fine(self) -> float:
        """Compute fine based on overdue days at the moment of return."""
        check_date = self.return_date if self.return_date else date.today()
        overdue_days = (check_date - self.due_date).days
        self.fine_amount = max(0.0, overdue_days * BorrowRecord.FINE_PER_DAY)
        return self.fine_amount

    def close(self) -> float:
        """Mark the record as returned and return the fine amount."""
        self.return_date = date.today()
        self.is_returned = True
        return self.calculate_fine()

    def days_until_due(self) -> int:
        """Positive = days remaining; Negative = overdue by that many days."""
        return (self.due_date - date.today()).days

    def to_dict(self) -> dict:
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

    def __str__(self) -> str:
        status = "Returned" if self.is_returned else "Active"
        fine_str = f"₹{self.fine_amount:.2f}" if self.fine_amount > 0 else "No fine"
        return (
            f"[{self.record_id}] Student:{self.student_id} → Book:{self.book_id} "
            f"| Issued:{self.issue_date} Due:{self.due_date} "
            f"| Returned:{self.return_date or '—'} "
            f"| Fine:{fine_str} | Status:{status}"
        )
