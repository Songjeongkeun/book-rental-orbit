# 사내 도서 대여 서비스 (book-rental-orbit)

오르빗팀(김하나, 이두리)의 사내 도서 대여 서비스입니다. 직원이 회원가입하고 로그인해 사내 책장의 책을 검색하고 빌리고 반납하게 해서, 누가 어떤 책을 가지고 있는지 항상 알 수 있게 합니다.

## 구현한 기능

| ID | 이름 |
| --- | --- |
| FEAT-001 | 회원가입 |
| FEAT-002 | 로그인과 로그아웃 |
| FEAT-003 | 도서 목록 보기(제목 검색) |
| FEAT-004 | 도서 등록 |
| FEAT-005 | 도서 대여(반납 예정일 14일 뒤) |
| FEAT-006 | 도서 반납(빌린 본인만) |

## 기술 스택

- 백엔드: Python, FastAPI
- 화면: React (Vite)
- 데이터베이스: SQLite
- 인증: hashlib(PBKDF2) 비밀번호 해시, secrets 토큰(12시간 유효), 서버 관리 세션

## 폴더 구조

```
app/            FastAPI 서버 (main, auth, books, loans, db)
frontend/       React 화면 (src/pages: Login, Signup, BookList, BookForm)
tests/          pytest 테스트
Dockerfile      다단계 빌드(화면 빌드 + 서버)
requirements.txt
```

## 설치·실행

Docker로 실행:

```bash
docker build -t book-rental .
docker run --rm -p 8000:8000 -v book-rental-data:/data book-rental
```

접속 주소: http://localhost:8000

Docker 없이 실행(Node.js와 Python 필요):

```bash
pip install -r requirements.txt
cd frontend && npm install && npm run build && cd ..
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

접속 주소: http://localhost:8000

- `GET /health` → `{"status": "ok"}`
- `GET /version` → `{"sha": GIT_SHA 값}`

## 테스트

```bash
pip install -r requirements.txt
python -m pytest
```

## 환경변수

모두 선택이며, 없어도 기본값으로 동작합니다.

| 이름 | 설명 |
| --- | --- |
| BOOK_DB_PATH | SQLite DB 파일 경로 |
| FRONTEND_DIST | 빌드된 화면 폴더 경로 |
| GIT_SHA | `/version` 이 돌려줄 커밋 값 |
| PBKDF2_ITERATIONS | 비밀번호 해시 반복 횟수 |
