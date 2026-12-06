"""테스트 공통 준비 (fixture)

- 테스트는 개발 DB(dev_db)가 아닌 테스트 DB(dev_test)의 board 스키마를 쓴다.
- 테스트 시작 전에 Alembic으로 테이블을 만들고, 테스트마다 데이터를 비운다.
"""

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlmodel import Session

from app.config import settings
from app.database import create_db_engine, get_session
from app.main import app

test_engine = create_db_engine(settings.test_database_url)  # 앱과 같은 search_path(board)


@pytest.fixture(scope="session", autouse=True)
def migrate_test_db():
    """테스트 전체에서 한 번: 테스트 DB에 마이그레이션 적용 (alembic upgrade head)"""
    config = Config("alembic.ini")
    config.attributes["database_url"] = settings.test_database_url  # alembic/env.py가 이 주소를 쓴다
    command.upgrade(config, "head")


@pytest.fixture
def session():
    """테스트마다: 데이터를 비우고 테스트 DB Session을 준다"""
    with test_engine.begin() as conn:
        # RESTART IDENTITY: 번호도 1부터 다시 시작
        conn.execute(text("TRUNCATE comments, posts, users RESTART IDENTITY CASCADE"))
    with Session(test_engine) as session:
        yield session


@pytest.fixture
def client(session):
    """앱이 dev_db 대신 dev_test Session을 쓰게 바꾼 TestClient"""
    app.dependency_overrides[get_session] = lambda: session  # get_session 대신 이 함수를 쓴다
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()  # 다음 테스트에 영향을 주지 않게 되돌림


@pytest.fixture
def make_user(client):
    """회원가입 + 로그인을 하고 인증 헤더를 돌려주는 함수를 준다

    사용 예: headers = make_user("bob@example.com", "bob")
    """

    def _make_user(email: str, nickname: str, password: str = "password123") -> dict[str, str]:
        """회원가입 → 로그인 → {"Authorization": "Bearer <토큰>"} 돌려주기"""
        client.post("/users", json={"email": email, "nickname": nickname, "password": password})
        response = client.post("/auth/token", data={"username": email, "password": password})
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _make_user


@pytest.fixture
def auth_headers(make_user):
    """기본 사용자(alice)로 로그인한 인증 헤더"""
    return make_user("alice@example.com", "alice")


@pytest.fixture
def other_headers(make_user):
    """다른 사용자(bob)로 로그인한 인증 헤더 (권한 테스트용)"""
    return make_user("bob@example.com", "bob")


@pytest.fixture
def post_id(client, auth_headers) -> int:
    """alice가 쓴 글 하나를 만들고 번호를 준다"""
    response = client.post("/posts", json={"title": "첫 글", "content": "안녕하세요"}, headers=auth_headers)
    return response.json()["id"]
