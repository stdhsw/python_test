"""글·댓글 API

GET    /posts                      글 목록 (최신 글 먼저, ?offset=0&limit=20)
POST   /posts                      글 작성 (로그인 필요)
GET    /posts/{id}                 글 하나 보기 (조회수 1 증가)
PATCH  /posts/{id}                 글 수정 (작성자만)
DELETE /posts/{id}                 글 삭제 (작성자만, 댓글도 함께 삭제)
GET    /posts/{post_id}/comments   글 하나의 댓글 목록 (오래된 댓글 먼저)
POST   /posts/{post_id}/comments   댓글 작성 (로그인 필요)
GET    /comments/{id}              댓글 하나 보기
PATCH  /comments/{id}              댓글 수정 (작성자만)
DELETE /comments/{id}              댓글 삭제 (작성자만)

권한은 settings.py의 기본값(읽기는 누구나, 쓰기는 로그인 필요)에 IsAuthorOrReadOnly를 더한다.
"""

from django.db.models import F
from django.shortcuts import get_object_or_404
from rest_framework import generics, viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from posts.models import Comment, Post
from posts.permissions import IsAuthorOrReadOnly
from posts.serializers import CommentSerializer, PostSerializer


class PostViewSet(viewsets.ModelViewSet):
    """글 API 묶음 (ViewSet 하나가 목록·작성·보기·수정·삭제를 모두 처리)

    ModelViewSet이 기본으로 만들어 주는 동작
    - list: GET /posts          - create: POST /posts
    - retrieve: GET /posts/{id} - partial_update: PATCH /posts/{id}
    - destroy: DELETE /posts/{id}
    """

    queryset = Post.objects.all()  # 정렬은 모델의 Meta.ordering (최신 글 먼저)
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]  # PUT(전체 수정)은 쓰지 않음

    def perform_create(self, serializer):
        """글 저장: 요청 값 + 작성자(로그인한 사용자)"""
        serializer.save(author=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        """글 하나 보기 (볼 때마다 조회수 1 증가, 없으면 404)"""
        post = self.get_object()
        # F(): DB에서 view_count = view_count + 1 로 계산 (동시에 여러 요청이 와도 숫자가 빠지지 않음)
        # update()는 save()를 거치지 않아서 updated_at이 바뀌지 않는다
        Post.objects.filter(pk=post.pk).update(view_count=F("view_count") + 1)
        post.refresh_from_db()  # 바뀐 조회수를 다시 읽어 옴
        return Response(self.get_serializer(post).data)


class PostCommentListView(generics.ListCreateAPIView):
    """글 하나의 댓글 목록과 댓글 작성 (글이 없으면 404)"""

    serializer_class = CommentSerializer
    pagination_class = None  # 댓글은 나누지 않고 한 번에 모두 준다

    def get_post(self):
        """주소의 post_id로 글 찾기 (없으면 404)"""
        return get_object_or_404(Post, pk=self.kwargs["post_id"])

    def get_queryset(self):
        """이 글의 댓글만 (정렬은 모델의 Meta.ordering: 오래된 댓글 먼저)"""
        return Comment.objects.filter(post=self.get_post())

    def perform_create(self, serializer):
        """댓글 저장: 요청 값 + 글 + 작성자(로그인한 사용자)"""
        serializer.save(post=self.get_post(), author=self.request.user)


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """댓글 하나 보기·수정·삭제 (수정·삭제는 작성자만)"""

    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    http_method_names = ["get", "patch", "delete", "head", "options"]
