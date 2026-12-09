from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "frontend" / "src"


def _read(name):
    return (SRC / name).read_text(encoding="utf-8")


def test_AC_002_03_app_has_login_guard():
    # AC-002-03: 로그인하지 않은 상태로 도서 목록 주소에 들어가면 로그인 화면으로 이동
    app = _read("App.jsx")
    assert "RequireAuth" in app
    assert "getToken" in app
    assert 'Navigate to="/login"' in app
    assert 'path="/books"' in app
    assert "setUnauthorizedHandler" in app


def test_AC_002_03_api_handles_401_and_logout():
    # AC-002-03: 401 이면 토큰을 지우고 로그인 화면으로, 로그아웃하면 토큰 삭제
    api = _read("api.js")
    assert "Authorization" in api and "Bearer" in api
    assert "401" in api
    assert "clearSession" in api
    assert "/api/auth/logout" in api
    assert "localStorage.removeItem" in api
