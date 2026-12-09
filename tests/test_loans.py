import sqlite3
from datetime import date, timedelta


def _book(client, headers, book_id):
    items = client.get("/api/books", headers=headers).json()["items"]
    return next(i for i in items if i["id"] == book_id)


def test_AC_005_01_borrow_sets_on_loan(client, make_user, add_book):
    # AC-005-01
    h = make_user()
    book = add_book(h)
    r = client.post(f"/api/books/{book['id']}/borrow", headers=h)
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "대여 중"
    assert body["borrower_name"] == "앨리스"
    assert body["due_on"]
    assert body["borrowed_by_me"] is True
    listed = _book(client, h, book["id"])
    assert listed["status"] == "대여 중" and listed["borrower_name"] == "앨리스"


def test_AC_005_02_due_date_is_14_days(client, make_user, add_book):
    # AC-005-02
    h = make_user()
    book = add_book(h)
    r = client.post(f"/api/books/{book['id']}/borrow", headers=h)
    assert r.json()["due_on"] == (date.today() + timedelta(days=14)).isoformat()


def test_AC_005_03_cannot_borrow_twice(client, make_user, add_book, db_file):
    # AC-005-03
    h1 = make_user("alice01", "앨리스")
    h2 = make_user("bob0001", "밥")
    book = add_book(h1)
    assert client.post(f"/api/books/{book['id']}/borrow", headers=h1).status_code == 201
    for h in (h1, h2):
        r = client.post(f"/api/books/{book['id']}/borrow", headers=h)
        assert r.status_code == 409
        assert r.json()["detail"] == "이미 대여 중인 책입니다"
    conn = sqlite3.connect(str(db_file))
    assert conn.execute("SELECT COUNT(*) FROM loans").fetchone()[0] == 1
    conn.close()


def test_AC_005_03_partial_unique_index(client, make_user, add_book, db_file):
    # AC-005-03: DB 수준에서도 반납하지 않은 대여 기록은 책당 하나만 허용
    h = make_user()
    book = add_book(h)
    client.post(f"/api/books/{book['id']}/borrow", headers=h)
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "INSERT INTO loans (book_id, user_id, loaned_on, due_on) VALUES (?, 1, '2026-01-01', '2026-01-15')",
            (book["id"],),
        )
        raised = False
    except sqlite3.IntegrityError:
        raised = True
    conn.close()
    assert raised


def test_borrow_unknown_book_and_auth(client, make_user, add_book):
    h = make_user()
    assert client.post("/api/books/999/borrow", headers=h).status_code == 404
    book = add_book(h)
    assert client.post(f"/api/books/{book['id']}/borrow").status_code == 401
    assert client.post(f"/api/books/{book['id']}/return").status_code == 401


def test_AC_006_01_return_makes_available(client, make_user, add_book, db_file):
    # AC-006-01
    h = make_user()
    book = add_book(h)
    client.post(f"/api/books/{book['id']}/borrow", headers=h)
    r = client.post(f"/api/books/{book['id']}/return", headers=h)
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "대여 가능"
    assert body["borrower_name"] is None and body["due_on"] is None
    assert body["borrowed_by_me"] is False
    assert _book(client, h, book["id"])["status"] == "대여 가능"
    # 반납 기록은 지우지 않고 반납일을 남긴다
    conn = sqlite3.connect(str(db_file))
    rows = conn.execute("SELECT returned_on FROM loans").fetchall()
    conn.close()
    assert len(rows) == 1 and rows[0][0] == date.today().isoformat()


def test_AC_006_02_other_user_cannot_return(client, make_user, add_book):
    # AC-006-02
    h1 = make_user("alice01", "앨리스")
    h2 = make_user("bob0001", "밥")
    book = add_book(h1)
    client.post(f"/api/books/{book['id']}/borrow", headers=h1)
    # 목록에서 borrowed_by_me 는 빌린 본인에게만 true (반납 버튼 표시 기준)
    assert _book(client, h1, book["id"])["borrowed_by_me"] is True
    assert _book(client, h2, book["id"])["borrowed_by_me"] is False
    r = client.post(f"/api/books/{book['id']}/return", headers=h2)
    assert r.status_code == 403
    assert r.json()["detail"] == "본인이 빌린 책만 반납할 수 있습니다"
    still = _book(client, h1, book["id"])
    assert still["status"] == "대여 중" and still["borrower_name"] == "앨리스"


def test_return_when_not_on_loan(client, make_user, add_book):
    h = make_user()
    book = add_book(h)
    r = client.post(f"/api/books/{book['id']}/return", headers=h)
    assert r.status_code == 409
    assert client.post("/api/books/999/return", headers=h).status_code == 404


def test_AC_006_03_reborrow_after_return(client, make_user, add_book, db_file):
    # AC-006-03
    h1 = make_user("alice01", "앨리스")
    h2 = make_user("bob0001", "밥")
    book = add_book(h1)
    client.post(f"/api/books/{book['id']}/borrow", headers=h1)
    client.post(f"/api/books/{book['id']}/return", headers=h1)
    r = client.post(f"/api/books/{book['id']}/borrow", headers=h2)
    assert r.status_code == 201
    assert r.json()["borrower_name"] == "밥"
    conn = sqlite3.connect(str(db_file))
    assert conn.execute("SELECT COUNT(*) FROM loans").fetchone()[0] == 2
    conn.close()
