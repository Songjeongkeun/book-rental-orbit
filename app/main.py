"""FastAPI 앱 조립: API 라우터, 헬스체크, 정적 화면(React 빌드 결과) 제공."""
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse

from app import auth, books, loans
from app.db import init_db

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DIST = BASE_DIR / "frontend" / "dist"


def create_app(static_dir: Optional[str] = None) -> FastAPI:
    dist = Path(static_dir or os.environ.get("FRONTEND_DIST") or DEFAULT_DIST).resolve()

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        init_db()
        print("사내 도서 대여 서비스 접속 주소: http://localhost:8000", flush=True)
        yield

    app = FastAPI(title="사내 도서 대여 서비스", lifespan=lifespan)
    app.include_router(auth.router)
    app.include_router(books.router)
    app.include_router(loans.router)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/version")
    def version():
        return {"sha": os.environ.get("GIT_SHA", "")}

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str):
        if full_path == "api" or full_path.startswith("api/"):
            return JSONResponse(status_code=404, content={"detail": "찾을 수 없습니다"})
        if full_path:
            candidate = (dist / full_path).resolve()
            if dist in candidate.parents and candidate.is_file():
                return FileResponse(candidate)
        index = dist / "index.html"
        if index.is_file():
            return FileResponse(index)
        return JSONResponse(status_code=404, content={"detail": "화면 파일이 없습니다"})

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)
