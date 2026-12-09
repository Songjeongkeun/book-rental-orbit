from datetime import datetime
import sqlite3


def test_AC_001_01_signup_creates_user(client, db_file):
    payload = {
        "username": "  Alice01 ",
        "password": "password123",
        "password_confirm": "password123",
        "name": "  앨리스 ",
    }
    response = client.post("/api/auth/signup", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert isinstance(data["id"], int)
    assert data["username"] == "alice01"
    assert data["name"] == "앨리스"
    assert "password" not in data
    assert "password_hash" not in data
    assert "token" not in data

    conn = sqlite3.connect(str(db_file))
    try:
        user_row = conn.execute(
            "SELECT id, username, password_hash, name FROM users WHERE id = ?",
            (data["id"],),
        ).fetchone()
        token_count = conn.execute("SELECT COUNT(*) FROM auth_tokens").fetchone()[0]
    finally:
        conn.close()

    assert user_row is not None
    assert user_row[1] == "alice01"
    assert user_row[2].startswith("pbkdf2_sha256$")
    assert "password123" not in user_row[2]
    assert user_row[3] == "앨리스"
    assert token_count == 0

    login_response = client.post(
        "/api/auth/login",
        json={"username": "alice01", "password": "password123"},
    )
    assert login_response.status_code == 200
    assert login_response.json()["user"] == {
        "id": data["id"],
        "username": "alice01",
        "name": "앨리스",
    }


def test_AC_001_02_duplicate_username_rejected(client, db_file):
    first = client.post(
        "/api/auth/signup",
        json={
            "username": "alice01",
            "password": "password123",
            "password_confirm": "password123",
            "name": "앨리스",
        },
    )
    assert first.status_code == 201

    dup = client.post(
        "/api/auth/signup",
        json={
            "username": " ALICE01 ",
            "password": "password456",
            "password_confirm": "password456",
            "name": "다른사람",
        },
    )
    assert dup.status_code == 409
    assert dup.json()["detail"] == "이미 사용 중인 아이디입니다"

    conn = sqlite3.connect(str(db_file))
    try:
        rows = conn.execute("SELECT username, name FROM users").fetchall()
    finally:
        conn.close()

    assert len(rows) == 1
    assert rows[0] == ("alice01", "앨리스")


def test_AC_001_03_short_password_rejected(client, db_file):
    response = client.post(
        "/api/auth/signup",
        json={
            "username": "alice01",
            "password": "short12",
            "password_confirm": "short12",
            "name": "앨리스",
        },
    )
    assert response.status_code == 422
    assert response.json()["detail"] == "비밀번호는 8~64자여야 합니다"

    conn = sqlite3.connect(str(db_file))
    try:
        user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        conn.close()
    assert user_count == 0

    login_response = client.post(
        "/api/auth/login",
        json={"username": "alice01", "password": "short12"},
    )
    assert login_response.status_code == 401


def test_AC_002_01_login_issues_token_and_user(client):
    signup_res = client.post(
        "/api/auth/signup",
        json={
            "username": "alice01",
            "password": "password123",
            "password_confirm": "password123",
            "name": "앨리스",
        },
    )
    assert signup_res.status_code == 201

    login_res = client.post(
        "/api/auth/login",
        json={"username": "  ALICE01 ", "password": "password123"},
    )
    assert login_res.status_code == 200
    data = login_res.json()

    assert isinstance(data["token"], str) and len(data["token"]) > 0
    assert datetime.fromisoformat(data["expires_at"])
    assert data["user"] == {
        "id": signup_res.json()["id"],
        "username": "alice01",
        "name": "앨리스",
    }
    assert "password" not in str(data).lower()

    headers = {"Authorization": f"Bearer {data['token']}"}

    me_res = client.get("/api/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json() == {
        "id": signup_res.json()["id"],
        "username": "alice01",
        "name": "앨리스",
    }

    books_res = client.get("/api/books", headers=headers)
    assert books_res.status_code == 200
    assert "items" in books_res.json()


def test_AC_002_02_invalid_credentials_rejected(client, make_user):
    make_user(username="alice01", name="앨리스", password="password123")

    wrong_password = client.post(
        "/api/auth/login",
        json={"username": "alice01", "password": "wrongpassword"},
    )
    unknown_user = client.post(
        "/api/auth/login",
        json={"username": "nobody01", "password": "password123"},
    )

    for resp in (wrong_password, unknown_user):
        assert resp.status_code == 401
        body = resp.json()
        assert body["detail"] == "아이디 또는 비밀번호가 맞지 않습니다"
        assert "token" not in body


def test_AC_002_03_logout_revokes_token_and_blocks_unauth(client, make_user):
    # 로그인하지 않은 상태 또는 유효하지 않은 토큰으로는 보호된 API에 접근할 수 없다(401)
    for bad_headers in ({}, {"Authorization": "Bearer invalid-token"}):
        me_unauth = client.get("/api/auth/me", headers=bad_headers)
        assert me_unauth.status_code == 401
        assert me_unauth.json()["detail"] == "로그인이 필요합니다"

        books_unauth = client.get("/api/books", headers=bad_headers)
        assert books_unauth.status_code == 401
        assert books_unauth.json()["detail"] == "로그인이 필요합니다"

    # 로그인한 직원은 인증이 필요한 API를 정상 호출할 수 있다
    headers = make_user()
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    assert client.get("/api/books", headers=headers).status_code == 200

    # 로그아웃하면 204를 반환하고 토큰이 폐기된다
    logout_resp = client.post("/api/auth/logout", headers=headers)
    assert logout_resp.status_code == 204
    assert logout_resp.content == b""

    # 폐기된 토큰으로는 사용자 조회, 도서 목록/등록, 재로그아웃 모두 401로 차단된다
    for resp in (
        client.get("/api/auth/me", headers=headers),
        client.get("/api/books", headers=headers),
        client.post("/api/books", json={"title": "테스트 도서"}, headers=headers),
        client.post("/api/auth/logout", headers=headers),
    ):
        assert resp.status_code == 401
        assert resp.json()["detail"] == "로그인이 필요합니다"
