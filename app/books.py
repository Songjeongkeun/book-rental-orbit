"""도서 목록(검색)과 도서 등록."""
import sqlite3
from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Query

from app.auth import MSG_SAVE_FAILED, get_current_user
from app.db import connection, now_utc, transaction

router = APIRouter(prefix="/api/books", tags=["books"])

STATUS_AVAILABLE = "대여 가능"
STATUS_ON_LOAN = "대여 중"
MSG_TITLE_REQUIRED = "제목을 입력해 주세요"
MSG_TOO_LONG = "입력 길이가 너무 깁니다 (제목 100자, 저자 50자 이하)"

BOOK_SELECT = (
    "SELECT b.id AS id, b.title AS title, b.author AS author, "
    "l.user_id AS borrower_id, u.name AS borrower_name, l.due_on AS due_on "
    "FROM books b "
    "LEFT JOIN loans l ON l.book_id = b.id AND l.returned_on IS NULL "
    "LEFT JOIN users u ON u.id = l.user_id "
)


def row_to_item(row, me_id: int) -> dict:
    borrowed = row["borrower_id"] is not None
    return {
        "id": row["id"],
        "title": row["title"],
        "author": row["author"] or None,
        "status": STATUS_ON_LOAN if borrowed else STATUS_AVAILABLE,
        "borrower_name": row["borrower_name"] if borrowed else None,
        "due_on": row["due_on"] if borrowed else None,
        "borrowed_by_me": bool(borrowed and row["borrower_id"] == me_id),
    }


def fetch_book(conn, book_id: int, me_id: int) -> Optional[dict]:
    row = conn.execute(BOOK_SELECT + "WHERE b.id = ?", (book_id,)).fetchone()
    return row_to_item(row, me_id) if row else None


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@router.get("")
def list_books(q: Optional[str] = Query(default=None), user: dict = Depends(get_current_user)):
    term = (q or "").strip()
    sql = BOOK_SELECT
    params: tuple = ()
    if term:
        # SQLite LIKE 는 ASCII 영문 대소문자를 구분하지 않는다.
        sql += "WHERE b.title LIKE ? ESCAPE '\\' "
        params = ("%" + _escape_like(term) + "%",)
    sql += "ORDER BY b.id"
    try:
        with connection() as conn:
            rows = conn.execute(sql, params).fetchall()
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail=MSG_SAVE_FAILED)
    return {"items": [row_to_item(r, user["id"]) for r in rows]}


@router.post("", status_code=201)
def create_book(payload: dict = Body(...), user: dict = Depends(get_current_user)):
    raw_title = payload.get("title")
    raw_author = payload.get("author")
    title = raw_title.strip() if isinstance(raw_title, str) else ""
    author = raw_author.strip() if isinstance(raw_author, str) else ""
    if not title:
        raise HTTPException(status_code=422, detail=MSG_TITLE_REQUIRED)
    if len(title) > 100 or len(author) > 50:
        raise HTTPException(status_code=422, detail=MSG_TOO_LONG)
    try:
        with transaction() as conn:
            cur = conn.execute(
                "INSERT INTO books (title, author, created_at) VALUES (?, ?, ?)",
                (title, author or None, now_utc().isoformat()),
            )
            item = fetch_book(conn, cur.lastrowid, user["id"])
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail=MSG_SAVE_FAILED)
    return item
