"""
menus.py
--------
All interactive menu functions for the CLI.
Concepts: Functions, Loops, Conditionals
"""

from library import LibraryManager
from utils   import (
    clear_screen, print_header, separator,
    get_input, get_int_input, confirm,
    success, error, warning, info, BOLD, RESET, CYAN, GREEN
)


# ═══════════════════════════════════════════════
#  BOOK MENUS
# ═══════════════════════════════════════════════

def menu_add_book(lib: LibraryManager) -> None:
    print_header("Add New Book")
    title  = get_input("Book Title")
    author = get_input("Author Name")
    genre  = get_input("Genre (e.g. Fiction, Science, Computer Sci)")
    copies = get_int_input("Number of Copies", 1, 20)

    book = lib.add_book(title, author, genre, copies)
    success(f"Book added successfully!  ID: {book.book_id}")


def menu_remove_book(lib: LibraryManager) -> None:
    print_header("Remove Book")
    lib.display_all_books()
    book_id = get_input("Enter Book ID to remove")

    book = lib.find_book_by_id(book_id)
    if not book:
        error(f"No book found with ID '{book_id}'.")
        return

    if book.available_copies < book.total_copies:
        warning("Cannot remove — some copies are currently issued.")
        return

    if confirm(f"Remove '{book.title}'?"):
        lib.remove_book(book_id)
        success("Book removed successfully.")
    else:
        info("Operation cancelled.")


def menu_search_books(lib: LibraryManager) -> None:
    print_header("Search Books")
    keyword = get_input("Enter keyword (title / author)")
    results = lib.search_books(keyword)

    if results:
        success(f"{len(results)} result(s) found:")
        for book in results:    # <-- loop
            print(f"  {book}")
    else:
        warning("No books matched your search.")


# ═══════════════════════════════════════════════
#  STUDENT MENUS
# ═══════════════════════════════════════════════

def menu_register_student(lib: LibraryManager) -> None:
    print_header("Register New Student")
    name   = get_input("Student Name")
    roll   = get_input("Roll Number")
    branch = get_input("Branch / Department")

    # Duplicate roll-number check
    if lib.find_student_by_roll(roll):
        error(f"A student with roll number '{roll}' already exists.")
        return

    student = lib.register_student(name, roll, branch)
    success(f"Student registered!  ID: {student.student_id}")


def menu_search_students(lib: LibraryManager) -> None:
    print_header("Search Students")
    keyword = get_input("Enter name or roll number")
    results = lib.search_students(keyword)

    if results:
        success(f"{len(results)} result(s) found:")
        for s in results:       # <-- loop
            print(f"  {s}")
    else:
        warning("No students matched your search.")


def menu_view_student_history(lib: LibraryManager) -> None:
    print_header("Student Borrow History")
    lib.display_all_students()
    sid = get_input("Enter Student ID")

    student = lib.find_student_by_id(sid)
    if not student:
        error(f"No student found with ID '{sid}'.")
        return

    info(f"History for: {student.name} ({student.roll_number})")
    history = lib.get_student_history(sid)

    if not history:
        warning("No borrow records for this student.")
        return

    # Loop over records and display
    for r in history:           # <-- loop
        print(f"  {r}")
    separator()


# ═══════════════════════════════════════════════
#  ISSUE / RETURN MENUS
# ═══════════════════════════════════════════════

def menu_issue_book(lib: LibraryManager) -> None:
    print_header("Issue Book to Student")

    # Show quick-reference lists
    lib.display_available_books()
    lib.display_all_students()

    sid     = get_input("Enter Student ID")
    book_id = get_input("Enter Book ID")

    ok, msg = lib.issue_book(sid, book_id)
    success(msg) if ok else error(msg)


def menu_return_book(lib: LibraryManager) -> None:
    print_header("Return Book")
    lib.display_active_borrows()

    sid     = get_input("Enter Student ID")
    book_id = get_input("Enter Book ID")

    ok, msg = lib.return_book(sid, book_id)
    success(msg) if ok else error(msg)


# ═══════════════════════════════════════════════
#  REPORT MENUS
# ═══════════════════════════════════════════════

def menu_reports(lib: LibraryManager) -> None:
    """Sub-menu for all reports."""
    while True:                         # <-- loop for sub-menu
        print_header("Reports & Analytics")
        options = [
            ("1", "Library Statistics"),
            ("2", "All Books"),
            ("3", "Available Books"),
            ("4", "All Students"),
            ("5", "Active Borrow Records"),
            ("6", "Overdue Books"),
            ("7", "Student Borrow History"),
            ("0", "Back to Main Menu"),
        ]

        for code, label in options:     # <-- loop
            print(f"  {BOLD}[{code}]{RESET} {label}")

        separator()
        choice = get_input("Select option", required=False) or "0"

        clear_screen()
        if   choice == "1": lib.display_statistics()
        elif choice == "2": lib.display_all_books()
        elif choice == "3": lib.display_available_books()
        elif choice == "4": lib.display_all_students()
        elif choice == "5": lib.display_active_borrows()
        elif choice == "6": lib.display_overdue()
        elif choice == "7": menu_view_student_history(lib)
        elif choice == "0": break
        else:               warning("Invalid option.")

        input(f"\n  {CYAN}Press Enter to continue…{RESET}")
        clear_screen()
