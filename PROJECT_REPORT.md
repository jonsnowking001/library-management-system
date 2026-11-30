# MAJOR LAB PROJECT REPORT
# LIBRARY BOOK ISSUE & RETURN SYSTEM
**A Modern Dual-Interface Application with Relational Persistence, Inventory Control, Automated Overdue Fine Computation, and Interactive Web/CLI Interfaces**

![Uttaranchal University](report_assets/college_logo.png)

### DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING
### UTTARANCHAL INSTITUTE OF TECHNOLOGY (UIT)
### UTTARANCHAL UNIVERSITY, DEHRADUN
*(Accredited with NAAC Grade 'A+')*

---

### Candidate & Institutional Identification
- **Project Title:** Library Book Issue & Return System
- **Candidate Name:** KARRI KESAVA SATYA HARISH
- **University Roll Number:** 19
- **Class & Section:** CSE-15
- **Degree & Program:** Bachelor of Technology in Computer Science & Engineering
- **Course / Lab Name:** Visual Programming and Dot Net Technologies Lab
- **Project Supervisor / Guide:** Mr. Arpan Garg (Department of CSE)
- **Head of Department (HOD):** Dr. Madhu Kirola (Department of CSE)
- **Academic Session:** 2026 – 2027

---

## CERTIFICATE OF APPROVAL
This is to certify that the major laboratory project report entitled **"LIBRARY BOOK ISSUE & RETURN SYSTEM"** submitted by **KARRI KESAVA SATYA HARISH** (Roll No: **19**, Class: **CSE-15**) in partial fulfillment of the academic curriculum for the subject **"Visual Programming and Dot Net Technologies Lab"** towards the award of the degree of Bachelor of Technology in Computer Science and Engineering from Uttaranchal Institute of Technology, Uttaranchal University, Dehradun, is a bonafide record of the candidate's own work carried out under our supervision and guidance.

The project demonstrates a rigorous understanding and practical application of visual user interface engineering, Object-Oriented Programming (OOP) concepts, Relational Database Management Systems (RDBMS), Model-View-Controller (MVC) architecture, and modern software development principles. To the best of our knowledge, the matter embodied in this report has not been submitted to any other University or Institution for the award of any degree or diploma.

<br><br>

| _____________________ | _____________________ |
| :---: | :---: |
| **Project Supervisor / Guide**<br>**Mr. Arpan Garg**<br>Department of CSE<br>Uttaranchal University | **Head of Department**<br>**Dr. Madhu Kirola**<br>Department of CSE<br>Uttaranchal University |

<br>
**Date:** ____________________  
**Place:** Dehradun, Uttarakhand

---

## CANDIDATE'S DECLARATION
I, **KARRI KESAVA SATYA HARISH**, student of Bachelor of Technology in Computer Science and Engineering, Class **CSE-15**, bearing University Roll Number **19**, hereby declare that the project entitled **"LIBRARY BOOK ISSUE & RETURN SYSTEM"** is an authentic, original piece of software engineering work developed and documented by me for the **"Visual Programming and Dot Net Technologies Lab"** at the Department of Computer Science and Engineering, Uttaranchal Institute of Technology, Uttaranchal University, Dehradun.

All algorithms, source code modules, database schemas, and verification test cases presented in this document represent my own independent engineering effort.

---

## ACKNOWLEDGEMENT
I express my profound gratitude to **Dr. Madhu Kirola**, Head of Department (HOD), Department of Computer Science and Engineering, Uttaranchal Institute of Technology, Uttaranchal University, Dehradun, for her steadfast administrative support, encouragement, and for providing the computational laboratory facilities that fostered the successful completion of this project.

I am deeply indebted to my respected Project Supervisor and Lab Mentor, **Mr. Arpan Garg**, for his insightful guidance, meticulous technical advice, and continuous encouragement throughout the software design, UI implementation, and database validation phases. His mentorship in evaluating practical workflows and interface design was instrumental.

Finally, I extend my heartfelt appreciation to my family and classmates in **CSE-15** for their support.

---

## ABSTRACT
Efficient cataloging and circulation of physical books represent fundamental operational requirements for modern academic institutions and knowledge resource centers. Traditional manual record-keeping methodologies—characterized by physical log registers, paper borrower cards, and fragmented spreadsheets—exhibit critical vulnerabilities: inventory drift, unmonitored lending quotas, missed return deadlines, uncollected overdue penalties, and an absence of unified analytical visibility. To address these systemic bottlenecks, this project presents the engineering, implementation, and empirical validation of the **Library Book Issue & Return System**, a production-ready, dual-interface software platform developed for the **Visual Programming and Dot Net Technologies Lab** curriculum using Python, Flask, SQLAlchemy ORM, and SQLite.

The system introduces a cohesive dual-tier operational model: (1) a contemporary Apple-inspired Web Application featuring frosted-glass navigation sidebars, real-time statistical overview tiles, responsive book catalog filtering, interactive issue/return forms, and graphical circulation analytics; and (2) a high-speed Command Line Interface (CLI) engineered with ANSI-color formatting, ASCII tabular rendering, and interactive input validation routines tailored for rapid terminal administration and low-overhead environments. At the core of the system lies a normalized relational database schema comprising three interconnected tables—`books`, `students`, and `borrow_records`—enforcing ACID compliance and referential integrity via strict foreign keys.

Institutional policies are enforced through four inviolable business logic gates: (a) a strict maximum quota of 3 books per student at any given moment, (b) single-copy protection preventing duplicate simultaneous issues of identical titles, (c) automated shelf stock tracking preventing inventory underflow, and (d) an automated date-arithmetic penalty engine calculating overdue fines at ₹5.00 per late day beyond the standard 14-day lending period. Empirical testing through a suite of 13 automated unit and integration test cases demonstrated a 100% pass rate, validating state consistency, constraint adherence, and HTTP RESTful reliability.

**Keywords:** Visual Programming, Dot Net Technologies Lab, Library Management System, Object-Oriented Programming, Flask Web Framework, SQLAlchemy ORM, SQLite Relational Storage, Automated Overdue Fine Calculation, Glassmorphism UI, ACID Transactions, RESTful API.

---

## TABLE OF CONTENTS
1. [Introduction & Project Motivation](#chapter-1-introduction--project-motivation)
2. [Theoretical Background & Literature Survey](#chapter-2-theoretical-background--literature-survey)
3. [Problem Statement, Feasibility & Objectives](#chapter-3-problem-statement-feasibility--objectives)
4. [Software Requirement Specification (SRS)](#chapter-4-software-requirement-specification-srs)
5. [System Design & Architecture](#chapter-5-system-design--architecture)
6. [Detailed Algorithms & Working Procedures](#chapter-6-detailed-algorithms--working-procedures)
7. [Implementation Details & Code Walkthrough](#chapter-7-implementation-details--code-walkthrough)
8. [Working Model Screenshots & User Interface](#chapter-8-working-model-screenshots--user-interface)
9. [Test Cases, Verification & Results](#chapter-9-test-cases-verification--results)
10. [Applications & Target Beneficiaries](#chapter-10-applications--target-beneficiaries)
11. [Limitations & Future Scope](#chapter-11-limitations--future-scope)
12. [Conclusion](#chapter-12-conclusion)
13. [References / Bibliography](#chapter-13-references--bibliography)

---

## CHAPTER 1: INTRODUCTION & PROJECT MOTIVATION

### 1.1 Background & Context
Academic and research institutions rely heavily on libraries as intellectual engines that house textbooks, specialized monographs, reference encyclopedias, and archival literature. The circulation of these learning materials is the most frequent, critical transaction performed in any academic campus. Every single day, hundreds of volumes are borrowed, renewed, or returned by students and faculty members. Consequently, the operational efficiency, speed, and accuracy of the library circulation desk directly impact academic productivity and resource accessibility.

Historically, educational institutions managed circulation using physical ledger books, indexed card catalogs (such as the Dewey Decimal register), and stamped paper borrowing slips. Even today, many departmental seminar libraries and smaller institutional branches rely on fragmented spreadsheets or informal record books. These traditional mechanisms suffer from intrinsic human errors: borrowing records are frequently misplaced, duplicate titles cannot be tracked in real time, students borrow beyond permissible limits, and late returns frequently escape overdue penalties because manual calculation across dates is arduous and inconsistently applied.

### 1.2 Visual Programming and Dot Net Technologies Lab Context
To eliminate these friction points, modern software engineering methodologies provide the tools required to create automated, auditable, and resilient library systems. As part of the **Visual Programming and Dot Net Technologies Lab** curriculum, this project explores how visual user interfaces, form-based event-driven processing, and relational data bindings work in synergy to create an efficient user experience. By replacing paper registries with a centralized relational database and providing intuitive visual and terminal interfaces, administrative overhead is reduced to zero. Book availability can be determined in milliseconds, overdue days are tracked with mathematical precision, and lending quotas are strictly enforced by software algorithms without requiring human discretion.

### 1.3 Scope of the Project
- **Full Catalog Management:** Dynamic addition, deletion, searching, and filtering of books across diverse genres, monitoring total copies and available shelf stock in real time.
- **Comprehensive Student Registry:** Enrollment of students with unique roll number validation, tracking department branches and historical borrowing activities.
- **Strict Policy Validation:** Automated enforcement of institutional rules, specifically restricting each student to a maximum of 3 concurrent books and preventing duplicate borrows of the same title.
- **Automated Overdue Penalty Engine:** Dynamic calculation of overdue days beyond a 14-day lending period, levying a precise fine of ₹5.00 per day upon check-in.
- **Dual Interaction Modes:** Coexistence of an Apple-inspired glassmorphic Web UI and an ANSI-colored Command-Line Interface (CLI).
- **Analytical Business Intelligence:** Live dashboard reporting total titles, active borrowings, overdue volumes, genre distributions, and accumulated fine collections.

---

## CHAPTER 2: THEORETICAL BACKGROUND & LITERATURE SURVEY

### 2.1 Comparative Analysis

| Operational Parameter | Manual Register System | Early Desktop Software | Proposed System (Harish, CSE-15) |
|:---|:---|:---|:---|
| **Stock Tracking** | Manual card searching; high error rate | Local desktop only; prone to index corruption | Real-time shelf availability with live status badges |
| **Borrow Quota Control** | Relies entirely on human memory/checking | Partial validation; easy to bypass | Strict automated gate: 3 books max, duplicate check |
| **Overdue Fine Calculation** | Manual calendar subtraction; error-prone | Basic static rules; often manual input | Dynamic date arithmetic: exact ₹5.00/day fine formula |
| **User Interface** | Paper records and registers | Clunky Windows 98/XP GUI dialogs | Modern Apple-inspired Glassmorphic Web UI + CLI |
| **Persistence Engine** | Physical filing cabinets | Raw CSV / Access database files | ACID-compliant SQLite schema via SQLAlchemy ORM |

### 2.2 Core Concepts
- **Visual Programming & Form State Management:** Responsive input binding, dynamic client feedback, and visual progress indicators.
- **Object-Oriented Programming (OOP):** Encapsulation of domain logic (`BookDB`, `StudentDB`, `BorrowRecordDB`), abstraction of transaction state, and modular entity modeling.
- **ACID Relational Storage:** SQLite and SQLAlchemy ORM guaranteeing atomicity, consistency, isolation, and durability.
- **Model-View-Controller (MVC) Pattern:** Strict separation of data models, HTML/Jinja2 templates, and Flask controllers.

---

## CHAPTER 3: PROBLEM STATEMENT, FEASIBILITY & OBJECTIVES
1. Elimination of inventory discrepancies and stock drift.
2. Programmatic enforcement of borrowing limits (3 books max).
3. Automated fine assessment assessed at ₹5.00 per overdue day beyond 14 days.
4. Cohesive dual-interface user experience (Web UI + Command-Line Interface).

---

## CHAPTER 4: SOFTWARE REQUIREMENT SPECIFICATION (SRS)

| Component | Minimum Specification | Recommended Specification |
|:---|:---|:---|
| **CPU** | Intel Core i3 / AMD Ryzen 3 (1.8 GHz) | Intel Core i5 / Apple Silicon M-Series |
| **RAM** | 2 GB DDR3 | 4 GB to 8 GB DDR4/DDR5 |
| **Storage** | 200 MB free space | 1 GB SSD storage |
| **OS** | Windows 10 / Linux / macOS | Windows 11 / Ubuntu 22.04 LTS |
| **Runtime** | Python 3.10+ | Python 3.12+ (Flask 3.0, SQLAlchemy 3.1) |

---

## CHAPTER 5: SYSTEM DESIGN & ARCHITECTURE

### Relational Data Dictionary

| Table | Attribute Name | Data Type | Constraints | Description |
|:---|:---|:---|:---|:---|
| **books** | `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Internal primary key |
| **books** | `book_id` | VARCHAR(10) | UNIQUE, NOT NULL | Business ID (e.g., B001) |
| **books** | `title` | VARCHAR(200) | NOT NULL | Title of the publication |
| **books** | `author` | VARCHAR(200) | NOT NULL | Author/Creator name |
| **books** | `genre` | VARCHAR(100) | NOT NULL | Subject genre (e.g., Technology) |
| **books** | `total_copies` | INTEGER | NOT NULL, DEFAULT 1 | Total inventory count |
| **books** | `available_copies` | INTEGER | NOT NULL, DEFAULT 1 | Live stock on shelf |
| **students** | `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Internal primary key |
| **students** | `student_id` | VARCHAR(10) | UNIQUE, NOT NULL | Business ID (e.g., S001) |
| **students** | `name` | VARCHAR(200) | NOT NULL | Student full legal name |
| **students** | `roll_number` | VARCHAR(50) | UNIQUE, NOT NULL | University roll number |
| **students** | `branch` | VARCHAR(100) | NOT NULL | Academic branch (e.g., CSE-15) |
| **borrow_records** | `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Internal primary key |
| **borrow_records** | `record_id` | VARCHAR(10) | UNIQUE, NOT NULL | Transaction ID (e.g., R0001) |
| **borrow_records** | `student_id` | VARCHAR(10) | FOREIGN KEY &rarr; students | Borrower identifier |
| **borrow_records** | `book_id` | VARCHAR(10) | FOREIGN KEY &rarr; books | Borrowed book identifier |

---

## CHAPTER 6: DETAILED ALGORITHMS & WORKING PROCEDURES

### Book Issue Algorithm
```text
Algorithm IssueBook(student_id, book_id):
  1. Retrieve student record for student_id. If missing -> Return Error.
  2. Retrieve book record for book_id. If missing -> Return Error.
  3. If book_id in student.borrowed_book_ids:
         Return Error("Student already has this book.")
  4. If length(student.borrowed_book_ids) >= 3:
         Return Error("Borrow limit reached (3 books max).")
  5. If book.available_copies <= 0:
         Return Error("No copies available on shelf.")
  6. book.available_copies = book.available_copies - 1
  7. Generate unique record_id (e.g., R0001)
  8. issue_date = CurrentDate()
  9. due_date = CurrentDate() + 14 Days
 10. Commit BorrowRecord to database
 11. Return Success("Book issued successfully.")
```

### Book Return & Overdue Fine Algorithm
```text
Algorithm ReturnBook(student_id, book_id):
  1. Match active BorrowRecord where student_id == student_id, book_id == book_id, is_returned == False.
  2. If not found -> Return Error("No active borrow record found.")
  3. return_date = CurrentDate()
  4. overdue_days = (return_date - record.due_date).days
  5. If overdue_days > 0:
         record.fine_amount = overdue_days * 5.00
     Else:
         record.fine_amount = 0.00
  6. record.is_returned = True
  7. record.return_date = return_date
  8. book.available_copies = book.available_copies + 1
  9. Commit database transaction
 10. Return Success("Book returned. Fine: ₹" + record.fine_amount)
```

---

## CHAPTER 7: IMPLEMENTATION DETAILS & CODE WALKTHROUGH

### Core Database Model Implementation (`db_models.py`)
```python
from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()
FINE_PER_DAY     = 5     # ₹5 per overdue day
LOAN_PERIOD_DAYS = 14    # 2-week lending window
MAX_BORROW_LIMIT = 3     # books per student limit

class BorrowRecordDB(db.Model):
    __tablename__ = "borrow_records"
    id          = db.Column(db.Integer, primary_key=True, autoincrement=True)
    record_id   = db.Column(db.String(10), unique=True, nullable=False)
    student_id  = db.Column(db.String(10), db.ForeignKey("students.student_id"), nullable=False)
    book_id     = db.Column(db.String(10), db.ForeignKey("books.book_id"), nullable=False)
    issue_date  = db.Column(db.Date, nullable=False, default=date.today)
    due_date    = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date, nullable=True)
    fine_amount = db.Column(db.Float, default=0.0)
    is_returned = db.Column(db.Boolean, default=False)

    def calculate_fine(self):
        check_date = self.return_date if self.return_date else date.today()
        overdue_days = (check_date - self.due_date).days
        self.fine_amount = max(0.0, overdue_days * FINE_PER_DAY)
        return self.fine_amount

    def close(self):
        self.return_date = date.today()
        self.is_returned = True
        return self.calculate_fine()
```

---

## CHAPTER 8: WORKING MODEL SCREENSHOTS & USER INTERFACE

### 8.1 Analytics Overview Dashboard
![Analytics Dashboard](report_assets/screenshot_dashboard.png)
*Figure 8.1: Live Web Application Dashboard (`http://127.0.0.1:5000/`) displaying real-time metrics (Total Books: 10, Students: 8, Active: 0, Overdue: 0) and quick action tiles.*

---

### 8.2 Interactive Book Catalog & Filter Bar
![Book Catalog](report_assets/screenshot_books_catalog.png)
*Figure 8.2: Interactive Book Catalog (`http://127.0.0.1:5000/books`) showcasing real-time shelf availability progress bars, genre labels, and instant search.*

---

### 8.3 Book Issue Portal with Quota Check
![Issue Book](report_assets/screenshot_issue_book.png)
*Figure 8.3: Book Issue Interface (`http://127.0.0.1:5000/issue`) dynamically restricting student selection to members with remaining quota (< 3 books).*

---

### 8.4 Book Return Processing & Fine Engine
![Return Book](report_assets/screenshot_return_book.png)
*Figure 8.4: Book Return Portal (`http://127.0.0.1:5000/return`) displaying currently issued volumes, remaining loan days, and automated fine calculation.*

---

### 8.5 Registered Students Directory
![Students Directory](report_assets/screenshot_students.png)
*Figure 8.5: Registered Students Directory (`http://127.0.0.1:5000/students`) showing member cards, university roll numbers, active borrow counts (0/3), and history view.*

---

## CHAPTER 9: TEST CASES, VERIFICATION & RESULTS

All test cases were executed automatically using `run_tests.py`. **13 out of 13 tests passed (100% Pass Rate).**

| Test ID | Test Objective | Input Data / Action | Expected Result | Actual Result | Status |
|:---|:---|:---|:---|:---|:---:|
| **TC-01** | Add Book to Catalog | `add_book('Clean Code', copies=2)` | Book added; copies=2/2 | `B001, copies=2/2` | **PASS** |
| **TC-02** | Register Student | `register_student('Karri Harish', 'CSE15-19')` | Student registered with 0 borrowed books | `S001, borrowed=0` | **PASS** |
| **TC-03** | Issue Available Book | `issue_book(student, book)` | Success=True; copies decremented to 1 | `Success=True, copies=1` | **PASS** |
| **TC-04** | Duplicate Issue Prevention | `issue_book(same student, same book)` | Success=False (duplicate blocked) | `Success=False, 'already has book'` | **PASS** |
| **TC-05** | Enforce Max Quota | Issue 4th book to same student | Success=False (limit reached) | `Success=False, 'Borrow limit reached'` | **PASS** |
| **TC-06** | Overdue Fine Calculation | Return book with `due_date = today - 5` | Success=True; Fine=₹25.00 | `Success=True, Fine=₹25.00, copies=2` | **PASS** |
| **TC-07** | Delete Book with Copy Out | `remove_book(book with copy issued)` | Remove=False; deletion blocked | `Remove=False` | **PASS** |
| **TC-08** | Search Books by Keyword | `search_books('Clean')` | 1 matching book ('Clean Code') | `Found 1: ['Clean Code']` | **PASS** |
| **TC-09** | GET / (Dashboard Route) | HTTP GET `/` | HTTP 200 with dashboard metrics | `HTTP 200` | **PASS** |
| **TC-10** | GET /books?filter=available | HTTP GET `/books?filter=available` | HTTP 200 with available books | `HTTP 200` | **PASS** |
| **TC-11** | POST /issue (Web Route) | Form POST `student_id` & `book_id` | HTTP 200 & success flash message | `HTTP 200, issued=True` | **PASS** |
| **TC-12** | POST /return (Web Route) | Form POST return parameters | HTTP 200 & return confirmation flash | `HTTP 200, returned=True` | **PASS** |
| **TC-13** | GET /api/stats (JSON API) | HTTP GET `/api/stats` | HTTP 200 & valid JSON metrics | `HTTP 200, JSON valid` | **PASS** |

---

## CHAPTER 10: APPLICATIONS & TARGET BENEFICIARIES
- **Collegiate Institutions & Departments:** Handles semester circulation across thousands of students in departments like Computer Science & Engineering.
- **Departmental Research Laboratories:** Lightweight standalone tracking of specialized monographs, IEEE compendiums, and manuals.
- **School Media Centers & Public Reading Rooms:** Intuitive web catalog lookup for students paired with terminal commands for administrative staff.

---

## CHAPTER 11: LIMITATIONS & FUTURE SCOPE
- **Current Limitations:** Single-branch SQLite file storage; manual cash clearance of audited fines.
- **Future Enhancements:**
  1. Role-Based Access Control (RBAC) separating student portals from librarian management.
  2. Barcode & RFID hardware scanner integration for contactless checkout.
  3. Automated SMS and Email overdue alert notifications.
  4. UPI / Razorpay digital payment gateway integration for automated fine clearance.
  5. Cloud PostgreSQL migration and Docker containerization.

---

## CHAPTER 12: CONCLUSION
The **Library Book Issue & Return System** successfully fulfills all software engineering and academic objectives. Developed by **Karri Kesava Satya Harish** (Roll No: **19**, Class: **CSE-15**) for the **Visual Programming and Dot Net Technologies Lab** at Uttaranchal University, Dehradun, under the mentorship of **Mr. Arpan Garg** and leadership of **Dr. Madhu Kirola**, the project demonstrates how Object-Oriented design, Relational Storage (SQLite/SQLAlchemy), and Model-View-Controller web development eliminate data discrepancies and manual administrative friction.

Backed by an Apple-inspired Web Portal, an administrative CLI, and 100% automated test verification across 13 test cases, the application delivers a dependable, scalable foundation ready for deployment in academic and research libraries.

---

## CHAPTER 13: REFERENCES / BIBLIOGRAPHY
1. **Python Software Foundation.** (2024). *Python 3.12 Documentation: Data Structures, Standard Library, and datetime Module.* https://docs.python.org/3/
2. **Grinberg, M.** (2018). *Flask Web Development: Developing Web Applications with Python* (2nd ed.). O'Reilly Media.
3. **Bayer, M.** (2024). *SQLAlchemy Documentation: The Python SQL Toolkit and Object Relational Mapper.* https://docs.sqlalchemy.org/
4. **Silberschatz, A., Korth, H. F., & Sudarshan, S.** (2020). *Database System Concepts* (7th ed.). McGraw-Hill Education.
5. **Pressman, R. S., & Maxim, B. R.** (2020). *Software Engineering: A Practitioner's Approach* (9th ed.). McGraw-Hill Education.
6. **Martin, R. C.** (2008). *Clean Code: A Handbook of Agile Software Craftsmanship.* Prentice Hall.
7. **Sommerville, I.** (2016). *Software Engineering* (10th ed.). Pearson Education.
8. **Mozilla Developer Network (MDN).** (2024). *CSS Glassmorphism, CSS Grid Layout, and Responsive Design Patterns.* https://developer.mozilla.org/
9. **SQLite Development Team.** (2024). *SQLite Database Engine Architecture and ACID Compliance Specifications.* https://www.sqlite.org/
10. **Pallets Projects.** (2024). *Jinja2 Template Designer Documentation.* https://jinja.palletsprojects.com/
