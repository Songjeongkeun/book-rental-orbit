import sqlite3
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "frontend" / "src"
PAGES = SRC / "pages"


def _read(*parts):
    if len(parts) == 1 and isinstance(parts[0], Path):
        return parts[0].read_text(encoding="utf-8")
    return SRC.joinpath(*parts).read_text(encoding="utf-8")


def book_src_or_list(src):
    return src


def test_AC_001_01_signup_navigates_to_login():
    app_src = _read(SRC / "App.jsx")
    signup_src = _read(PAGES / "Signup.jsx")
    login_src = _read(PAGES / "Login.jsx")

    assert 'path="/signup"' in app_src and "<Signup />" in app_src
    assert 'path="/login"' in app_src and "<Login />" in app_src
    assert "<h1>로그인</h1>" in login_src

    for label in ("회원가입", "아이디", "비밀번호", "비밀번호 확인", "이름", "가입"):
        assert label in signup_src

    assert "onSubmit={onSubmit}" in signup_src
    assert 'type="submit"' in signup_src
    assert "/^[a-z0-9]{4,20}$/.test(id)" in signup_src
    assert 'request("/api/auth/signup"' in signup_src
    assert 'method: "POST"' in signup_src
    assert "username: id" in signup_src
    assert "password_confirm: confirm" in signup_src
    assert "name: name.trim()" in signup_src
    assert "auth: false" in signup_src
    assert "setSession" not in signup_src

    signup_call_idx = signup_src.index('request("/api/auth/signup"')
    navigate_login_idx = signup_src.index('navigate("/login")')
    assert signup_call_idx < navigate_login_idx


def test_AC_001_02_duplicate_username_message_shown(client, db_file):
    signup_src = (
        Path(__file__).resolve().parent.parent
        / "frontend"
        / "src"
        / "pages"
        / "Signup.jsx"
    ).read_text(encoding="utf-8")

    # 회원가입 화면(Signup.jsx)이 409 응답 시 "이미 사용 중인 아이디입니다" 오류 메시지를 표시하는지 검증
    assert 'const MSG_DUPLICATE = "이미 사용 중인 아이디입니다"' in signup_src
    assert "err.status === 409" in signup_src
    assert "setError(MSG_DUPLICATE)" in signup_src
    assert '<p className="error" role="alert">{error}</p>' in signup_src
    assert signup_src.index('await request("/api/auth/signup"') < signup_src.index('navigate("/login")')

    # 실제 회원가입 API 호출 시 이미 있는 아이디로 가입하면 계정이 만들어지지 않고 동일 메시지를 반환하는지 검증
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

    duplicate = client.post(
        "/api/auth/signup",
        json={
            "username": "alice01",
            "password": "password123",
            "password_confirm": "password123",
            "name": "다른사용자",
        },
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "이미 사용 중인 아이디입니다"

    conn = sqlite3.connect(str(db_file))
    try:
        user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        conn.close()
    assert user_count == 1


def test_AC_002_01_login_navigates_and_shows_name():
    login_src = _read("pages", "Login.jsx")
    assert '"/api/auth/login"' in login_src
    assert "setSession(data.token, data.user)" in login_src
    assert 'navigate("/books")' in login_src

    app_src = _read("App.jsx")
    assert 'path="/books"' in app_src
    assert "<BookList />" in app_src
    assert "RequireAuth" in app_src
    assert "getToken()" in app_src

    api_src = _read("api.js")
    assert "function setSession(token, user)" in api_src
    assert "function getUser()" in api_src

    book_list_src = _read("pages", "BookList.jsx")
    assert "<h1>도서 목록</h1>" in book_src_or_list(book_list_src)
    assert "getUser()" in book_list_src
    assert '"/api/auth/me"' in book_list_src
    assert 'className="topbar"' in book_list_src
    assert 'className="user"' in book_list_src
    assert "me.name" in book_list_src
    assert book_list_src.index('className="topbar"') < book_list_src.index("<h1>도서 목록</h1>")


def test_AC_002_02_invalid_credentials_message_shown():
    login_src = _read("pages/Login.jsx")
    api_src = _read("api.js")

    # 로그인 실패 시 아이디/비밀번호 구분 없이 동일한 안내 문구를 표시한다
    assert "아이디 또는 비밀번호가 맞지 않습니다" in login_src
    assert "/api/auth/login" in login_src
    assert "auth: false" in login_src

    # api.js 는 auth=false 요청의 401 응답을 리다이렉트하지 않고 ApiError 로 전달한다
    assert "res.status === 401 && auth" in api_src
    assert "throw new ApiError(res.status, detail)" in api_src

    # Login 화면은 401 응답을 받아 오류 메시지를 상태에 저장하고 alert 로 출력한다
    assert "err.status === 401 ? MSG_LOGIN_FAILED" in login_src
    assert "setError(" in login_src
    assert 'role="alert">{error}' in login_src

    # 실패 시 아이디 입력값은 유지하고 비밀번호 입력값만 비운다
    assert 'setPassword("")' in login_src
    assert 'setUsername("")' not in login_src
