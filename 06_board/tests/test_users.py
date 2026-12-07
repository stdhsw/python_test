"""사용자 API 테스트 (POST /users, GET /users/me)"""

import pytest

from accounts.models import User


def test_create_user(client):
    """회원가입하면 201, 응답에 비밀번호가 없음, DB에는 해시가 저장됨"""
    response = client.post(
        "/users", {"email": "alice@example.com", "nickname": "alice", "password": "password123"}, format="json"
    )

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert data["nickname"] == "alice"
    assert "password" not in data  # 비밀번호는 응답에 없어야 함

    user = User.objects.get(email="alice@example.com")
    assert user.password != "password123"  # 원래 비밀번호가 아닌 해시가 저장됨
    assert user.check_password("password123")


def test_create_user_duplicate_email(client, auth_headers):
    """이미 가입된 이메일이면 400"""
    # auth_headers fixture가 alice@example.com을 이미 가입시킴
    response = client.post(
        "/users", {"email": "alice@example.com", "nickname": "other", "password": "password123"}, format="json"
    )

    assert response.status_code == 400
    assert "email" in response.json()  # 어느 항목이 문제인지 알려 줌


def test_create_user_duplicate_nickname(client, auth_headers):
    """이미 쓰는 닉네임이면 400"""
    response = client.post(
        "/users", {"email": "other@example.com", "nickname": "alice", "password": "password123"}, format="json"
    )

    assert response.status_code == 400
    assert "nickname" in response.json()


@pytest.mark.parametrize(
    "body",
    [
        {"email": "not-an-email", "nickname": "alice", "password": "password123"},  # 이메일 형식 아님
        {"email": "alice@example.com", "nickname": "", "password": "password123"},  # 닉네임 비어 있음
        {"email": "alice@example.com", "nickname": "alice", "password": "short"},  # 비밀번호 8자 미만
    ],
)
def test_create_user_invalid(client, body):
    """요청 값이 규칙에 맞지 않으면 400 (parametrize로 3가지 경우를 각각 실행)"""
    response = client.post("/users", body, format="json")

    assert response.status_code == 400


def test_read_me(client, auth_headers):
    """토큰을 보내면 내 정보"""
    response = client.get("/users/me", **auth_headers)

    assert response.status_code == 200
    assert response.json()["nickname"] == "alice"


def test_read_me_without_token(client):
    """토큰이 없으면 401"""
    response = client.get("/users/me")

    assert response.status_code == 401


def test_read_me_with_wrong_token(client):
    """토큰이 틀리면 401"""
    response = client.get("/users/me", HTTP_AUTHORIZATION="Bearer wrong-token")

    assert response.status_code == 401
