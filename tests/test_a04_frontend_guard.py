from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "frontend" / "src"


def _read(*parts):
    return SRC.joinpath(*parts).read_text(encoding="utf-8")


def test_AC_002_03_logout_and_unauth_redirect_to_login():
    app = _read("App.jsx")
    api = _read("api.js")
    book_list = _read("pages", "BookList.jsx")

    # 로그인하지 않은 상태로 도서 목록(/books) 주소에 들어가면 로그인 화면(/login)으로 이동
    assert "function RequireAuth" in app
    assert "if (!getToken())" in app
    assert '<Navigate to="/login" replace />' in app
    assert 'path="/books"' in app
    assert "<RequireAuth>" in app and "<BookList />" in app

    # API 응답이 401일 때도 세션을 비우고 로그인 화면(/login)으로 이동
    assert 'setUnauthorizedHandler(() => navigate("/login", { replace: true }))' in app
    assert "res.status === 401 && auth" in api
    assert "clearSession()" in api
    assert "if (unauthorizedHandler) unauthorizedHandler()" in api

    # 도서 목록 화면에서 로그아웃하면 로그아웃 API 호출·토큰 삭제 후 로그인 화면(/login)으로 이동
    assert "로그아웃" in book_list
    assert "onClick={onLogout}" in book_list
    assert "await logout();" in book_list
    assert 'navigate("/login", { replace: true })' in book_list
    assert 'await request("/api/auth/logout", { method: "POST" })' in api
    assert "localStorage.removeItem(TOKEN_KEY)" in api
    assert "localStorage.removeItem(USER_KEY)" in api
