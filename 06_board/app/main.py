"""앱 시작점

FastAPI 앱을 만들고, 기능별 라우터를 붙인다.
실행: uv run fastapi dev app/main.py
"""

from fastapi import FastAPI

from app.routers import auth, comments, posts, users

app = FastAPI(title="블로그 API")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)
app.include_router(comments.router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """서버가 살아 있는지 확인"""
    return {"status": "ok"}
