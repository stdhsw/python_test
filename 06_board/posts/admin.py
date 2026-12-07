"""관리자 화면(/admin)에 글과 댓글 목록을 보이게 등록"""

from django.contrib import admin

from posts.models import Comment, Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """관리자 화면의 글 목록 설정"""

    list_display = ["id", "title", "author", "view_count", "created_at"]  # 목록에 보일 컬럼
    search_fields = ["title", "content"]  # 검색창에서 찾을 컬럼


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """관리자 화면의 댓글 목록 설정"""

    list_display = ["id", "post", "author", "content", "created_at"]
    search_fields = ["content"]
