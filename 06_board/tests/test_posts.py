"""게시글 API 테스트 (/posts)"""


def test_create_post(client, auth_headers):
    """글을 쓰면 201, 조회수 0, 작성자는 로그인한 사용자"""
    response = client.post("/posts", json={"title": "첫 글", "content": "안녕하세요"}, headers=auth_headers)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "첫 글"
    assert data["content"] == "안녕하세요"
    assert data["view_count"] == 0
    assert data["author_id"] == 1


def test_create_post_without_token(client):
    """로그인하지 않고 글을 쓰면 401"""
    response = client.post("/posts", json={"title": "첫 글", "content": "안녕하세요"})

    assert response.status_code == 401


def test_create_post_empty_title(client, auth_headers):
    """제목이 비어 있으면 422"""
    response = client.post("/posts", json={"title": "", "content": "안녕하세요"}, headers=auth_headers)

    assert response.status_code == 422


def test_list_posts_newest_first(client, auth_headers):
    """글 목록은 최신 글이 먼저"""
    for title in ["1번 글", "2번 글", "3번 글"]:
        client.post("/posts", json={"title": title, "content": "내용"}, headers=auth_headers)

    response = client.get("/posts")

    assert response.status_code == 200
    titles = [post["title"] for post in response.json()]
    assert titles == ["3번 글", "2번 글", "1번 글"]


def test_list_posts_offset_limit(client, auth_headers):
    """offset만큼 건너뛰고 limit개만 가져옴"""
    for title in ["1번 글", "2번 글", "3번 글"]:
        client.post("/posts", json={"title": title, "content": "내용"}, headers=auth_headers)

    response = client.get("/posts", params={"offset": 1, "limit": 1})

    titles = [post["title"] for post in response.json()]
    assert titles == ["2번 글"]


def test_read_post_increases_view_count(client, post_id):
    """글을 볼 때마다 조회수가 1씩 늘어남"""
    client.get(f"/posts/{post_id}")
    response = client.get(f"/posts/{post_id}")

    assert response.status_code == 200
    assert response.json()["view_count"] == 2


def test_read_post_not_found(client):
    """없는 글이면 404"""
    response = client.get("/posts/999")

    assert response.status_code == 404


def test_update_post(client, auth_headers, post_id):
    """보낸 항목만 바뀌고 updated_at이 갱신됨"""
    response = client.patch(f"/posts/{post_id}", json={"title": "고친 제목"}, headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "고친 제목"
    assert data["content"] == "안녕하세요"  # 보내지 않은 항목은 그대로
    assert data["updated_at"] > data["created_at"]


def test_update_post_by_other_user(client, other_headers, post_id):
    """남의 글을 수정하면 403"""
    response = client.patch(f"/posts/{post_id}", json={"title": "남의 글 수정"}, headers=other_headers)

    assert response.status_code == 403


def test_delete_post(client, auth_headers, post_id):
    """글을 지우면 204, 이후 조회하면 404"""
    response = client.delete(f"/posts/{post_id}", headers=auth_headers)

    assert response.status_code == 204
    assert client.get(f"/posts/{post_id}").status_code == 404


def test_delete_post_by_other_user(client, other_headers, post_id):
    """남의 글을 지우면 403"""
    response = client.delete(f"/posts/{post_id}", headers=other_headers)

    assert response.status_code == 403
