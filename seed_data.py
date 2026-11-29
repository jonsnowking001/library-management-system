"""
seed_data.py
------------
Pre-loads sample Books and Students into the library
so the system is ready to demonstrate immediately.
Concepts: Functions, Arrays (lists), Loops, Objects
"""

from library import LibraryManager


def load_sample_books(lib: LibraryManager) -> None:
    """Add an array of sample books using a loop."""

    # Array (list) of book data tuples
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

    # Loop over the array and add each book
    for title, author, genre, copies in sample_books:   # <-- loop
        lib.add_book(title, author, genre, copies)


def load_sample_students(lib: LibraryManager) -> None:
    """Register an array of sample students using a loop."""

    # Array (list) of student data tuples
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

    # Loop over the array and register each student
    for name, roll, branch in sample_students:          # <-- loop
        lib.register_student(name, roll, branch)


def seed_library(lib: LibraryManager) -> None:
    """Master seed function — loads all sample data."""
    load_sample_books(lib)
    load_sample_students(lib)
