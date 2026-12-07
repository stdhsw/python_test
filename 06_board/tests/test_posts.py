"""게시글 API 테스트 (/posts)"""


def write_post(client, headers, title="첫 글", content="안녕하세요"):
    """글 작성 요청을 보내고 응답을 돌려주기"""
    return client.post("/posts", {"title": title, "content": content}, format="json", **headers)


def test_create_post(client, auth_headers):
    """글을 쓰면 201, 조회수 0, 작성자는 로그인한 사용자"""
    me = client.get("/users/me", **auth_headers).json()

    response = write_post(client, auth_headers)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "첫 글"
    assert data["content"] == "안녕하세요"
    assert data["view_count"] == 0
    assert data["author_id"] == me["id"]


def test_create_post_without_token(client):
    """로그인하지 않고 글을 쓰면 401"""
    response = client.post("/posts", {"title": "첫 글", "content": "안녕하세요"}, format="json")

    assert response.status_code == 401


def test_create_post_empty_title(client, auth_headers):
    """제목이 비어 있으면 400"""
    response = write_post(client, auth_headers, title="")

    assert response.status_code == 400


def test_create_post_ignores_view_count(client, auth_headers):
    """읽기 전용 항목(view_count)을 보내도 무시됨"""
    response = client.post(
        "/posts", {"title": "첫 글", "content": "내용", "view_count": 100}, format="json", **auth_headers
    )

    assert response.json()["view_count"] == 0


def test_list_posts_newest_first(client, auth_headers):
    """글 목록은 최신 글이 먼저, 전체 개수(count)와 함께 results에 담겨 옴"""
    for title in ["1번 글", "2번 글", "3번 글"]:
        write_post(client, auth_headers, title=title)

    response = client.get("/posts")

    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 3
    titles = [post["title"] for post in data["results"]]
    assert titles == ["3번 글", "2번 글", "1번 글"]


def test_list_posts_offset_limit(client, auth_headers):
    """offset만큼 건너뛰고 limit개만 가져옴"""
    for title in ["1번 글", "2번 글", "3번 글"]:
        write_post(client, auth_headers, title=title)

    response = client.get("/posts", {"offset": 1, "limit": 1})

    titles = [post["title"] for post in response.json()["results"]]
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
    before = client.get(f"/posts/{post_id}").json()

    response = client.patch(f"/posts/{post_id}", {"title": "고친 제목"}, format="json", **auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "고친 제목"
    assert data["content"] == "안녕하세요"  # 보내지 않은 항목은 그대로
    assert data["updated_at"] > before["updated_at"]


def test_update_post_by_other_user(client, other_headers, post_id):
    """남의 글을 수정하면 403"""
    response = client.patch(f"/posts/{post_id}", {"title": "남의 글 수정"}, format="json", **other_headers)

    assert response.status_code == 403


def test_put_not_allowed(client, auth_headers, post_id):
    """PUT(전체 수정)은 막아 두었으므로 405"""
    response = client.put(f"/posts/{post_id}", {"title": "제목", "content": "내용"}, format="json", **auth_headers)

    assert response.status_code == 405


def test_delete_post(client, auth_headers, post_id):
    """글을 지우면 204, 이후 조회하면 404"""
    response = client.delete(f"/posts/{post_id}", **auth_headers)

    assert response.status_code == 204
    assert client.get(f"/posts/{post_id}").status_code == 404


def test_delete_post_by_other_user(client, other_headers, post_id):
    """남의 글을 지우면 403"""
    response = client.delete(f"/posts/{post_id}", **other_headers)

    assert response.status_code == 403
