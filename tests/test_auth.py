import sqlite3

SIGNUP = "/api/auth/signup"


def _body(**over):
    data = {
        "username": "alice01",
        "password": "password123",
        "password_confirm": "password123",
        "name": "앨리스",
    }
    data.update(over)
    return data


def _user_count(db_file):
    conn = sqlite3.connect(str(db_file))
    try:
        return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        conn.close()


def test_AC_001_01_signup_creates_account(client, db_file):
    # AC-001-01
    r = client.post(SIGNUP, json=_body(username="  Alice01 "))
    assert r.status_code == 201
    data = r.json()
    assert data["username"] == "alice01"
    assert data["name"] == "앨리스"
    assert "password" not in str(data).lower()
    assert _user_count(db_file) == 1
    # 비밀번호 원문은 저장하지 않는다
    conn = sqlite3.connect(str(db_file))
    stored = conn.execute("SELECT password_hash FROM users").fetchone()[0]
    conn.close()
    assert "password123" not in stored
    # 가입 후 로그인할 수 있다
    r = client.post("/api/auth/login", json={"username": "alice01", "password": "password123"})
    assert r.status_code == 200


def test_AC_001_02_duplicate_username(client, db_file):
    # AC-001-02
    assert client.post(SIGNUP, json=_body()).status_code == 201
    r = client.post(SIGNUP, json=_body(username="ALICE01", name="다른사람"))
    assert r.status_code == 409
    assert r.json()["detail"] == "이미 사용 중인 아이디입니다"
    assert _user_count(db_file) == 1


def test_AC_001_03_short_password_rejected(client, db_file):
    # AC-001-03
    r = client.post(SIGNUP, json=_body(password="short12", password_confirm="short12"))
    assert r.status_code == 422
    assert _user_count(db_file) == 0


def test_AC_001_03_password_mismatch_and_format(client, db_file):
    r = client.post(SIGNUP, json=_body(password_confirm="password124"))
    assert r.status_code == 422
    assert r.json()["detail"] == "비밀번호가 서로 다릅니다"
    assert client.post(SIGNUP, json=_body(username="ab")).status_code == 422
    assert client.post(SIGNUP, json=_body(name="   ")).status_code == 422
    assert _user_count(db_file) == 0


def test_AC_002_01_login_returns_name(client, make_user):
    # AC-002-01
    headers = make_user()
    r = client.post("/api/auth/login", json={"username": " ALICE01", "password": "password123"})
    assert r.status_code == 200
    body = r.json()
    assert body["user"]["name"] == "앨리스"
    assert body["token"] and body["expires_at"]
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["name"] == "앨리스"


def test_AC_002_02_wrong_credentials_same_message(client, make_user):
    # AC-002-02
    make_user()
    wrong_pw = client.post("/api/auth/login", json={"username": "alice01", "password": "wrongpass1"})
    no_user = client.post("/api/auth/login", json={"username": "nobody01", "password": "password123"})
    for r in (wrong_pw, no_user):
        assert r.status_code == 401
        assert r.json()["detail"] == "아이디 또는 비밀번호가 맞지 않습니다"


def test_AC_002_03_logout_revokes_token(client, make_user):
    # AC-002-03
    headers = make_user()
    assert client.post("/api/auth/logout", headers=headers).status_code == 204
    assert client.get("/api/auth/me", headers=headers).status_code == 401
    assert client.get("/api/books", headers=headers).status_code == 401
    assert client.post("/api/auth/logout", headers=headers).status_code == 401


def test_AC_002_03_no_token_is_401(client):
    # AC-002-03
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/books").status_code == 401
    assert client.get("/api/books", headers={"Authorization": "Bearer nope"}).status_code == 401


def test_AC_002_03_expired_token_is_401(client, make_user, db_file):
    # AC-002-03
    headers = make_user()
    conn = sqlite3.connect(str(db_file))
    conn.execute("UPDATE auth_tokens SET expires_at = '2000-01-01T00:00:00+00:00'")
    conn.commit()
    conn.close()
    assert client.get("/api/auth/me", headers=headers).status_code == 401
