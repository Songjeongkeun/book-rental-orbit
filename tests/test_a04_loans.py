import sqlite3
from datetime import date, timedelta


def test_AC_005_01_borrow_book_sets_loaned_status(client, make_user, add_book):
    headers = make_user(username="kimhana01", name="김하나")
    book = add_book(headers, title="클린 코드", author="로버트 마틴")
    assert book["status"] == "대여 가능"
    assert book["borrower_name"] is None
    assert book["due_on"] is None

    res = client.post(f"/api/books/{book['id']}/borrow", headers=headers)
    assert res.status_code == 201

    borrowed = res.json()
    expected_due_on = (date.today() + timedelta(days=14)).isoformat()
    assert borrowed["id"] == book["id"]
    assert borrowed["status"] == "대여 중"
    assert borrowed["borrower_name"] == "김하나"
    assert borrowed["due_on"] == expected_due_on
    assert borrowed["borrowed_by_me"] is True

    list_res = client.get("/api/books", headers=headers)
    assert list_res.status_code == 200
    items = list_res.json()["items"]
    target = next(item for item in items if item["id"] == book["id"])
    assert target["status"] == "대여 중"
    assert target["borrower_name"] == "김하나"
    assert target["due_on"] == expected_due_on
    assert target["borrowed_by_me"] is True


def test_AC_005_02_due_date_is_14_days_after_loan_date(client, make_user, add_book, db_file):
    headers = make_user()
    book = add_book(headers, title="테스트 도서", author="저자")

    before_loan = date.today()
    resp = client.post(f"/api/books/{book['id']}/borrow", headers=headers)
    after_loan = date.today()

    assert resp.status_code == 201
    borrowed = resp.json()
    assert borrowed["status"] == "대여 중"

    conn = sqlite3.connect(str(db_file))
    try:
        row = conn.execute(
            "SELECT loaned_on, due_on FROM loans WHERE book_id = ? AND returned_on IS NULL",
            (book["id"],),
        ).fetchone()
    finally:
        conn.close()

    assert row is not None
    loaned_on = date.fromisoformat(row[0])
    due_on = date.fromisoformat(row[1])

    assert before_loan <= loaned_on <= after_loan
    expected_due_on = loaned_on + timedelta(days=14)
    assert due_on == expected_due_on
    assert borrowed["due_on"] == expected_due_on.isoformat()

    list_resp = client.get("/api/books", headers=headers)
    assert list_resp.status_code == 200
    listed_book = next(item for item in list_resp.json()["items"] if item["id"] == book["id"])
    assert listed_book["due_on"] == expected_due_on.isoformat()


def test_AC_005_03_borrow_already_loaned_book_rejected(client, make_user, add_book, db_file):
    alice_headers = make_user("alice01", "앨리스")
    bob_headers = make_user("bob0001", "밥")
    book = add_book(alice_headers, title="클린 아키텍처", author="로버트 마틴")

    first = client.post(f"/api/books/{book['id']}/borrow", headers=alice_headers)
    assert first.status_code == 201
    assert first.json()["status"] == "대여 중"

    for headers in (bob_headers, alice_headers):
        rejected = client.post(f"/api/books/{book['id']}/borrow", headers=headers)
        assert rejected.status_code == 409
        assert rejected.json()["detail"] == "이미 대여 중인 책입니다"

    listed = client.get("/api/books", headers=bob_headers)
    assert listed.status_code == 200
    items = [item for item in listed.json()["items"] if item["id"] == book["id"]]
    assert len(items) == 1
    assert items[0]["status"] == "대여 중"
    assert items[0]["borrower_name"] == "앨리스"
    assert items[0]["borrowed_by_me"] is False

    conn = sqlite3.connect(str(db_file))
    try:
        loan_count = conn.execute(
            "SELECT COUNT(*) FROM loans WHERE book_id = ? AND returned_on IS NULL",
            (book["id"],),
        ).fetchone()[0]
    finally:
        conn.close()
    assert loan_count == 1


def test_AC_006_01_return_own_borrowed_book(client, make_user, add_book, db_file):
    headers = make_user()
    book = add_book(headers, title="클린 아키텍처", author="로버트 마틴")

    borrow_resp = client.post(f"/api/books/{book['id']}/borrow", headers=headers)
    assert borrow_resp.status_code == 201
    assert borrow_resp.json()["status"] == "대여 중"
    assert borrow_resp.json()["borrowed_by_me"] is True

    return_resp = client.post(f"/api/books/{book['id']}/return", headers=headers)
    assert return_resp.status_code == 200
    body = return_resp.json()
    assert body["id"] == book["id"]
    assert body["status"] == "대여 가능"
    assert body["borrower_name"] is None
    assert body["due_on"] is None
    assert body["borrowed_by_me"] is False

    list_resp = client.get("/api/books", headers=headers)
    assert list_resp.status_code == 200
    listed = next(item for item in list_resp.json()["items"] if item["id"] == book["id"])
    assert listed["status"] == "대여 가능"
    assert listed["borrower_name"] is None
    assert listed["due_on"] is None
    assert listed["borrowed_by_me"] is False

    conn = sqlite3.connect(str(db_file))
    try:
        rows = conn.execute(
            "SELECT returned_on FROM loans WHERE book_id = ?", (book["id"],)
        ).fetchall()
    finally:
        conn.close()
    assert len(rows) == 1
    assert rows[0][0] == date.today().isoformat()


def test_AC_006_02_return_other_users_book_forbidden(client, make_user, add_book, db_file):
    borrower_headers = make_user("alice01", "앨리스")
    other_headers = make_user("bob0001", "밥")
    book = add_book(borrower_headers, "테스트 도서", "김작가")

    borrow_resp = client.post(f"/api/books/{book['id']}/borrow", headers=borrower_headers)
    assert borrow_resp.status_code == 201

    borrower_books = client.get("/api/books", headers=borrower_headers)
    assert borrower_books.status_code == 200
    borrower_item = next(i for i in borrower_books.json()["items"] if i["id"] == book["id"])
    assert borrower_item["borrowed_by_me"] is True

    other_books = client.get("/api/books", headers=other_headers)
    assert other_books.status_code == 200
    other_item = next(i for i in other_books.json()["items"] if i["id"] == book["id"])
    assert other_item["status"] == "대여 중"
    assert other_item["borrower_name"] == "앨리스"
    assert other_item["borrowed_by_me"] is False

    return_resp = client.post(f"/api/books/{book['id']}/return", headers=other_headers)
    assert return_resp.status_code == 403
    assert return_resp.json()["detail"] == "본인이 빌린 책만 반납할 수 있습니다"

    after_books = client.get("/api/books", headers=borrower_headers)
    assert after_books.status_code == 200
    after_item = next(i for i in after_books.json()["items"] if i["id"] == book["id"])
    assert after_item["status"] == "대여 중"
    assert after_item["borrower_name"] == "앨리스"
    assert after_item["borrowed_by_me"] is True

    conn = sqlite3.connect(str(db_file))
    try:
        row = conn.execute(
            "SELECT returned_on FROM loans WHERE book_id = ?", (book["id"],)
        ).fetchone()
        assert row is not None
        assert row[0] is None
    finally:
        conn.close()


def test_AC_006_03_returned_book_can_be_borrowed_by_another_user(
    client, make_user, add_book, db_file
):
    alice_headers = make_user("alice01", "앨리스")
    bob_headers = make_user("bob0001", "밥")
    book = add_book(alice_headers, "클린 코드", "로버트 마틴")

    borrow_alice = client.post(f"/api/books/{book['id']}/borrow", headers=alice_headers)
    assert borrow_alice.status_code == 201
    assert borrow_alice.json()["status"] == "대여 중"
    assert borrow_alice.json()["borrower_name"] == "앨리스"

    ret_alice = client.post(f"/api/books/{book['id']}/return", headers=alice_headers)
    assert ret_alice.status_code == 200
    assert ret_alice.json()["status"] == "대여 가능"
    assert ret_alice.json()["borrower_name"] is None
    assert ret_alice.json()["due_on"] is None
    assert ret_alice.json()["borrowed_by_me"] is False

    borrow_bob = client.post(f"/api/books/{book['id']}/borrow", headers=bob_headers)
    assert borrow_bob.status_code == 201
    bob_body = borrow_bob.json()
    assert bob_body["status"] == "대여 중"
    assert bob_body["borrower_name"] == "밥"
    assert bob_body["due_on"] == (date.today() + timedelta(days=14)).isoformat()
    assert bob_body["borrowed_by_me"] is True

    items_for_alice = client.get("/api/books", headers=alice_headers).json()["items"]
    listed_for_alice = next(item for item in items_for_alice if item["id"] == book["id"])
    assert listed_for_alice["status"] == "대여 중"
    assert listed_for_alice["borrower_name"] == "밥"
    assert listed_for_alice["borrowed_by_me"] is False

    items_for_bob = client.get("/api/books", headers=bob_headers).json()["items"]
    listed_for_bob = next(item for item in items_for_bob if item["id"] == book["id"])
    assert listed_for_bob["status"] == "대여 중"
    assert listed_for_bob["borrower_name"] == "밥"
    assert listed_for_bob["borrowed_by_me"] is True

    conn = sqlite3.connect(str(db_file))
    try:
        rows = conn.execute(
            "SELECT returned_on FROM loans WHERE book_id = ? ORDER BY id",
            (book["id"],),
        ).fetchall()
    finally:
        conn.close()
    assert len(rows) == 2
    assert rows[0][0] == date.today().isoformat()
    assert rows[1][0] is None
