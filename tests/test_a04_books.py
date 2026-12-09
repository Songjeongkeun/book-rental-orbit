def test_AC_003_01_list_all_books_with_status(client, make_user, add_book):
    headers = make_user("alice01", "앨리스")
    book1 = add_book(headers, "파이썬 입문", "홍길동")
    book2 = add_book(headers, "클린 코드", "로버트 마틴")
    book3 = add_book(headers, "도메인 주도 설계", "")

    borrow_resp = client.post(f"/api/books/{book2['id']}/borrow", headers=headers)
    assert borrow_resp.status_code == 201

    resp = client.get("/api/books", headers=headers)
    assert resp.status_code == 200

    items = resp.json()["items"]
    assert len(items) == 3

    for item in items:
        assert {"id", "title", "author", "status", "borrower_name", "due_on", "borrowed_by_me"} <= set(item)

    by_id = {item["id"]: item for item in items}

    assert by_id[book1["id"]]["title"] == "파이썬 입문"
    assert by_id[book1["id"]]["author"] == "홍길동"
    assert by_id[book1["id"]]["status"] == "대여 가능"
    assert by_id[book1["id"]]["borrower_name"] is None
    assert by_id[book1["id"]]["due_on"] is None

    assert by_id[book2["id"]]["title"] == "클린 코드"
    assert by_id[book2["id"]]["author"] == "로버트 마틴"
    assert by_id[book2["id"]]["status"] == "대여 중"
    assert by_id[book2["id"]]["borrower_name"] == "앨리스"
    assert by_id[book2["id"]]["due_on"] is not None

    assert by_id[book3["id"]]["title"] == "도메인 주도 설계"
    assert by_id[book3["id"]]["author"] is None
    assert by_id[book3["id"]]["status"] == "대여 가능"


def test_AC_003_02_search_books_by_title(client, make_user, add_book):
    headers = make_user()
    add_book(headers, "파이썬 입문", "홍길동")
    add_book(headers, "실전 파이썬 웹 개발", "김철수")
    add_book(headers, "Clean Code", "Robert Martin")
    add_book(headers, "자바의 정석", "파이썬")
    add_book(headers, "100% 성공 전략", "이영희")

    r = client.get("/api/books", params={"q": "파이썬"}, headers=headers)
    assert r.status_code == 200
    assert [b["title"] for b in r.json()["items"]] == ["파이썬 입문", "실전 파이썬 웹 개발"]

    r_case = client.get("/api/books", params={"q": "  clean "}, headers=headers)
    assert r_case.status_code == 200
    assert [b["title"] for b in r_case.json()["items"]] == ["Clean Code"]

    r_escape = client.get("/api/books", params={"q": "%"}, headers=headers)
    assert r_escape.status_code == 200
    assert [b["title"] for b in r_escape.json()["items"]] == ["100% 성공 전략"]

    r_underscore = client.get("/api/books", params={"q": "_"}, headers=headers)
    assert r_underscore.status_code == 200
    assert r_underscore.json()["items"] == []

    r_all = client.get("/api/books", params={"q": "   "}, headers=headers)
    assert r_all.status_code == 200
    assert len(r_all.json()["items"]) == 5


def test_AC_003_03_search_empty_results(client, make_user, add_book):
    headers = make_user()
    add_book(headers, title="파이썬 입문", author="홍길동")

    resp = client.get("/api/books", params={"q": "존재하지않는도서"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json() == {"items": []}
    assert resp.json()["items"] == []


def test_AC_004_01_create_book_available_status(client, make_user):
    headers = make_user()
    create_resp = client.post(
        "/api/books",
        json={"title": "클린 코드", "author": "로버트 마틴"},
        headers=headers,
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert isinstance(created["id"], int)
    assert created["title"] == "클린 코드"
    assert created["author"] == "로버트 마틴"
    assert created["status"] == "대여 가능"
    assert created["borrower_name"] is None
    assert created["due_on"] is None
    assert created["borrowed_by_me"] is False

    list_resp = client.get("/api/books", headers=headers)
    assert list_resp.status_code == 200
    items = list_resp.json()["items"]
    matched = [item for item in items if item["id"] == created["id"]]
    assert len(matched) == 1
    assert matched[0]["title"] == "클린 코드"
    assert matched[0]["author"] == "로버트 마틴"
    assert matched[0]["status"] == "대여 가능"
    assert matched[0]["borrower_name"] is None
    assert matched[0]["due_on"] is None
    assert matched[0]["borrowed_by_me"] is False


def test_AC_004_02_create_book_empty_title_rejected(client, make_user):
    headers = make_user()
    for payload in (
        {"title": "", "author": "홍길동"},
        {"title": "   ", "author": "홍길동"},
        {"author": "홍길동"},
        {"title": None, "author": "홍길동"},
    ):
        response = client.post("/api/books", json=payload, headers=headers)
        assert response.status_code == 422
        assert response.json()["detail"] == "제목을 입력해 주세요"

    list_response = client.get("/api/books", headers=headers)
    assert list_response.status_code == 200
    assert list_response.json()["items"] == []
