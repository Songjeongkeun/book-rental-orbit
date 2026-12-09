def _titles(resp):
    return [b["title"] for b in resp.json()["items"]]


def test_AC_003_01_list_shows_all_books(client, make_user, add_book):
    # AC-003-01
    h = make_user()
    add_book(h, "파이썬 입문", "홍길동")
    add_book(h, "Clean Code", "Robert Martin")
    r = client.get("/api/books", headers=h)
    assert r.status_code == 200
    items = r.json()["items"]
    assert len(items) == 2
    for item in items:
        assert {"id", "title", "author", "status", "borrower_name", "due_on", "borrowed_by_me"} <= set(item)
    assert items[0]["title"] == "파이썬 입문"
    assert items[0]["author"] == "홍길동"
    assert items[0]["status"] == "대여 가능"


def test_AC_003_02_search_by_title(client, make_user, add_book):
    # AC-003-02
    h = make_user()
    add_book(h, "파이썬 입문", "홍길동")
    add_book(h, "Clean Code", "Robert Martin")
    add_book(h, "100% 성공", "누구")
    assert _titles(client.get("/api/books", params={"q": "파이썬"}, headers=h)) == ["파이썬 입문"]
    assert _titles(client.get("/api/books", params={"q": "  clean "}, headers=h)) == ["Clean Code"]
    # LIKE 특수문자는 글자 그대로 취급한다
    assert _titles(client.get("/api/books", params={"q": "%"}, headers=h)) == ["100% 성공"]
    assert _titles(client.get("/api/books", params={"q": "_"}, headers=h)) == []
    assert len(client.get("/api/books", params={"q": ""}, headers=h).json()["items"]) == 3


def test_AC_003_03_search_no_result(client, make_user, add_book):
    # AC-003-03
    h = make_user()
    add_book(h)
    r = client.get("/api/books", params={"q": "없는책"}, headers=h)
    assert r.status_code == 200
    assert r.json() == {"items": []}


def test_AC_004_01_create_book_available(client, make_user):
    # AC-004-01
    h = make_user()
    r = client.post("/api/books", json={"title": "  새 책 ", "author": "저자A"}, headers=h)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "새 책"
    assert body["status"] == "대여 가능"
    assert body["borrower_name"] is None and body["due_on"] is None
    assert body["borrowed_by_me"] is False
    items = client.get("/api/books", headers=h).json()["items"]
    assert [i["status"] for i in items] == ["대여 가능"]


def test_AC_004_02_empty_title_rejected(client, make_user):
    # AC-004-02
    h = make_user()
    for body in ({"title": "", "author": "저자"}, {"title": "   "}, {"author": "저자"}):
        r = client.post("/api/books", json=body, headers=h)
        assert r.status_code == 422
        assert r.json()["detail"] == "제목을 입력해 주세요"
    assert client.get("/api/books", headers=h).json()["items"] == []
    r = client.post("/api/books", json={"title": "가" * 101}, headers=h)
    assert r.status_code == 422


def test_AC_004_01_books_require_auth(client):
    assert client.post("/api/books", json={"title": "x"}).status_code == 401
