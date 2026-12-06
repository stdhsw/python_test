"""로그인 API 테스트 (POST /auth/token)"""


def signup(client):
    """로그인 테스트용 사용자(alice) 가입"""
    client.post("/users", json={"email": "alice@example.com", "nickname": "alice", "password": "password123"})


def test_login(client):
    """맞는 이메일·비밀번호면 200과 토큰"""
    signup(client)

    # 로그인은 JSON이 아닌 form 형식 (data=), 이메일은 username에 넣는다
    response = client.post("/auth/token", data={"username": "alice@example.com", "password": "password123"})

    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["access_token"]  # 비어 있지 않음


def test_login_wrong_password(client):
    """비밀번호가 틀리면 401"""
    signup(client)

    response = client.post("/auth/token", data={"username": "alice@example.com", "password": "wrong-password"})

    assert response.status_code == 401


def test_login_unknown_email(client):
    """가입하지 않은 이메일이면 401"""
    response = client.post("/auth/token", data={"username": "nobody@example.com", "password": "password123"})

    assert response.status_code == 401
