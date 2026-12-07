"""테스트 공통 준비 (fixture)

- 테스트는 dev_db가 아닌 테스트용 DB(test_board)를 쓴다.
  pytest-django가 테스트 시작 때 DB를 만들고 migrate하며, 끝나면 지운다.
- 테스트마다 트랜잭션을 열고 끝나면 되돌리므로(rollback) 다음 테스트에 데이터가 남지 않는다.
  단, id 번호는 되돌아가지 않으므로 테스트에서 id를 1, 2처럼 정해 두고 비교하지 않는다.
"""

import pytest
from rest_framework.test import APIClient


@pytest.fixture(autouse=True)
def enable_db(db):
    """모든 테스트에서 DB를 쓸 수 있게 한다 (pytest-django의 db fixture를 자동으로 사용)"""


@pytest.fixture
def client():
    """API 요청을 보내는 테스트용 클라이언트 (서버를 띄우지 않고 Django에 바로 요청)"""
    return APIClient()


@pytest.fixture
def make_user(client):
    """회원가입 + 로그인을 하고 인증 헤더를 돌려주는 함수를 준다

    사용 예: headers = make_user("bob@example.com", "bob")
    """

    def _make_user(email: str, nickname: str, password: str = "password123") -> dict[str, str]:
        """회원가입 → 로그인 → {"Authorization": "Bearer <토큰>"} 돌려주기"""
        client.post("/users", {"email": email, "nickname": nickname, "password": password}, format="json")
        response = client.post("/auth/token", {"email": email, "password": password}, format="json")
        token = response.json()["access"]
        # APIClient는 헤더 이름을 HTTP_ 로 시작하는 Django 방식으로 받는다
        return {"HTTP_AUTHORIZATION": f"Bearer {token}"}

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
    response = client.post("/posts", {"title": "첫 글", "content": "안녕하세요"}, format="json", **auth_headers)
    return response.json()["id"]
