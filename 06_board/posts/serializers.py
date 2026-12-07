"""글·댓글 Serializer (요청 JSON 검사와 응답 JSON 만들기)"""

from rest_framework import serializers

from posts.models import Comment, Post


class PostSerializer(serializers.ModelSerializer):
    """글 작성·수정 요청과 글 응답

    - 요청에 쓰는 항목: title, content (수정할 때는 보낸 항목만 바뀜)
    - 나머지(id, view_count, 시각, author_id)는 서버가 정하므로 읽기 전용
    """

    # author 객체 대신 번호만 내보낸다 (DB 컬럼 author_id를 그대로 읽음)
    author_id = serializers.ReadOnlyField()

    class Meta:
        model = Post
        fields = ["id", "title", "content", "view_count", "created_at", "updated_at", "author_id"]
        read_only_fields = ["view_count"]  # id와 auto_now 시각은 원래 읽기 전용


class CommentSerializer(serializers.ModelSerializer):
    """댓글 작성·수정 요청과 댓글 응답 (요청에 쓰는 항목은 content 하나)"""

    post_id = serializers.ReadOnlyField()
    author_id = serializers.ReadOnlyField()

    class Meta:
        model = Comment
        fields = ["id", "content", "created_at", "updated_at", "post_id", "author_id"]
