"""
Playwright end-to-end tests for the register and login pages.

Each test opens the real page in a browser, fills in the form, clicks the
button, and checks what the user sees.
"""

import uuid

import pytest
from playwright.sync_api import expect

BASE_URL = "http://localhost:8000"


def new_user():
    """Make a username and email that haven't been used before."""
    tag = uuid.uuid4().hex[:8]
    return {"username": f"user_{tag}", "email": f"user_{tag}@example.com", "password": "secret123"}


def fill_register_form(page, user, confirm_password=None):
    """Open the register page, fill in the form, and submit it."""
    page.goto(f"{BASE_URL}/register")
    page.fill("#username", user["username"])
    page.fill("#email", user["email"])
    page.fill("#password", user["password"])
    page.fill("#confirm-password", confirm_password or user["password"])
    page.click("button[type=submit]")


def fill_login_form(page, email, password):
    """Open the login page, fill in the form, and submit it."""
    page.goto(f"{BASE_URL}/login")
    page.fill("#email", email)
    page.fill("#password", password)
    page.click("button[type=submit]")


# ---------- Positive tests ----------

@pytest.mark.e2e
def test_register_with_valid_data(page, fastapi_server):
    """Valid registration shows a success message."""
    fill_register_form(page, new_user())
    expect(page.locator("#message")).to_have_text("Registration successful! You can now log in.")


@pytest.mark.e2e
def test_login_with_correct_credentials(page, fastapi_server):
    """Correct login shows a welcome message and stores the JWT."""
    user = new_user()
    fill_register_form(page, user)
    expect(page.locator("#message")).to_have_text("Registration successful! You can now log in.")

    fill_login_form(page, user["email"], user["password"])
    expect(page.locator("#message")).to_have_text(f"Login successful! Welcome, {user['username']}.")
    assert page.evaluate("localStorage.getItem('token')")


# ---------- Negative tests ----------

@pytest.mark.e2e
@pytest.mark.parametrize("changes, expected_error", [
    ({"password": "short"}, "Password must be at least 8 characters."),
    ({"email": "not-an-email"}, "Please enter a valid email address."),
    ({"username": "ab"}, "Username must be at least 3 characters."),
])
def test_register_shows_client_side_errors(page, fastapi_server, changes, expected_error):
    """Invalid input shows an error in the page before anything is sent."""
    user = {**new_user(), **changes}
    fill_register_form(page, user)
    expect(page.locator("#message")).to_have_text(expected_error)


@pytest.mark.e2e
def test_register_with_mismatched_passwords(page, fastapi_server):
    """Different passwords in the two fields show an error."""
    fill_register_form(page, new_user(), confirm_password="different123")
    expect(page.locator("#message")).to_have_text("Passwords do not match.")


@pytest.mark.e2e
def test_register_duplicate_shows_server_error(page, fastapi_server):
    """Registering the same user twice shows the server's 400 error."""
    user = new_user()
    fill_register_form(page, user)
    expect(page.locator("#message")).to_have_text("Registration successful! You can now log in.")

    fill_register_form(page, user)
    expect(page.locator("#message")).to_have_text("Username or email already registered")


@pytest.mark.e2e
def test_login_with_wrong_password(page, fastapi_server):
    """A wrong password shows the server's 401 error and stores no token."""
    user = new_user()
    fill_register_form(page, user)
    expect(page.locator("#message")).to_have_text("Registration successful! You can now log in.")

    fill_login_form(page, user["email"], "wrongpassword")
    expect(page.locator("#message")).to_have_text("Invalid email or password")
    assert page.evaluate("localStorage.getItem('token')") is None