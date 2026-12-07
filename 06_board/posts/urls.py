"""posts 앱의 주소 목록 (config/urls.py에서 include로 붙인다)"""

from django.urls import path
from rest_framework.routers import SimpleRouter

from posts.views import CommentDetailView, PostCommentListView, PostViewSet

# Router: ViewSet 하나로 /posts, /posts/{id} 주소를 한꺼번에 만든다
# trailing_slash=False: 주소 끝에 / 를 붙이지 않음 (/posts/ 가 아니라 /posts)
router = SimpleRouter(trailing_slash=False)
router.register("posts", PostViewSet, basename="post")

urlpatterns = [
    *router.urls,
    # <int:post_id>: 주소의 숫자를 post_id라는 이름으로 view에 넘긴다 (self.kwargs["post_id"])
    path("posts/<int:post_id>/comments", PostCommentListView.as_view(), name="post-comments"),
    path("comments/<int:pk>", CommentDetailView.as_view(), name="comment-detail"),
]
