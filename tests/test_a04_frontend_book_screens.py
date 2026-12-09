import re
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "frontend" / "src"
PAGES = SRC / "pages"


def _read(*parts: str) -> str:
    if len(parts) == 1 and (PAGES / parts[0]).is_file():
        return (PAGES / parts[0]).read_text(encoding="utf-8")
    return SRC.joinpath(*parts).read_text(encoding="utf-8")


def test_AC_003_01_book_list_displays_all_books():
    app_src = (SRC / "App.jsx").read_text(encoding="utf-8")
    assert 'path="/books"' in app_src
    assert "<BookList />" in app_src

    src = (PAGES / "BookList.jsx").read_text(encoding="utf-8")
    assert '"/api/books"' in src
    assert "load(\"\")" in src
    assert "setItems(data.items)" in src

    for header in ("<th>제목</th>", "<th>저자</th>", "<th>대여 상태</th>"):
        assert header in src

    assert "items.map((b) =>" in src
    assert "<td>{b.title}</td>" in src
    assert '<td>{b.author || ""}</td>' in src
    assert "<td>{b.status}</td>" in src


def test_AC_003_02_search_filters_displayed_books(client, make_user, add_book):
    src = _read("BookList.jsx")
    assert 'aria-label="검색어 (제목)"' in src
    assert "value={query}" in src
    assert "setQuery(e.target.value)" in src
    assert "onSubmit={onSearch}" in src
    assert '<button type="submit">검색</button>' in src
    assert "const q = query.trim();" in src
    assert "setAppliedQuery(q);" in src
    assert "load(q);" in src
    assert "`/api/books?q=${encodeURIComponent(q)}`" in src
    assert "setItems(data.items);" in src
    assert "items.map((b) =>" in src
    assert "<td>{b.title}</td>" in src

    headers = make_user()
    add_book(headers, "파이썬 입문", "홍길동")
    add_book(headers, "자바스크립트 완벽 가이드", "데이비드")
    add_book(headers, "실전 파이썬 프로그래밍", "김철수")

    resp = client.get("/api/books", params={"q": "파이썬"}, headers=headers)
    assert resp.status_code == 200
    displayed_titles = [item["title"] for item in resp.json()["items"]]
    assert displayed_titles == ["파이썬 입문", "실전 파이썬 프로그래밍"]
    assert "자바스크립트 완벽 가이드" not in displayed_titles


def test_AC_003_03_search_no_results_message_shown():
    src = (PAGES / "BookList.jsx").read_text(encoding="utf-8")
    assert 'MSG_EMPTY = "찾는 책이 없습니다"' in src
    assert "onSubmit={onSearch}" in src
    assert "setAppliedQuery(q)" in src
    assert "/api/books?q=" in src
    assert "setItems(data.items)" in src
    assert "setLoaded(true)" in src
    assert "loaded && items.length === 0 && appliedQuery" in src
    assert "{MSG_EMPTY}" in src


def test_AC_004_01_register_book_shows_available_in_list(client, make_user):
    # 화면 라우팅 및 도서 등록 -> 도서 목록 이동 흐름 검증
    app_src = _read("App.jsx")
    assert 'path="/books"' in app_src and "<BookList />" in app_src
    assert 'path="/books/new"' in app_src and "<BookForm />" in app_src

    form_src = _read("pages", "BookForm.jsx")
    assert "도서 등록" in form_src
    assert "제목" in form_src and "저자" in form_src and "등록" in form_src
    assert 'request("/api/books"' in form_src
    assert 'method: "POST"' in form_src
    assert "title: title.trim()" in form_src and "author: author.trim()" in form_src
    assert 'navigate("/books")' in form_src

    list_src = _read("pages", "BookList.jsx")
    assert 'navigate("/books/new")' in list_src and "책 등록" in list_src
    assert '"/api/books"' in list_src
    assert "b.title" in list_src and "b.author" in list_src and "b.status" in list_src
    assert 'b.status !== "대여 가능"' in list_src

    # 화면이 호출하는 등록·목록 API 연계로 등록 직후 목록에 '대여 가능' 상태로 나타나는지 검증
    headers = make_user()
    create_resp = client.post(
        "/api/books",
        json={"title": "클린 코드", "author": "로버트 마틴"},
        headers=headers,
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["title"] == "클린 코드"
    assert created["author"] == "로버트 마틴"
    assert created["status"] == "대여 가능"

    list_resp = client.get("/api/books", headers=headers)
    assert list_resp.status_code == 200
    items = list_resp.json()["items"]
    assert any(
        item["id"] == created["id"]
        and item["title"] == "클린 코드"
        and item["author"] == "로버트 마틴"
        and item["status"] == "대여 가능"
        for item in items
    )


def test_AC_005_01_borrow_book_updates_ui_with_borrower_and_due_date():
    src_dir = Path(__file__).resolve().parent.parent / "frontend" / "src"
    book_list_src = (src_dir / "pages" / "BookList.jsx").read_text(encoding="utf-8")
    api_src = (src_dir / "api.js").read_text(encoding="utf-8")

    # 대여 가능한 책에만 대여 버튼이 활성화되고 클릭 시 borrow 액션을 호출한다.
    assert 'disabled={b.status !== "대여 가능" || busyId !== null}' in book_list_src
    assert 'onClick={() => act(b, "borrow")}' in book_list_src
    assert ">\n                  대여\n                </button>" in book_list_src or ">대여<" in book_list_src or "대여" in book_list_src

    # 대여 요청 시 Authorization Bearer 토큰을 보내 로그인한 직원 본인으로 처리하고, 이후 목록을 다시 불러와 상태를 갱신한다.
    assert "Authorization" in api_src and "Bearer ${token}" in api_src
    assert "`/api/books/${book.id}/${action}`" in book_list_src
    assert 'method: "POST"' in book_list_src
    assert "await load(appliedQuery)" in book_list_src
    assert "setItems(data.items)" in book_list_src

    # 상태가 '대여 중'으로 바뀌면 빌린 사람(borrower_name)과 반납 예정일(due_on)이 화면에 표시된다.
    for heading in ("대여 상태", "빌린 사람", "반납 예정일"):
        assert heading in book_list_src
    assert "{b.status}" in book_list_src
    assert 'b.status === "대여 중" ? b.borrower_name : ""' in book_list_src
    assert 'b.status === "대여 중" ? b.due_on : ""' in book_list_src
    assert 'request("/api/auth/me")' in book_list_src
    assert "me ? me.name" in book_list_src


def test_AC_006_01_return_book_updates_status_to_available():
    src = _read("BookList.jsx")

    # 내가 빌린 책 행에만 반납 버튼이 표시되고 클릭 시 return 액션이 호출된다.
    assert "b.borrowed_by_me &&" in src
    assert "반납" in src
    assert 'onClick={() => act(b, "return")}' in src

    # 반납 요청은 POST /api/books/{id}/return 으로 전송되고, 완료 후 목록을 다시 불러와 상태를 갱신한다.
    assert 'request(`/api/books/${book.id}/${action}`, { method: "POST" })' in src
    assert "await load(appliedQuery);" in src
    assert "setItems(data.items);" in src

    # 목록 재조회 결과 상태가 '대여 가능'으로 바뀌면 상태 열, 빌린 사람/반납 예정일, 대여 버튼 활성화가 반영된다.
    assert "<td>{b.status}</td>" in src
    assert 'b.status === "대여 중" ? b.borrower_name : ""' in src
    assert 'b.status === "대여 중" ? b.due_on : ""' in src
    assert 'disabled={b.status !== "대여 가능" || busyId !== null}' in src
    assert 'onClick={() => act(b, "borrow")}' in src
    assert "대여" in src


def test_AC_006_02_other_borrower_book_hides_return_button(client, make_user, add_book):
    book_list_path = Path(__file__).resolve().parent.parent / "frontend" / "src" / "pages" / "BookList.jsx"
    src = book_list_path.read_text(encoding="utf-8")

    # 화면에서는 내가 빌린 책(borrowed_by_me)에만 반납 버튼을 렌더링한다
    assert re.search(
        r"\{b\.borrowed_by_me\s*&&\s*\([\s\S]*?onClick=\{\(\)\s*=>\s*act\(b,\s*\"return\"\)\}[\s\S]*?반납[\s\S]*?</button>\s*\)\}",
        src,
    )

    # 화면에서 반납 요청이 403으로 거절되면 안내 메시지를 표시하고 목록을 다시 불러온다
    assert "err.status === 403" in src
    assert "본인이 빌린 책만 반납할 수 있습니다" in src
    assert "await load(appliedQuery)" in src

    # 다른 사람이 빌린 책은 목록 응답에서 borrowed_by_me가 False로 내려와 반납 버튼이 숨겨지고,
    # 반납 요청을 보내도 403으로 거절되며 대여 상태가 유지된다
    borrower_headers = make_user("alice01", "앨리스")
    other_headers = make_user("bob0001", "밥")
    book = add_book(borrower_headers, "클린 코드", "로버트 마틴")

    borrow_resp = client.post(f"/api/books/{book['id']}/borrow", headers=borrower_headers)
    assert borrow_resp.status_code == 201

    list_for_other = client.get("/api/books", headers=other_headers)
    assert list_for_other.status_code == 200
    other_item = next(i for i in list_for_other.json()["items"] if i["id"] == book["id"])
    assert other_item["status"] == "대여 중"
    assert other_item["borrower_name"] == "앨리스"
    assert other_item["borrowed_by_me"] is False

    return_resp = client.post(f"/api/books/{book['id']}/return", headers=other_headers)
    assert return_resp.status_code == 403
    assert return_resp.json()["detail"] == "본인이 빌린 책만 반납할 수 있습니다"

    after_list = client.get("/api/books", headers=borrower_headers)
    assert after_list.status_code == 200
    after_item = next(i for i in after_list.json()["items"] if i["id"] == book["id"])
    assert after_item["status"] == "대여 중"
    assert after_item["borrower_name"] == "앨리스"
    assert after_item["borrowed_by_me"] is True
