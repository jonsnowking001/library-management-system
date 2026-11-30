"""
test_app.py — Comprehensive test suite for Library Management System.
Tests run against an ISOLATED temporary SQLite database (never production data).
"""
from datetime import date, timedelta
import re
from sqlalchemy.exc import IntegrityError

from app import db, next_book_id, next_student_id, next_record_id, seed_if_empty
from db_models import BookDB, StudentDB, BorrowRecordDB, AdminDB, LOAN_PERIOD_DAYS, FINE_PER_DAY
from tests.conftest import extract_csrf, get_fresh_csrf


# ═══════════════════════════════════════════════
#  1. AUTHENTICATION & AUTHORIZATION
# ═══════════════════════════════════════════════
class TestAuthentication:
    def test_login_page_loads(self, client):
        res = client.get("/login")
        assert res.status_code == 200
        assert b"Administrator Sign In" in res.data
        assert extract_csrf(res.data) is not None

    def test_valid_login(self, client, admin_user):
        token = extract_csrf(client.get("/login").data)
        res = client.post(
            "/login",
            data={"csrf_token": token, "username": "testadmin", "password": "StrongPass123!"},
            follow_redirects=True,
        )
        assert res.status_code == 200
        assert b"Welcome back, testadmin." in res.data
        assert b"Dashboard" in res.data

    def test_logout_via_get_rejected(self, auth_client):
        res = auth_client.get("/logout")
        assert res.status_code == 405

    def test_logout_via_post(self, auth_client):
        token = get_fresh_csrf(auth_client, "/")
        res = auth_client.post("/logout", data={"csrf_token": token}, follow_redirects=True)
        assert res.status_code == 200
        assert b"You have been signed out." in res.data
        # After logout, dashboard should redirect to login
        dash = auth_client.get("/")
        assert dash.status_code == 302
        assert "/login" in dash.location

    def test_invalid_login_does_not_reveal_which_field(self, client, admin_user):
        token = extract_csrf(client.get("/login").data)
        bad_user = client.post(
            "/login",
            data={"csrf_token": token, "username": "nonexistent", "password": "StrongPass123!"},
            follow_redirects=True,
        )
        assert b"Invalid username or password." in bad_user.data

        token2 = extract_csrf(bad_user.data)
        bad_pass = client.post(
            "/login",
            data={"csrf_token": token2, "username": "testadmin", "password": "WrongPassword"},
            follow_redirects=True,
        )
        assert b"Invalid username or password." in bad_pass.data

    def test_unauthenticated_access_blocked(self, client):
        for route in ["/", "/books", "/books/add", "/students", "/students/add",
                      "/students/S001", "/issue", "/return", "/reports", "/api/stats"]:
            res = client.get(route)
            assert res.status_code == 302, f"Route {route} should redirect unauthenticated user"
            assert "/login" in res.location

    def test_authenticated_access_and_api(self, auth_client):
        for route in ["/", "/books", "/books/add", "/students", "/students/add",
                      "/students/S001", "/issue", "/return", "/reports"]:
            res = auth_client.get(route)
            assert res.status_code == 200, f"Authenticated user should access {route}"

        api = auth_client.get("/api/stats")
        assert api.status_code == 200
        data = api.get_json()
        assert "Total Books (Titles)" in data
        assert "Total Fines Assessed" in data
        assert "Total Fine Collected" not in data


# ═══════════════════════════════════════════════
#  2. CSRF PROTECTION
# ═══════════════════════════════════════════════
class TestCSRF:
    def test_post_without_csrf_rejected(self, auth_client):
        """State-changing POST without CSRF token must be rejected."""
        res = auth_client.post(
            "/books/add",
            data={"title": "No CSRF", "author": "Auth", "genre": "Fiction", "copies": "1"},
            follow_redirects=True,
        )
        assert b"Session security token expired or invalid" in res.data

    def test_post_with_invalid_csrf_rejected(self, auth_client):
        res = auth_client.post(
            "/books/add",
            data={"csrf_token": "invalid-token", "title": "Bad", "author": "A", "genre": "Fiction", "copies": "1"},
            follow_redirects=True,
        )
        assert b"Session security token expired or invalid" in res.data

    def test_delete_without_csrf_rejected(self, auth_client):
        res = auth_client.post("/books/delete/B001", data={}, follow_redirects=True)
        assert b"Session security token expired or invalid" in res.data


# ═══════════════════════════════════════════════
#  3. BOOK CRUD, VALIDATION & FILTERING
# ═══════════════════════════════════════════════
class TestBooks:
    def test_missing_title(self, auth_client):
        token = get_fresh_csrf(auth_client, "/books/add")
        r = auth_client.post("/books/add", data={"csrf_token": token, "title": "  ", "author": "A", "genre": "Fiction", "copies": "2"}, follow_redirects=True)
        assert b"Book title, author, and genre are required." in r.data

    def test_missing_author(self, auth_client):
        token = get_fresh_csrf(auth_client, "/books/add")
        r = auth_client.post("/books/add", data={"csrf_token": token, "title": "T", "author": "", "genre": "Fiction", "copies": "2"}, follow_redirects=True)
        assert b"Book title, author, and genre are required." in r.data

    def test_missing_genre(self, auth_client):
        token = get_fresh_csrf(auth_client, "/books/add")
        r = auth_client.post("/books/add", data={"csrf_token": token, "title": "T", "author": "A", "genre": "", "copies": "2"}, follow_redirects=True)
        assert b"Book title, author, and genre are required." in r.data

    def test_invalid_copies_text(self, auth_client):
        token = get_fresh_csrf(auth_client, "/books/add")
        r = auth_client.post("/books/add", data={"csrf_token": token, "title": "T", "author": "A", "genre": "Fiction", "copies": "abc"}, follow_redirects=True)
        assert b"Number of copies must be a valid whole number." in r.data

    def test_zero_copies(self, auth_client):
        token = get_fresh_csrf(auth_client, "/books/add")
        r = auth_client.post("/books/add", data={"csrf_token": token, "title": "T", "author": "A", "genre": "Fiction", "copies": "0"}, follow_redirects=True)
        assert b"Number of copies must be greater than zero." in r.data

    def test_negative_copies(self, auth_client):
        token = get_fresh_csrf(auth_client, "/books/add")
        r = auth_client.post("/books/add", data={"csrf_token": token, "title": "T", "author": "A", "genre": "Fiction", "copies": "-3"}, follow_redirects=True)
        assert b"Number of copies must be greater than zero." in r.data

    def test_excessive_copies(self, auth_client):
        token = get_fresh_csrf(auth_client, "/books/add")
        r = auth_client.post("/books/add", data={"csrf_token": token, "title": "T", "author": "A", "genre": "Fiction", "copies": "1001"}, follow_redirects=True)
        assert b"cannot exceed 1,000" in r.data

    def test_add_valid_book(self, auth_client):
        token = get_fresh_csrf(auth_client, "/books/add")
        r = auth_client.post("/books/add", data={"csrf_token": token, "title": "Clean Architecture", "author": "Robert Martin", "genre": "Technology", "copies": "2"}, follow_redirects=True)
        assert b"added!" in r.data
        book = BookDB.query.filter_by(title="Clean Architecture").first()
        assert book is not None
        assert book.total_copies == 2
        assert book.available_copies == 2

    def test_search_and_filters(self, auth_client):
        # Search
        s = auth_client.get("/books?search=Python")
        assert b"Python Programming" in s.data
        # Available filter
        a = auth_client.get("/books?filter=available")
        assert a.status_code == 200
        # Issued filter
        i = auth_client.get("/books?filter=issued")
        assert i.status_code == 200

    def test_delete_book_get_rejected(self, auth_client):
        assert auth_client.get("/books/delete/B010").status_code == 405

    def test_delete_available_book(self, auth_client):
        token = get_fresh_csrf(auth_client, "/books")
        res = auth_client.post("/books/delete/B010", data={"csrf_token": token}, follow_redirects=True)
        assert b"removed." in res.data
        assert BookDB.query.filter_by(book_id="B010").first() is None

    def test_cannot_delete_book_with_active_borrow(self, auth_client):
        # Issue B001 to S001
        token = get_fresh_csrf(auth_client, "/issue")
        auth_client.post("/issue", data={"csrf_token": token, "student_id": "S001", "book_id": "B001"}, follow_redirects=True)
        # Try delete
        del_token = get_fresh_csrf(auth_client, "/books")
        res = auth_client.post("/books/delete/B001", data={"csrf_token": del_token}, follow_redirects=True)
        assert b"currently issued" in res.data
        assert BookDB.query.filter_by(book_id="B001").first() is not None


# ═══════════════════════════════════════════════
#  4. STUDENTS VALIDATION, SEARCH & HISTORY
# ═══════════════════════════════════════════════
class TestStudents:
    def test_missing_fields(self, auth_client):
        token = get_fresh_csrf(auth_client, "/students/add")
        r = auth_client.post("/students/add", data={"csrf_token": token, "name": " ", "roll_number": "CS999", "branch": "CS"}, follow_redirects=True)
        assert b"Student name, roll number, and branch are required." in r.data

    def test_duplicate_roll_number(self, auth_client):
        token = get_fresh_csrf(auth_client, "/students/add")
        r = auth_client.post("/students/add", data={"csrf_token": token, "name": "Dup", "roll_number": "CS2024001", "branch": "CS"}, follow_redirects=True)
        assert b"already registered" in r.data

    def test_case_insensitive_duplicate_roll(self, auth_client):
        token = get_fresh_csrf(auth_client, "/students/add")
        r = auth_client.post("/students/add", data={"csrf_token": token, "name": "Dup", "roll_number": "cs2024001", "branch": "CS"}, follow_redirects=True)
        assert b"already registered" in r.data

    def test_add_valid_student(self, auth_client):
        token = get_fresh_csrf(auth_client, "/students/add")
        r = auth_client.post("/students/add", data={"csrf_token": token, "name": "Neha Gupta", "roll_number": "cs2026101", "branch": "Computer Science"}, follow_redirects=True)
        assert b"registered!" in r.data
        student = StudentDB.query.filter_by(roll_number="CS2026101").first()
        assert student is not None

    def test_search(self, auth_client):
        s = auth_client.get("/students?search=Aarav")
        assert b"Aarav Sharma" in s.data

    def test_student_detail_and_history(self, auth_client):
        h = auth_client.get("/students/S001")
        assert h.status_code == 200
        assert b"Aarav Sharma" in h.data


# ═══════════════════════════════════════════════
#  5. ISSUE & RETURN WORKFLOW + FINE CALCULATION
# ═══════════════════════════════════════════════
class TestIssue:
    def test_invalid_student(self, auth_client):
        token = get_fresh_csrf(auth_client, "/issue")
        r = auth_client.post("/issue", data={"csrf_token": token, "student_id": "S999", "book_id": "B001"}, follow_redirects=True)
        assert b"not found." in r.data

    def test_invalid_book(self, auth_client):
        token = get_fresh_csrf(auth_client, "/issue")
        r = auth_client.post("/issue", data={"csrf_token": token, "student_id": "S001", "book_id": "B999"}, follow_redirects=True)
        assert b"not found." in r.data

    def test_valid_issue(self, auth_client):
        b10 = BookDB.query.filter_by(book_id="B010").first()
        before = b10.available_copies  # B010 has 1 copy
        token = get_fresh_csrf(auth_client, "/issue")
        r = auth_client.post("/issue", data={"csrf_token": token, "student_id": "S001", "book_id": "B010"}, follow_redirects=True)
        assert b"issued to" in r.data
        b10_after = BookDB.query.filter_by(book_id="B010").first()
        assert b10_after.available_copies == before - 1
        rec = BorrowRecordDB.query.filter_by(student_id="S001", book_id="B010", is_returned=False).first()
        assert rec is not None
        assert rec.due_date == date.today() + timedelta(days=LOAN_PERIOD_DAYS)

    def test_unavailable_book(self, auth_client):
        # Issue B010 (1 copy) to S001
        token = get_fresh_csrf(auth_client, "/issue")
        auth_client.post("/issue", data={"csrf_token": token, "student_id": "S001", "book_id": "B010"}, follow_redirects=True)
        # Try to issue same book to S002 — no copies left
        token2 = get_fresh_csrf(auth_client, "/issue")
        r = auth_client.post("/issue", data={"csrf_token": token2, "student_id": "S002", "book_id": "B010"}, follow_redirects=True)
        assert b"No copies of" in r.data

    def test_duplicate_active_borrow(self, auth_client):
        token = get_fresh_csrf(auth_client, "/issue")
        auth_client.post("/issue", data={"csrf_token": token, "student_id": "S001", "book_id": "B001"}, follow_redirects=True)
        token2 = get_fresh_csrf(auth_client, "/issue")
        r = auth_client.post("/issue", data={"csrf_token": token2, "student_id": "S001", "book_id": "B001"}, follow_redirects=True)
        assert b"already has" in r.data

    def test_three_book_limit(self, auth_client):
        for bid in ["B001", "B002", "B003"]:
            token = get_fresh_csrf(auth_client, "/issue")
            auth_client.post("/issue", data={"csrf_token": token, "student_id": "S001", "book_id": bid}, follow_redirects=True)
        token_lim = get_fresh_csrf(auth_client, "/issue")
        r = auth_client.post("/issue", data={"csrf_token": token_lim, "student_id": "S001", "book_id": "B004"}, follow_redirects=True)
        assert b"Borrow limit reached" in r.data

    def test_available_copies_decrease_once(self, auth_client):
        b4 = BookDB.query.filter_by(book_id="B004").first()
        before = b4.available_copies
        token = get_fresh_csrf(auth_client, "/issue")
        auth_client.post("/issue", data={"csrf_token": token, "student_id": "S001", "book_id": "B004"}, follow_redirects=True)
        assert BookDB.query.filter_by(book_id="B004").first().available_copies == before - 1


class TestReturn:
    def test_invalid_student(self, auth_client):
        token = get_fresh_csrf(auth_client, "/return")
        r = auth_client.post("/return", data={"csrf_token": token, "student_id": "S999", "book_id": "B001"}, follow_redirects=True)
        assert b"not found." in r.data

    def test_invalid_book(self, auth_client):
        token = get_fresh_csrf(auth_client, "/return")
        r = auth_client.post("/return", data={"csrf_token": token, "student_id": "S001", "book_id": "B999"}, follow_redirects=True)
        assert b"not found." in r.data

    def test_book_not_borrowed(self, auth_client):
        token = get_fresh_csrf(auth_client, "/return")
        r = auth_client.post("/return", data={"csrf_token": token, "student_id": "S001", "book_id": "B002"}, follow_redirects=True)
        assert b"has not borrowed" in r.data

    def test_valid_return(self, auth_client):
        # Issue first
        token = get_fresh_csrf(auth_client, "/issue")
        auth_client.post("/issue", data={"csrf_token": token, "student_id": "S002", "book_id": "B001"}, follow_redirects=True)
        before = BookDB.query.filter_by(book_id="B001").first().available_copies
        # Return
        ret_token = get_fresh_csrf(auth_client, "/return")
        r = auth_client.post("/return", data={"csrf_token": ret_token, "student_id": "S002", "book_id": "B001"}, follow_redirects=True)
        assert b"returned by" in r.data
        assert BookDB.query.filter_by(book_id="B001").first().available_copies == before + 1

    def test_double_return_blocked(self, auth_client):
        # Issue + return
        token = get_fresh_csrf(auth_client, "/issue")
        auth_client.post("/issue", data={"csrf_token": token, "student_id": "S002", "book_id": "B001"}, follow_redirects=True)
        ret_token = get_fresh_csrf(auth_client, "/return")
        auth_client.post("/return", data={"csrf_token": ret_token, "student_id": "S002", "book_id": "B001"}, follow_redirects=True)
        # Try again
        ret_token2 = get_fresh_csrf(auth_client, "/return")
        r2 = auth_client.post("/return", data={"csrf_token": ret_token2, "student_id": "S002", "book_id": "B001"}, follow_redirects=True)
        assert b"already returned" in r2.data


class TestFineCalculation:
    def test_fine_values(self, test_app):
        """Verify exact fine amounts: before due=0, on due=0, 1d=5, 5d=25, 10d=50."""
        today = date.today()
        cases = [
            (-2, 0.0),   # Returned 2 days early
            (0, 0.0),    # Returned on due date
            (1, 5.0),    # 1 day late
            (5, 25.0),   # 5 days late
            (10, 50.0),  # 10 days late
        ]
        for days_late, expected in cases:
            rec = BorrowRecordDB(
                record_id=f"RFINE{days_late}",
                student_id="S003",
                book_id="B004",
                issue_date=today - timedelta(days=LOAN_PERIOD_DAYS + days_late),
                due_date=today - timedelta(days=days_late),
                return_date=today,
                is_returned=True,
            )
            assert rec.estimate_fine() == expected, f"Fine for {days_late} days late should be {expected}"
            assert rec.calculate_fine() == expected

    def test_reports_do_not_mutate_fine_in_db(self, auth_client):
        """Viewing /reports must NOT persist fine_amount for overdue active records."""
        today = date.today()
        overdue_rec = BorrowRecordDB(
            record_id="RNOMUT",
            student_id="S004",
            book_id="B005",
            issue_date=today - timedelta(days=19),
            due_date=today - timedelta(days=5),
            is_returned=False,
            fine_amount=0.0,
        )
        db.session.add(overdue_rec)
        db.session.commit()

        rep = auth_client.get("/reports")
        assert rep.status_code == 200
        assert b"25.00" in rep.data  # estimated fine displayed

        # DB fine_amount must remain 0.0 (not mutated)
        db.session.expire_all()
        refreshed = BorrowRecordDB.query.filter_by(record_id="RNOMUT").first()
        assert refreshed.fine_amount == 0.0


# ═══════════════════════════════════════════════
#  6. DATABASE INTEGRITY, IDs, SEED & CLI
# ═══════════════════════════════════════════════
class TestDatabase:
    def test_id_format_and_uniqueness(self, test_app):
        bid = next_book_id()
        assert re.match(r"^B\d{3,}$", bid)
        sid = next_student_id()
        assert re.match(r"^S\d{3,}$", sid)
        rid = next_record_id()
        assert re.match(r"^R\d{4,}$", rid)

    def test_id_collision_avoidance_after_deletion(self, test_app):
        new_bid = next_book_id()
        b = BookDB(book_id=new_bid, title="Tmp", author="A", genre="Fiction", total_copies=1, available_copies=1)
        db.session.add(b)
        db.session.commit()
        db.session.delete(b)
        db.session.commit()
        next_id = next_book_id()
        assert BookDB.query.filter_by(book_id=next_id).first() is None

    def test_availability_never_negative(self, test_app):
        b = BookDB.query.filter_by(book_id="B010").first()  # 1 copy
        assert b.issue_copy() is True
        assert b.available_copies == 0
        assert b.issue_copy() is False
        assert b.available_copies == 0

    def test_availability_never_exceeds_total(self, test_app):
        b = BookDB.query.filter_by(book_id="B010").first()
        assert b.return_copy() is False  # already at max
        assert b.available_copies == b.total_copies

    def test_seed_idempotency(self, test_app):
        count_before = BookDB.query.count()
        seed_if_empty()
        assert BookDB.query.count() == count_before

    def test_rollback_on_duplicate(self, test_app):
        dup = StudentDB(student_id="S999", name="Dup", roll_number="CS2024001", branch="CS")
        db.session.add(dup)
        try:
            db.session.commit()
            assert False, "Should have raised IntegrityError"
        except IntegrityError:
            db.session.rollback()
        assert StudentDB.query.filter_by(student_id="S999").first() is None

    def test_unique_roll_number_constraint(self, test_app):
        s = StudentDB(student_id="S100", name="A", roll_number="UNIQUE001", branch="CS")
        db.session.add(s)
        db.session.commit()
        s2 = StudentDB(student_id="S101", name="B", roll_number="UNIQUE001", branch="CS")
        db.session.add(s2)
        try:
            db.session.commit()
            assert False, "Should have raised IntegrityError"
        except IntegrityError:
            db.session.rollback()


class TestCLI:
    def test_create_admin(self, test_app):
        runner = test_app.test_cli_runner()
        result = runner.invoke(args=["create-admin"], input="cliadmin\nSecurePass123\nSecurePass123\n")
        assert result.exit_code == 0
        assert "created successfully" in result.output
        admin = AdminDB.query.filter_by(username="cliadmin").first()
        assert admin is not None
        assert admin.check_password("SecurePass123")
        assert admin.password_hash != "SecurePass123"

    def test_duplicate_admin_rejected(self, test_app):
        runner = test_app.test_cli_runner()
        runner.invoke(args=["create-admin"], input="dupuser\nSecurePass123\nSecurePass123\n")
        dup = runner.invoke(args=["create-admin"], input="dupuser\n")
        assert dup.exit_code != 0
        assert "already exists" in dup.output

    def test_weak_password_rejected(self, test_app):
        runner = test_app.test_cli_runner()
        result = runner.invoke(args=["create-admin"], input="weakadmin\nshort\nshort\n")
        assert result.exit_code != 0
        assert "at least 8 characters" in result.output
