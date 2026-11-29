"""
main.py
-------
Entry point: starts the Library Management CLI.
Run with:  python main.py
Concepts: Functions, Loops, Objects, Arrays
"""

from library   import LibraryManager
from seed_data import seed_library
from menus     import (
    menu_add_book, menu_remove_book, menu_search_books,
    menu_register_student, menu_search_students,
    menu_issue_book, menu_return_book,
    menu_reports,
)
from utils import (
    clear_screen, print_header, separator,
    get_input, success, warning, info,
    BOLD, RESET, CYAN, GREEN, YELLOW
)


BANNER = r"""
  ╔══════════════════════════════════════════════════════════════╗
  ║      📚  LIBRARY BOOK ISSUE & RETURN SYSTEM  📚             ║
  ║          Managing Books & Student Borrowing Records          ║
  ╚══════════════════════════════════════════════════════════════╝
"""

MAIN_MENU_OPTIONS = [
    # (key, label, section_header)
    ("── BOOK MANAGEMENT ──────────────────────", None,  None),
    ("1",  "Add New Book",               "book"),
    ("2",  "Remove Book",                "book"),
    ("3",  "Search Books",               "book"),
    ("── STUDENT MANAGEMENT ───────────────────", None,  None),
    ("4",  "Register New Student",       "student"),
    ("5",  "Search Students",            "student"),
    ("── TRANSACTIONS ─────────────────────────", None,  None),
    ("6",  "Issue Book to Student",      "txn"),
    ("7",  "Return Book",                "txn"),
    ("── REPORTS ──────────────────────────────", None,  None),
    ("8",  "Reports & Analytics",        "report"),
    ("── SYSTEM ───────────────────────────────", None,  None),
    ("0",  "Exit",                       "sys"),
]


def print_main_menu(lib: LibraryManager) -> None:
    """Print main menu with live stats badge."""
    print(f"{GREEN}{BANNER}{RESET}")
    separator("─")

    # Live stats line — uses a function call, not raw arithmetic in template
    stats = lib.statistics()
    active = stats["Active Borrows"]
    overdue = stats["Overdue Books"]
    print(
        f"  Library: {BOLD}{lib.library_name}{RESET}  |  "
        f"Books: {stats['Total Books (Titles)']}  |  "
        f"Students: {stats['Total Students']}  |  "
        f"Active: {active}  |  "
        f"{YELLOW}Overdue: {overdue}{RESET}"
    )
    separator("─")

    for item in MAIN_MENU_OPTIONS:      # <-- loop over menu options array
        key, label, _ = item
        if label is None:               # section header
            print(f"\n  {CYAN}{key}{RESET}")
        else:
            print(f"    {BOLD}[{key}]{RESET} {label}")

    separator()


def run() -> None:
    """Main application loop."""
    # Create library instance (Object)
    lib = LibraryManager("City College Library")

    # Seed with sample data (arrays of books & students)
    seed_library(lib)

    clear_screen()

    # ── Main event loop ──────────────────────
    while True:                         # <-- main loop
        print_main_menu(lib)
        choice = get_input("Enter your choice", required=False) or "0"
        clear_screen()

        # Dispatch table (dict maps key → function)
        dispatch = {
            "1": lambda: menu_add_book(lib),
            "2": lambda: menu_remove_book(lib),
            "3": lambda: menu_search_books(lib),
            "4": lambda: menu_register_student(lib),
            "5": lambda: menu_search_students(lib),
            "6": lambda: menu_issue_book(lib),
            "7": lambda: menu_return_book(lib),
            "8": lambda: menu_reports(lib),
        }

        if choice == "0":
            print(f"\n{GREEN}  Thank you for using the Library System. Goodbye! 👋{RESET}\n")
            break
        elif choice in dispatch:
            dispatch[choice]()          # call the matching function
        else:
            warning("Invalid option. Please choose from the menu.")

        input(f"\n  {CYAN}Press Enter to return to main menu…{RESET}")
        clear_screen()


if __name__ == "__main__":
    run()
