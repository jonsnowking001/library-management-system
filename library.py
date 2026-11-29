"""
library.py
----------
LibraryManager class — the central controller.
Concepts: Classes, Objects, Arrays (lists), Loops, Functions
"""

from models import Book, Student, BorrowRecord
from utils  import (
    print_header, print_table, format_currency,
    separator, success, error, warning, info
)


class LibraryManager:
    """
    Central manager that holds arrays of Books, Students, and BorrowRecords,
    and exposes all library operations as methods.
    """

    def __init__(self, library_name: str = "City Public Library"):
        self.library_name: str          = library_name

        # ── Core data arrays ──────────────────
        self.books:   list[Book]         = []
        self.students: list[Student]     = []
        self.records:  list[BorrowRecord] = []

    # ═══════════════════════════════════════════
    #  BOOK MANAGEMENT FUNCTIONS
    # ═══════════════════════════════════════════

    def add_book(self, title: str, author: str, genre: str, copies: int = 1) -> Book:
        """Create a new Book object and append it to the books array."""
        book = Book(title, author, genre, copies)
        self.books.append(book)
        return book

    def find_book_by_id(self, book_id: str) -> Book | None:
        """Loop through books array to find by ID."""
        for book in self.books:          # <-- loop over array
            if book.book_id == book_id:
                return book
        return None

    def search_books(self, keyword: str) -> list[Book]:
        """Return all books whose title or author contains the keyword (case-insensitive)."""
        keyword = keyword.lower()
        results = []
        for book in self.books:          # <-- loop
            if keyword in book.title.lower() or keyword in book.author.lower():
                results.append(book)
        return results

    def list_available_books(self) -> list[Book]:
        """Return array of books with at least one available copy."""
        available = []
        for book in self.books:          # <-- loop
            if book.is_available():
                available.append(book)
        return available

    def remove_book(self, book_id: str) -> bool:
        """Remove a book if no copies are currently issued."""
        book = self.find_book_by_id(book_id)
        if not book:
            return False
        if book.available_copies < book.total_copies:
            return False   # copies are out — cannot remove
        self.books.remove(book)
        return True

    # ═══════════════════════════════════════════
    #  STUDENT MANAGEMENT FUNCTIONS
    # ═══════════════════════════════════════════

    def register_student(self, name: str, roll_number: str, branch: str) -> Student:
        """Create a new Student object and append to students array."""
        student = Student(name, roll_number, branch)
        self.students.append(student)
        return student

    def find_student_by_id(self, student_id: str) -> Student | None:
        """Loop through students array to find by ID."""
        for student in self.students:    # <-- loop
            if student.student_id == student_id:
                return student
        return None

    def find_student_by_roll(self, roll_number: str) -> Student | None:
        """Find student by roll number."""
        for student in self.students:    # <-- loop
            if student.roll_number == roll_number:
                return student
        return None

    def search_students(self, keyword: str) -> list[Student]:
        """Search students by name or roll number."""
        keyword = keyword.lower()
        results = []
        for student in self.students:    # <-- loop
            if (keyword in student.name.lower()
                    or keyword in student.roll_number.lower()):
                results.append(student)
        return results

    # ═══════════════════════════════════════════
    #  ISSUE & RETURN FUNCTIONS
    # ═══════════════════════════════════════════

    def issue_book(self, student_id: str, book_id: str) -> tuple[bool, str]:
        """
        Issue a book to a student.
        Returns (success: bool, message: str).
        """
        student = self.find_student_by_id(student_id)
        if not student:
            return False, f"Student '{student_id}' not found."

        book = self.find_book_by_id(book_id)
        if not book:
            return False, f"Book '{book_id}' not found."

        # Already borrowed check
        if book_id in student.borrowed_book_ids:
            return False, f"Student already has '{book.title}'."

        if not student.can_borrow():
            return False, (
                f"Borrow limit reached "
                f"({Student.MAX_BORROW_LIMIT} books max)."
            )

        if not book.is_available():
            return False, f"No copies of '{book.title}' are available."

        # Perform the transaction
        book.issue_copy()
        student.borrow(book_id)

        record = BorrowRecord(student_id, book_id)
        self.records.append(record)

        return True, (
            f"Book '{book.title}' issued to {student.name}. "
            f"Due: {record.due_date}  |  Record: {record.record_id}"
        )

    def return_book(self, student_id: str, book_id: str) -> tuple[bool, str]:
        """
        Return a book from a student.
        Returns (success: bool, message: str).
        """
        student = self.find_student_by_id(student_id)
        if not student:
            return False, f"Student '{student_id}' not found."

        book = self.find_book_by_id(book_id)
        if not book:
            return False, f"Book '{book_id}' not found."

        if book_id not in student.borrowed_book_ids:
            return False, f"Student has not borrowed '{book.title}'."

        # Find the active borrow record using a loop
        record = None
        for r in self.records:           # <-- loop over records array
            if (r.student_id == student_id
                    and r.book_id == book_id
                    and not r.is_returned):
                record = r
                break

        if not record:
            return False, "No active borrow record found."

        fine = record.close()
        student.return_book(book_id)
        book.return_copy()

        fine_msg = f"  Fine: {format_currency(fine)}" if fine > 0 else "  No fine."
        return True, (
            f"'{book.title}' returned by {student.name}.{fine_msg}"
        )

    # ═══════════════════════════════════════════
    #  REPORTING FUNCTIONS
    # ═══════════════════════════════════════════

    def get_active_records(self) -> list[BorrowRecord]:
        """Return array of records that have not been returned yet."""
        active = []
        for r in self.records:           # <-- loop
            if not r.is_returned:
                active.append(r)
        return active

    def get_overdue_records(self) -> list[BorrowRecord]:
        """Return records that are past due and not yet returned."""
        from datetime import date
        overdue = []
        for r in self.records:           # <-- loop
            if not r.is_returned and r.days_until_due() < 0:
                overdue.append(r)
        return overdue

    def get_student_history(self, student_id: str) -> list[BorrowRecord]:
        """Return all borrow records (active + returned) for a student."""
        history = []
        for r in self.records:           # <-- loop
            if r.student_id == student_id:
                history.append(r)
        return history

    def total_fine_collected(self) -> float:
        """Sum fines across all returned records."""
        total = 0.0
        for r in self.records:           # <-- loop
            if r.is_returned:
                total += r.fine_amount
        return total

    def statistics(self) -> dict:
        """Aggregate library statistics."""
        total_copies_issued = sum(
            b.total_copies - b.available_copies for b in self.books
        )
        return {
            "Total Books (Titles)" : len(self.books),
            "Total Students"       : len(self.students),
            "Active Borrows"       : len(self.get_active_records()),
            "Overdue Books"        : len(self.get_overdue_records()),
            "Total Transactions"   : len(self.records),
            "Copies Currently Out" : total_copies_issued,
            "Total Fine Collected" : format_currency(self.total_fine_collected()),
        }

    # ═══════════════════════════════════════════
    #  DISPLAY HELPERS (call utils)
    # ═══════════════════════════════════════════

    def display_all_books(self) -> None:
        print_header("All Books in Library")
        if not self.books:
            warning("No books registered yet.")
            return
        rows = [b.to_dict() for b in self.books]
        print_table(rows)

    def display_available_books(self) -> None:
        print_header("Available Books")
        available = self.list_available_books()
        if not available:
            warning("No books available right now.")
            return
        rows = [b.to_dict() for b in available]
        print_table(rows)

    def display_all_students(self) -> None:
        print_header("Registered Students")
        if not self.students:
            warning("No students registered yet.")
            return
        rows = [s.to_dict() for s in self.students]
        print_table(rows)

    def display_active_borrows(self) -> None:
        print_header("Active Borrow Records")
        active = self.get_active_records()
        if not active:
            info("No active borrows.")
            return
        rows = []
        for r in active:                 # <-- loop
            d = r.to_dict()
            d["days_left"] = r.days_until_due()
            rows.append(d)
        print_table(rows)

    def display_overdue(self) -> None:
        print_header("⚠  Overdue Books")
        overdue = self.get_overdue_records()
        if not overdue:
            success("No overdue books!")
            return
        rows = []
        for r in overdue:                # <-- loop
            d = r.to_dict()
            d["overdue_days"] = abs(r.days_until_due())
            d["estimated_fine"] = format_currency(r.calculate_fine())
            rows.append(d)
        print_table(rows)

    def display_statistics(self) -> None:
        print_header(f"📊  Library Statistics — {self.library_name}")
        stats = self.statistics()
        for key, value in stats.items():  # <-- loop over dict items
            print(f"  {key:<30} : {value}")
        separator()
