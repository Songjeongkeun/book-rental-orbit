"""회원가입, 로그인, 로그아웃, 현재 사용자 조회와 인증 의존성."""
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Body, Depends, Header, HTTPException, Response

from app.db import connection, now_utc, transaction

router = APIRouter(prefix="/api/auth", tags=["auth"])

TOKEN_HOURS = 12
USERNAME_RE = re.compile(r"[a-z0-9]{4,20}", re.ASCII)

MSG_DUPLICATE = "이미 사용 중인 아이디입니다"
MSG_PASSWORD_LENGTH = "비밀번호는 8~64자여야 합니다"
MSG_PASSWORD_MISMATCH = "비밀번호가 서로 다릅니다"
MSG_FORMAT = "입력 형식이 올바르지 않습니다"
MSG_SAVE_FAILED = "저장하지 못했습니다. 다시 시도해 주세요."
MSG_LOGIN_FAILED = "아이디 또는 비밀번호가 맞지 않습니다"
MSG_LOGIN_REQUIRED = "로그인이 필요합니다"


def _iterations() -> int:
    try:
        return max(1, int(os.environ.get("PBKDF2_ITERATIONS", "200000")))
    except ValueError:
        return 200000


def hash_password(password: str) -> str:
    iterations = _iterations()
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, iterations, salt_hex, digest_hex = stored.split("$")
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


def _text(value) -> str:
    return value if isinstance(value, str) else ""


@router.post("/signup", status_code=201)
def signup(payload: dict = Body(...)):
    username = _text(payload.get("username")).strip().lower()
    name = _text(payload.get("name")).strip()
    password = _text(payload.get("password"))
    confirm = _text(payload.get("password_confirm"))

    if not USERNAME_RE.fullmatch(username) or not (1 <= len(name) <= 20):
        raise HTTPException(status_code=422, detail=MSG_FORMAT)
    if not (8 <= len(password) <= 64):
        raise HTTPException(status_code=422, detail=MSG_PASSWORD_LENGTH)
    if password != confirm:
        raise HTTPException(status_code=422, detail=MSG_PASSWORD_MISMATCH)

    password_hash = hash_password(password)
    try:
        with transaction() as conn:
            exists = conn.execute(
                "SELECT 1 FROM users WHERE username = ?", (username,)
            ).fetchone()
            if exists:
                raise HTTPException(status_code=409, detail=MSG_DUPLICATE)
            cur = conn.execute(
                "INSERT INTO users (username, password_hash, name, created_at) VALUES (?, ?, ?, ?)",
                (username, password_hash, name, now_utc().isoformat()),
            )
            user_id = cur.lastrowid
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail=MSG_DUPLICATE)
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail=MSG_SAVE_FAILED)
    return {"id": user_id, "username": username, "name": name}


@router.post("/login")
def login(payload: dict = Body(...)):
    username = _text(payload.get("username")).strip().lower()
    password = _text(payload.get("password"))

    try:
        with connection() as conn:
            row = conn.execute(
                "SELECT id, username, name, password_hash FROM users WHERE username = ?",
                (username,),
            ).fetchone()
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail=MSG_SAVE_FAILED)

    # 아이디가 없어도 해시 계산을 한 번 해서 응답 차이를 줄인다.
    stored = row["password_hash"] if row else hash_password("dummy-password")
    ok = verify_password(password, stored)
    if not row or not ok:
        raise HTTPException(status_code=401, detail=MSG_LOGIN_FAILED)

    token = secrets.token_urlsafe(32)
    created = now_utc()
    expires = created + timedelta(hours=TOKEN_HOURS)
    try:
        with transaction() as conn:
            conn.execute(
                "INSERT INTO auth_tokens (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
                (token, row["id"], created.isoformat(), expires.isoformat()),
            )
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail=MSG_SAVE_FAILED)
    return {
        "token": token,
        "expires_at": expires.isoformat(),
        "user": {"id": row["id"], "username": row["username"], "name": row["name"]},
    }


def get_current_user(authorization: Optional[str] = Header(default=None)) -> dict:
    """유효한 토큰의 사용자를 돌려준다. 없거나 폐기·만료면 401."""
    unauthorized = HTTPException(status_code=401, detail=MSG_LOGIN_REQUIRED)
    if not authorization:
        raise unauthorized
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise unauthorized
    token = parts[1]
    try:
        with connection() as conn:
            row = conn.execute(
                "SELECT t.token, t.expires_at, t.revoked_at, u.id, u.username, u.name "
                "FROM auth_tokens t JOIN users u ON u.id = t.user_id WHERE t.token = ?",
                (token,),
            ).fetchone()
    except sqlite3.Error:
        raise unauthorized
    if not row or row["revoked_at"] is not None:
        raise unauthorized
    try:
        expires = datetime.fromisoformat(row["expires_at"])
    except ValueError:
        raise unauthorized
    if now_utc() >= expires:
        raise unauthorized
    return {"id": row["id"], "username": row["username"], "name": row["name"], "token": token}


@router.post("/logout", status_code=204)
def logout(user: dict = Depends(get_current_user)):
    try:
        with transaction() as conn:
            conn.execute(
                "UPDATE auth_tokens SET revoked_at = ? WHERE token = ? AND revoked_at IS NULL",
                (now_utc().isoformat(), user["token"]),
            )
    except sqlite3.Error:
        raise HTTPException(status_code=500, detail=MSG_SAVE_FAILED)
    return Response(status_code=204)


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return {"id": user["id"], "username": user["username"], "name": user["name"]}
