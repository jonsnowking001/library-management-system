import os
import tempfile
import re
import pytest

# Configure isolated temporary database BEFORE importing app
_test_db_path = os.path.join(tempfile.gettempdir(), "library_test_suite.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_test_db_path}"
os.environ["SECRET_KEY"] = "pytest-isolated-secret-key-at-least-32-chars-long"
os.environ["FLASK_ENV"] = "development"
os.environ["FLASK_DEBUG"] = "0"

from app import app, db, seed_if_empty
from db_models import AdminDB


def extract_csrf(html_bytes):
    """Extract CSRF token from rendered HTML (hidden input or meta tag)."""
    html = html_bytes.decode("utf-8") if isinstance(html_bytes, bytes) else html_bytes
    match = re.search(r'name=["\']csrf_token["\']\s+value=["\']([^"\']+)["\']', html)
    if match:
        return match.group(1)
    match_meta = re.search(r'<meta\s+name=["\']csrf-token["\']\s+content=["\']([^"\']+)["\']', html)
    if match_meta:
        return match_meta.group(1)
    return None


@pytest.fixture(autouse=True)
def test_app():
    """Provide clean isolated test database for every test."""
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = True
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_if_empty()
        yield app
        db.session.remove()


@pytest.fixture
def client(test_app):
    return test_app.test_client()


@pytest.fixture
def admin_user(test_app):
    """Create a test administrator in the database."""
    admin = AdminDB(username="testadmin")
    admin.set_password("StrongPass123!")
    db.session.add(admin)
    db.session.commit()
    return admin


@pytest.fixture
def auth_client(client, admin_user):
    """Return a test client that is already logged in as testadmin."""
    res = client.get("/login")
    token = extract_csrf(res.data)
    client.post(
        "/login",
        data={"csrf_token": token, "username": "testadmin", "password": "StrongPass123!"},
        follow_redirects=True,
    )
    return client


def get_fresh_csrf(client_instance, path="/books"):
    """GET a page and extract a fresh CSRF token from it."""
    res = client_instance.get(path)
    return extract_csrf(res.data)
