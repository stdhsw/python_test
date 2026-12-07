"""로그인 API 테스트 (POST /auth/token, POST /auth/token/refresh)"""


def signup(client):
    """로그인 테스트용 사용자(alice) 가입"""
    client.post(
        "/users", {"email": "alice@example.com", "nickname": "alice", "password": "password123"}, format="json"
    )


def test_login(client):
    """맞는 이메일·비밀번호면 200과 access·refresh 토큰"""
    signup(client)

    response = client.post("/auth/token", {"email": "alice@example.com", "password": "password123"}, format="json")

    assert response.status_code == 200
    data = response.json()
    assert data["access"]  # 비어 있지 않음
    assert data["refresh"]


def test_login_wrong_password(client):
    """비밀번호가 틀리면 401"""
    signup(client)

    response = client.post("/auth/token", {"email": "alice@example.com", "password": "wrong-password"}, format="json")

    assert response.status_code == 401


def test_login_unknown_email(client):
    """가입하지 않은 이메일이면 401"""
    response = client.post("/auth/token", {"email": "nobody@example.com", "password": "password123"}, format="json")

    assert response.status_code == 401


def test_refresh_token(client):
    """refresh 토큰을 보내면 새 access 토큰"""
    signup(client)
    tokens = client.post(
        "/auth/token", {"email": "alice@example.com", "password": "password123"}, format="json"
    ).json()

    response = client.post("/auth/token/refresh", {"refresh": tokens["refresh"]}, format="json")

    assert response.status_code == 200
    assert response.json()["access"]
