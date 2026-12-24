import re
import pytest
from app import create_app


@pytest.fixture
def client(tmp_path):
    return create_app(dict(TESTING=True, SECRET_KEY="test", DATABASE=tmp_path/"test.db")).test_client()


def submit(client, path, password="long test password", name="Alice"):
    page = client.get("/" if path == "/logout" else path)
    token = re.search(rb'name="csrf_token" value="([^"]+)"', page.data)[1].decode()
    return client.post(path, data=dict(username=name, password=password, csrf_token=token),
                       follow_redirects=True)


def test_session(client):
    assert client.get("/").location.startswith("/login")
    assert b"Account created" in submit(client, "/register").data
    assert b"Incorrect" in submit(client, "/login", "wrong").data
    assert client.get("/").status_code == 302
    assert b"Welcome, Alice" in submit(client, "/login").data
    assert client.post("/logout").status_code == 400
    submit(client, "/logout")
    assert client.get("/").status_code == 302


def test_registration(client):
    assert client.post("/register").status_code == 400
    assert b"Use a password" in submit(client, "/register", "short").data
    submit(client, "/register")
    assert b"taken" in submit(client, "/register", name="alice").data
