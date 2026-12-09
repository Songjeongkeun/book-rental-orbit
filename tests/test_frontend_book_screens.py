from pathlib import Path

PAGES = Path(__file__).resolve().parent.parent / "frontend" / "src" / "pages"


def _read(name):
    return (PAGES / name).read_text(encoding="utf-8")


def test_AC_003_book_list_screen():
    src = _read("BookList.jsx")
    assert "도서 목록" in src
    assert "검색어 (제목)" in src
    assert "찾는 책이 없습니다" in src  # AC-003-03
    assert "/api/books?q=" in src  # AC-003-02
    for col in ("제목", "저자", "대여 상태", "빌린 사람", "반납 예정일"):  # AC-003-01
        assert col in src
    assert "로그아웃" in src and "책 등록" in src
    assert "me.name" in src  # AC-002-01 화면 위 내 이름


def test_AC_005_AC_006_borrow_return_ui():
    src = _read("BookList.jsx")
    assert "이미 대여 중인 책입니다" in src  # AC-005-03
    assert "본인이 빌린 책만 반납할 수 있습니다" in src  # AC-006-02
    assert "저장하지 못했습니다. 다시 시도해 주세요." in src
    assert "b.borrowed_by_me &&" in src  # 반납 버튼은 내가 빌린 행에만
    assert 'b.status !== "대여 가능"' in src  # 대여 버튼은 대여 가능 행에서만 활성화
    assert "/${action}" in src and '"borrow"' in src and '"return"' in src
    assert "load(appliedQuery)" in src  # 409·403 후 목록 재조회


def test_AC_004_book_form_screen():
    src = _read("BookForm.jsx")
    assert "도서 등록" in src
    assert "제목을 입력해 주세요" in src  # AC-004-02
    assert "/api/books" in src  # AC-004-01
    assert 'navigate("/books")' in src
    assert "저장하지 못했습니다. 다시 시도해 주세요." in src
    for text in ("제목", "저자", "등록"):
        assert text in src
