"""SQLite 저장소: 연결, 스키마, 트랜잭션 헬퍼.

환경 변수 BOOK_DB_PATH 로 DB 파일 경로를 바꿀 수 있다(없으면 기본값 사용).
"""
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timezone

DEFAULT_DB_PATH = "data/book_rental.db"

# TODO(결정 필요): 대여일·반납일을 셀 때의 날짜와 시간대. 지금은 서버 로컬 날짜를 쓴다.
# 제안: 서버 로컬 시간대(한국 표준시) 기준 오늘 날짜.
LOAN_PERIOD_DAYS = 14

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS auth_tokens (
    token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    revoked_at TEXT
);
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS loans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL REFERENCES books(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    loaned_on TEXT NOT NULL,
    due_on TEXT NOT NULL,
    returned_on TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_loans_open_book
    ON loans(book_id) WHERE returned_on IS NULL;
"""


def db_path() -> str:
    return os.environ.get("BOOK_DB_PATH", DEFAULT_DB_PATH)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def today() -> date:
    return date.today()


def connect() -> sqlite3.Connection:
    path = db_path()
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def connection():
    """읽기용 연결."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def transaction():
    """쓰기용 트랜잭션. 예외가 나면 롤백한다."""
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        try:
            yield conn
            conn.execute("COMMIT")
        except BaseException:
            try:
                conn.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise
    finally:
        conn.close()


def init_db() -> None:
    conn = connect()
    try:
        conn.executescript(SCHEMA)
    finally:
        conn.close()
