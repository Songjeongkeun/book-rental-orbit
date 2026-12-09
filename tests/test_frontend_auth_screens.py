from pathlib import Path

PAGES = Path(__file__).resolve().parent.parent / "frontend" / "src" / "pages"


def _read(name):
    return (PAGES / name).read_text(encoding="utf-8")


def test_AC_002_01_AC_002_02_login_screen():
    src = _read("Login.jsx")
    for text in ("로그인", "아이디", "비밀번호", "회원가입"):
        assert text in src
    assert "아이디 또는 비밀번호가 맞지 않습니다" in src
    assert "/api/auth/login" in src
    assert 'navigate("/books")' in src  # AC-002-01 도서 목록으로 이동
    assert 'to="/signup"' in src
    assert 'type="password"' in src
    assert "setPassword(\"\")" in src  # 아이디는 유지, 비밀번호만 비움


def test_AC_001_01_to_03_signup_screen():
    src = _read("Signup.jsx")
    for text in ("회원가입", "아이디", "비밀번호", "비밀번호 확인", "이름", "가입", "로그인"):
        assert text in src
    assert "이미 사용 중인 아이디입니다" in src  # AC-001-02
    assert "비밀번호가 서로 다릅니다" in src
    assert "password.length < 8" in src  # AC-001-03
    assert "/api/auth/signup" in src
    assert 'navigate("/login")' in src  # AC-001-01
    assert 'to="/login"' in src
