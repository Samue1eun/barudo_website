"""Run with:  uv run pytest   (or: pytest)"""

import pytest
from fastapi.testclient import TestClient

from app.contact import ContactForm
from app.main import app

client = TestClient(app)
HTMX = {"HX-Request": "true"}


@pytest.mark.parametrize("path", ["/", "/projects", "/media", "/media?type=photo", "/contact", "/healthz"])
def test_pages_load(path):
    assert client.get(path).status_code == 200


def test_unknown_page_is_404():
    r = client.get("/nope")
    assert r.status_code == 404
    assert "Page not found" in r.text


def test_media_filter_returns_partial_for_htmx():
    r = client.get("/media?type=video", headers=HTMX)
    assert r.text.lstrip().startswith('<div id="media-section">')
    assert "<html" not in r.text
    assert "Placeholder video" in r.text
    assert "Placeholder photo" not in r.text


def test_boosted_navigation_gets_full_page():
    r = client.get("/media", headers={**HTMX, "HX-Boosted": "true"})
    assert "<html" in r.text


def test_contact_errors_are_shown():
    r = client.post("/contact", data={"name": "", "email": "nope", "message": ""}, headers=HTMX)
    assert r.status_code == 200
    assert "Please tell me your name." in r.text
    assert "Please enter a valid email address." in r.text
    assert "Please write a message." in r.text


def test_contact_keeps_typed_values_on_error():
    r = client.post("/contact", data={"name": "Sam", "email": "bad", "message": "hi"}, headers=HTMX)
    assert 'value="Sam"' in r.text
    assert ">hi</textarea>" in r.text


def test_contact_success_htmx():
    r = client.post("/contact", data={"name": "Sam", "email": "sam@example.com", "message": "hi"}, headers=HTMX)
    assert "Thanks, Sam!" in r.text
    assert "<html" not in r.text


def test_contact_success_without_js():
    r = client.post("/contact", data={"name": "Sam", "email": "sam@example.com", "message": "hi"})
    assert r.status_code == 200
    assert "Message sent" in r.text


def test_contact_without_js_errors_return_422():
    r = client.post("/contact", data={"name": "", "email": "", "message": ""})
    assert r.status_code == 422


def test_honeypot_looks_successful():
    r = client.post(
        "/contact",
        data={"name": "Bot", "email": "bot@example.com", "message": "spam", "website": "http://spam"},
        headers=HTMX,
    )
    assert "Thanks, Bot!" in r.text


def test_template_escapes_html():
    r = client.post("/contact", data={"name": "<script>x</script>", "email": "a@b.co", "message": "hi"}, headers=HTMX)
    assert "<script>x</script>" not in r.text


@pytest.mark.parametrize(
    "email,valid",
    [("sam@example.com", True), ("a@b.co", True), ("nope", False), ("a@b", False), ("a b@c.com", False)],
)
def test_email_validation(email, valid):
    form = ContactForm.from_input("Sam", email, "hi")
    assert form.validate() is valid
