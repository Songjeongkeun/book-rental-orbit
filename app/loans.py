"""도서 대여와 반납."""
import sqlite3
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException

from app.auth import MSG_SAVE_FAILED, get_current_user
from app.books import fetch_book
from app.db import LOAN_PERIOD_DAYS, today, transaction

router = APIRouter(prefix="/api/books", tags=["loans"])

MSG_ALREADY_BORROWED = "이미 대여 중인 책입니다"
MSG_NOT_FOUND = "책을 찾을 수 없습니다"
MSG_NOT_OWNER = "본인이 빌린 책만 반납할 수 있습니다"
# TODO(결정 필요): 대여 가능한 책에 반납 요청이 올 때의 응답. 제안: 409 '대여 중인 책이 아닙니다'.
MSG_NOT_ON_LOAN = "대여 중인 책이 아닙니다"


@router.post("/{book_id}/borrow", status_code=201)
def borrow(book_id: int, user: dict = Depends(get_current_user)):
    try:
        with transaction() as conn:
            if conn.execute("SELECT 1 FROM books WHERE id = ?", (book_id,)).fetchone() is None:
                raise HTTPException(status_code=404, detail=MSG_NOT_FOUND)
            open_loan = conn.execute(
                "SELECT 1 FROM loans WHERE book_id = ? AND returned_on IS NULL", (book_id,)
            ).fetchone()
            if open_loan:
                raise HTTPException(status_code=409, detail=MSG_ALREADY_BORROWED)
            loaned_on = today()
            due_on = loaned_on + timedelta(days=LOAN_PERIOD_DAYS)
            conn.execute(
                "INSERT INTO loans (book_id, user_id, loaned_on, due_on) VALUES (?, ?, ?, ?)",
                (book_id, user["id"], loaned_on.isoformat(), due_on.isoformat()),
            )
            item = fetch_book(conn, book_id, user["id"])
    except sqlite3.IntegrityError:
        # 동시 요청으로 부분 유니크 인덱스를 어긴 경우
        raise HTTPException(status_code=409, detail=MSG_ALREADY_BORROWED)
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail=MSG_SAVE_FAILED)
    return item


@router.post("/{book_id}/return")
def return_book(book_id: int, user: dict = Depends(get_current_user)):
    try:
        with transaction() as conn:
            if conn.execute("SELECT 1 FROM books WHERE id = ?", (book_id,)).fetchone() is None:
                raise HTTPException(status_code=404, detail=MSG_NOT_FOUND)
            loan = conn.execute(
                "SELECT id, user_id FROM loans WHERE book_id = ? AND returned_on IS NULL",
                (book_id,),
            ).fetchone()
            if loan is None:
                raise HTTPException(status_code=409, detail=MSG_NOT_ON_LOAN)
            if loan["user_id"] != user["id"]:
                raise HTTPException(status_code=403, detail=MSG_NOT_OWNER)
            conn.execute(
                "UPDATE loans SET returned_on = ? WHERE id = ?",
                (today().isoformat(), loan["id"]),
            )
            item = fetch_book(conn, book_id, user["id"])
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail=MSG_SAVE_FAILED)
    return item
