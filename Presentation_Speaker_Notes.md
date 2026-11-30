# Speaker Notes — Library Book Issue & Return System
**Presenter:** Karri Kesava Satya Harish (Roll No: 19, Class: CSE-15)  
**Lab / Course:** Visual Programming and Dot Net Technologies Lab  
**Supervisor:** Mr. Arpan Garg | **HOD:** Dr. Madhu Kirola  

---

### Slide 1: Title Slide
> **What to say:**  
> "Good morning/afternoon respected Sir, Ma'am, and my dear classmates. My name is Karri Kesava Satya Harish, Roll Number 19, from CSE-15. Today I am presenting my project for the Visual Programming and Dot Net Technologies Lab, titled **Library Book Issue & Return System**, developed under the guidance of Mr. Arpan Garg and our HOD, Dr. Madhu Kirola."
>
> **Transition:** "Let's begin by looking at why we built this system and the problems it solves."

---

### Slide 2: Introduction & Problem Statement
> **What to say:**  
> "In many colleges and departmental libraries, book circulation is still tracked using manual paper registers or basic spreadsheets. This creates five major problems: first, inventory drift—where the register says a book is available, but it's actually missing or already issued; second, students have no instant way to check if a book is on the shelf; third, staff cannot easily enforce borrowing limits or stop duplicate issues; fourth, calculating overdue fines manually across dates is error-prone and leads to uncollected fines; and fifth, librarians have no real-time analytics.
> 
> To solve this, I built a **dual-interface Library Management System**: it offers an Apple-inspired Glassmorphic Web Application using Flask, as well as a fast Command Line Interface (CLI), both backed by a persistent SQLite database."

---

### Slide 3: Objectives of the Project
> **What to say:**  
> "Our project focuses on six clear engineering objectives:
> 1. **Relational Database Core:** Designing normalized tables—`books`, `students`, and `borrow_records`—using SQLAlchemy ORM and SQLite.
> 2. **Strict Quota Enforcement:** Automatically limiting each student to a maximum of 3 books at a time and blocking duplicate copies of the same title.
> 3. **Automated Fine Engine:** Using date arithmetic to charge ₹5.00 per day for any book returned after the 14-day loan period.
> 4. **Modern Web UI:** Providing a clean, responsive, glassmorphic web interface.
> 5. **CLI Mode:** Offering a lightweight terminal interface with ASCII tables for quick administrative tasks.
> 6. **Real-Time Analytics:** Giving librarians live counts of active borrows, overdue books, and genre or branch breakdowns."

---

### Slide 4: Theoretical Background
> **What to say:**  
> "Theoretically, the project brings together three core computer science pillars:
> - **Object-Oriented Programming (OOP):** Every entity—Book, Student, and BorrowRecord—encapsulates its own state and behavior, like `is_available()` and `calculate_fine()`. Complex logic is abstracted behind clean methods such as `record.close()`.
> - **RDBMS & ACID Properties:** Using SQLite with SQLAlchemy ensures Atomicity, Consistency, Isolation, and Durability. For example, when a book is issued, decrementing the copy count and creating the borrow record happen in one atomic transaction.
> - **MVC Architecture:** `db_models.py` acts as the Model, our Jinja2 HTML templates and CSS act as the View, and `app.py` and `library.py` act as the Controller."

---

### Slide 5: System Design & Architecture
> **What to say:**  
> "On the left, you can see our **Three-Tier Architecture**:
> - **Tier 1 (Presentation):** Our Web UI and Terminal CLI.
> - **Tier 2 (Application Logic):** The Flask WSGI router and `LibraryManager` controller that enforce all business rules.
> - **Tier 3 (Persistence):** SQLAlchemy ORM connected to `library.db` in SQLite.
>
> On the right is our **Entity-Relationship Schema**. We have three tables: `books` (with `book_id` like B001), `students` (with `student_id` like S001 and a unique `roll_number`), and `borrow_records` (with `record_id` like R0001 and foreign keys linking `student_id` and `book_id`)."

---

### Slide 6: Detailed Explanation of Modules & Business Rules
> **What to say:**  
> "The codebase is cleanly modularized. `app.py` handles all web routes and flash notifications, `db_models.py` defines our SQLAlchemy tables, `library.py` and `models.py` power the OOP core and CLI, and `menus.py` and `utils.py` handle terminal formatting and input validation.
>
> On the right are the five strict institutional rules enforced in code:
> - Maximum **3 books** per student.
> - **14-day** loan period.
> - **No duplicate issues** of the same book to the same student.
> - **Stock protection**, blocking issues when `available_copies == 0` and preventing deletion of books that still have copies issued out.
> - **₹5.00/day** overdue fine."

---

### Slide 7: Step-by-Step Working of the Model
> **What to say:**  
> "Let's trace the two core workflows step by step:
> - **For Issuing a Book:** First, the system checks that both Student ID and Book ID exist. Second, it checks that the student doesn't already have that book. Third, it verifies the student has fewer than 3 active borrows. Fourth, it confirms `available_copies > 0`. Finally, it decrements `available_copies` by 1, sets `due_date = today + 14 days`, and commits the transaction.
> - **For Returning a Book:** It locates the active borrow record (`is_returned == False`), records today's date as `return_date`, calculates `overdue_days`, computes `Fine = max(0.0, overdue_days * 5)`, increments `available_copies` back by 1, and commits to the database."

---

### Slide 8: Implementation Details & Tech Stack
> **What to say:**  
> "Here is our technology stack: Python 3.12 and Flask 3.0 for the backend, SQLite and Flask-SQLAlchemy for persistence, HTML5/Jinja2/CSS3 for the glassmorphic web frontend, and ANSI terminal formatting for the CLI.
>
> At the bottom is the actual `calculate_fine()` and `close()` implementation from `db_models.py`. Notice how clean and bug-resistant it is: `max(0.0, overdue_days * FINE_PER_DAY)` guarantees that early or on-time returns always yield ₹0.00 fine, while late returns automatically compute the exact penalty."

---

### Slide 9: Working Model Demonstration — Dashboard & Book Catalog
> **What to say:**  
> "Now let's look at the live working application running on `http://127.0.0.1:5000`:
> - On the left is the **Analytics Overview Dashboard**. It shows live counts—10 Books, 8 Students, Active Borrows, and Overdue Books—along with Quick Action cards and the Recent Transactions table.
> - On the right is the **Book Catalog** (`/books`). Librarians can search by title or author, filter by All, Available, or Issued, and see green availability bars like `3/3` or `2/2` at a glance."

---

### Slide 10: Working Model Demonstration — Issue, Return & Students
> **What to say:**  
> "Here are the remaining core screens of the working model:
> - **Issue Book (`/issue`):** The student dropdown automatically filters out anyone who already has 3 books, and the book dropdown only shows titles with available copies.
> - **Return Book (`/return`):** Shows currently issued books with a countdown of days remaining until the due date, and automatically computes any overdue fine on submission.
> - **Students Directory (`/students`):** Displays member cards with roll numbers, branch badges, current borrow quota like `0/3`, and a 'View History' link for individual audit trails."

---

### Slide 11: Test Cases and Verification Results
> **What to say:**  
> "To verify reliability, I wrote an automated test suite (`run_tests.py`) covering **13 unit and integration test cases**, and **all 13 passed (100% pass rate)**.
> - `TC-01` to `TC-08` test our core OOP logic: adding books, registering students, issuing, blocking duplicate issues, blocking a 4th book beyond the 3-book limit, calculating a ₹25.00 fine for a 5-day overdue return, blocking deletion of an issued book, and keyword searching.
> - `TC-09` to `TC-13` test our Flask web routes (`/`, `/books`, `/issue`, `/return`) and the `/api/stats` JSON endpoint."

---

### Slide 12: Applications, Limitations & Future Scope
> **What to say:**  
> "In terms of **applications**, this system is ready for college libraries, departmental seminar libraries like our CSE department, school media centers, and corporate resource hubs.
>
> For **limitations and future scope**: currently it runs on a single-node SQLite database with manual fine clearance. In future versions, we can migrate to Cloud PostgreSQL for multi-campus concurrency, add Role-Based Access Control (RBAC) for separate Admin and Student logins, integrate USB Barcode/RFID scanners, add automated SMS/Email due-date reminders, and connect UPI/Razorpay for online fine payments."

---

### Slide 13: Conclusion
> **What to say:**  
> "To conclude, the **Library Book Issue & Return System** successfully replaces error-prone manual registers with a fast, reliable, dual-interface platform. It strictly enforces institutional borrowing rules, automates ₹5/day fine calculations, and achieved a 100% pass rate across all 13 automated test cases—fulfilling all objectives of our Visual Programming and Dot Net Technologies Lab."

---

### Slide 14: References & Thank You
> **What to say:**  
> "These are the primary technical references consulted during development, including official Python, Flask, SQLAlchemy, and MDN documentation, as well as core Software Engineering and Database textbooks.
> 
> Thank you so much for your time and attention! I am happy to answer any questions you may have."

---

### Quick Viva / Q&A Preparation Tips
- **Q: Why did you include both a Web UI and a CLI?**  
  *A:* The Web UI gives librarians and students an intuitive, visual glassmorphic interface, while the CLI allows rapid administrative operations in low-resource or headless terminal environments—both sharing the exact same business rules.
- **Q: How do you prevent a student from borrowing more than 3 books?**  
  *A:* `StudentDB.can_borrow()` checks `len(self.borrowed_book_ids) < 3` (where `borrowed_book_ids` dynamically filters active, unreturned `BorrowRecordDB` rows), and the `/issue` route blocks the transaction before modifying the database.
- **Q: How is the overdue fine calculated?**  
  *A:* `BorrowRecordDB.calculate_fine()` computes `(check_date - due_date).days` and multiplies positive overdue days by `FINE_PER_DAY = 5` using `max(0.0, overdue_days * 5)`.
- **Q: How do you prevent data corruption if an error happens mid-transaction?**  
  *A:* All stock updates (`available_copies -= 1`) and `BorrowRecordDB` insertions are staged in `db.session` and committed together via `db.session.commit()` under SQLite's ACID transaction guarantees.
