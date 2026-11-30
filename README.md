# 📚 Library Book Issue & Return System

A modern, Apple-inspired **Library Management System** built with **Python**, **Flask**, and **SQLite (SQLAlchemy)** for managing books, tracking student borrowing records, calculating overdue fines, and viewing library analytics.

Includes both a **full-featured Web Application** and a **CLI version**.

---

## ✨ Features

- **Apple-Inspired Web UI** — Clean frosted-glass sidebar, translucent top bar, pill buttons, responsive cards, and smooth animations.
- **Persistent SQLite Database** — All books, students, and borrow/return transactions are stored in `library.db` via Flask-SQLAlchemy.
- **Book Catalog Management** — Add, search, filter (All / Available / Currently Issued), and remove books with live copy availability tracking.
- **Student Management** — Register students (with unique roll number validation), search by name or roll number, and view individual borrowing history.
- **Book Issue & Return** — Issue books (enforces max 3 books per student, 14-day loan period) and process returns with automatic overdue fine calculation (`₹5/day`).
- **Reports & Analytics** — Live statistics dashboard, Books by Genre chart, Students by Branch chart, and Overdue Books tracker.
- **Pre-seeded Sample Data** — Automatically seeds 10 books and 8 students on first run.

---

## 🧠 Core Programming Concepts Covered

| Concept | Implementation |
|---------|---------------|
| **Classes & Objects** | `BookDB`, `StudentDB`, `BorrowRecordDB` ([db_models.py](db_models.py)), `Book`, `Student`, `BorrowRecord` ([models.py](models.py)), `LibraryManager` ([library.py](library.py)) |
| **Arrays / Lists** | `borrowed_book_ids[]`, query result lists, `MAIN_MENU_OPTIONS[]`, sample data arrays |
| **Loops** | Searching, filtering, fine calculations, table rendering, and Jinja `{% for %}` template loops |
| **Functions** | Flask route handlers, ID generators, statistics aggregators, CLI menu handlers, and input validators |

---

## 📁 Project Structure

```
LIBRARY MANAGER/
├── app.py                  # Flask web server & SQLite routes (Web entry point)
├── db_models.py            # SQLAlchemy database models (BookDB, StudentDB, BorrowRecordDB)
├── templates/              # Jinja2 HTML templates
│   ├── base.html           # Sidebar & topbar layout
│   ├── dashboard.html      # Overview stats & recent transactions
│   ├── books.html          # Book catalog with search & filters
│   ├── add_book.html       # Add new book form
│   ├── students.html       # Student directory cards
│   ├── add_student.html    # Register student form
│   ├── student_detail.html # Individual student borrow history
│   ├── issue.html          # Issue book form & available books
│   ├── return.html         # Return book form & active borrows
│   └── reports.html        # Analytics charts & overdue tracker
├── static/
│   └── style.css           # Apple-inspired glassmorphism stylesheet
├── main.py                 # CLI entry point
├── library.py              # LibraryManager controller (CLI)
├── models.py               # Data classes (CLI)
├── menus.py                # Interactive CLI menus
├── seed_data.py            # Sample data loader (CLI)
├── utils.py                # Terminal formatting & input helpers
└── README.md               # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.10+**
- `pip`

### 1. Clone the Repository
```bash
git clone https://github.com/jonsnowking001/library-management-system.git
cd library-management-system
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy `.env.example` to `.env` and configure your environment variables:
```bash
cp .env.example .env
```
Supported variables in `.env`:
- `SECRET_KEY`: Cryptographic secret key used for session signing and CSRF tokens (required in production).
- `FLASK_ENV`: Application mode (`development` or `production`).
- `FLASK_DEBUG`: Set to `1` to enable debug mode in development (`0` in production).
- `PORT`: Server port (default `5000`).
- `SESSION_COOKIE_SECURE`: Set to `1` when serving over HTTPS (`0` for local HTTP).

### 4. Create an Administrator Account
Create an administrator account securely via the Flask CLI:
```bash
flask --app app create-admin
```

### 5. Run the Web Application
```bash
python app.py
```
Then open your browser and go to: **http://127.0.0.1:5000**

*(Optional) To run the CLI version instead:*
```bash
python main.py
```

### 6. Run Automated Tests
Execute the `pytest` test suite (uses an isolated temporary SQLite database):
```bash
pytest
```

---

## 📋 Library Rules

| Rule | Value |
|------|-------|
| Maximum books per student | **3 books** |
| Loan period | **14 days** |
| Overdue fine | **₹5 per day** |
| Duplicate issue | Blocked (same student cannot hold two copies of the same book) |
