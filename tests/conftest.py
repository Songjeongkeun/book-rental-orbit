import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def static_dir(tmp_path):
    d = tmp_path / "dist"
    (d / "assets").mkdir(parents=True)
    (d / "index.html").write_text("<html><body>test-index</body></html>", encoding="utf-8")
    (d / "assets" / "app.js").write_text("console.log('ok');", encoding="utf-8")
    return d


@pytest.fixture
def db_file(tmp_path):
    return tmp_path / "test.db"


@pytest.fixture
def client(db_file, static_dir, monkeypatch):
    monkeypatch.setenv("BOOK_DB_PATH", str(db_file))
    monkeypatch.setenv("PBKDF2_ITERATIONS", "1000")
    from app.main import create_app

    app = create_app(static_dir=str(static_dir))
    with TestClient(app) as c:
        yield c


@pytest.fixture
def make_user(client):
    """회원가입 + 로그인 후 Authorization 헤더를 돌려준다."""

    def _make(username="alice01", name="앨리스", password="password123"):
        r = client.post(
            "/api/auth/signup",
            json={
                "username": username,
                "password": password,
                "password_confirm": password,
                "name": name,
            },
        )
        assert r.status_code == 201, r.text
        r = client.post("/api/auth/login", json={"username": username, "password": password})
        assert r.status_code == 200, r.text
        return {"Authorization": "Bearer " + r.json()["token"]}

    return _make


@pytest.fixture
def add_book(client):
    def _add(headers, title="파이썬 입문", author="홍길동"):
        r = client.post("/api/books", json={"title": title, "author": author}, headers=headers)
        assert r.status_code == 201, r.text
        return r.json()

    return _add
