"""댓글 API 테스트 (/posts/{post_id}/comments, /comments/{id})"""

from accounts.models import User
from posts.models import Comment


def write_comment(client, post_id, headers, content="좋은 글이네요"):
    """댓글 작성 요청을 보내고 응답을 돌려주기"""
    return client.post(f"/posts/{post_id}/comments", {"content": content}, format="json", **headers)


def test_create_comment(client, other_headers, post_id):
    """댓글을 쓰면 201 (남의 글에도 쓸 수 있음)"""
    response = write_comment(client, post_id, other_headers)

    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "좋은 글이네요"
    assert data["post_id"] == post_id


def test_create_comment_without_token(client, post_id):
    """로그인하지 않고 댓글을 쓰면 401"""
    response = client.post(f"/posts/{post_id}/comments", {"content": "댓글"}, format="json")

    assert response.status_code == 401


def test_create_comment_post_not_found(client, auth_headers):
    """없는 글에 댓글을 쓰면 404"""
    response = write_comment(client, 999, auth_headers)

    assert response.status_code == 404


def test_list_comments_oldest_first(client, auth_headers, post_id):
    """댓글 목록은 오래된 댓글이 먼저 (나누지 않고 배열로 모두 옴)"""
    write_comment(client, post_id, auth_headers, "첫 댓글")
    write_comment(client, post_id, auth_headers, "두 번째 댓글")

    response = client.get(f"/posts/{post_id}/comments")

    assert response.status_code == 200
    contents = [comment["content"] for comment in response.json()]
    assert contents == ["첫 댓글", "두 번째 댓글"]


def test_update_comment(client, auth_headers, post_id):
    """내 댓글을 수정하면 200"""
    comment_id = write_comment(client, post_id, auth_headers).json()["id"]

    response = client.patch(f"/comments/{comment_id}", {"content": "고친 댓글"}, format="json", **auth_headers)

    assert response.status_code == 200
    assert response.json()["content"] == "고친 댓글"


def test_update_comment_by_other_user(client, auth_headers, other_headers, post_id):
    """남의 댓글을 수정하면 403"""
    comment_id = write_comment(client, post_id, auth_headers).json()["id"]

    response = client.patch(f"/comments/{comment_id}", {"content": "남의 댓글"}, format="json", **other_headers)

    assert response.status_code == 403


def test_delete_comment(client, auth_headers, post_id):
    """내 댓글을 지우면 204, 목록에서 사라짐"""
    comment_id = write_comment(client, post_id, auth_headers).json()["id"]

    response = client.delete(f"/comments/{comment_id}", **auth_headers)

    assert response.status_code == 204
    assert client.get(f"/posts/{post_id}/comments").json() == []


def test_delete_post_deletes_comments(client, auth_headers, post_id):
    """글을 지우면 그 글의 댓글도 함께 지워짐 (DB의 ON DELETE CASCADE)"""
    write_comment(client, post_id, auth_headers)

    client.delete(f"/posts/{post_id}", **auth_headers)

    # API로는 지워진 글의 댓글을 볼 수 없으니 DB를 직접 확인
    assert not Comment.objects.filter(post_id=post_id).exists()


def test_delete_user_deletes_posts_and_comments(client, auth_headers, post_id):
    """사용자를 지우면 그 사용자의 글과 댓글도 함께 지워짐"""
    write_comment(client, post_id, auth_headers)

    User.objects.get(email="alice@example.com").delete()

    assert not Comment.objects.exists()
    assert client.get(f"/posts/{post_id}").status_code == 404
