"""게시글과 댓글 모델

모델 클래스 하나가 테이블 하나다.
모델을 고친 뒤 makemigrations를 실행하면 Django가 posts/migrations/에 변경 파일을 만든다.
"""

from django.conf import settings
from django.db import models


class Post(models.Model):
    """posts 테이블 (글 하나가 한 행, 작성자는 author로 users와 연결)"""

    title = models.CharField("제목", max_length=200)
    content = models.TextField("내용")  # 길이 제한 없는 text
    # PositiveIntegerField: 음수가 들어가지 않게 DB에 CHECK (view_count >= 0) 제약을 만든다
    view_count = models.PositiveIntegerField("조회수", default=0)
    created_at = models.DateTimeField("작성 시각", auto_now_add=True, db_index=True)  # 처음 저장할 때 시각
    updated_at = models.DateTimeField("수정 시각", auto_now=True)  # save()할 때마다 시각
    # DB_CASCADE: 사용자를 지우면 DB가 글도 함께 지움 (ON DELETE CASCADE)
    # 외래 키에는 Django가 인덱스를 자동으로 만든다, DB 컬럼 이름은 author_id
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.DB_CASCADE,
        related_name="posts",  # user.posts.all()로 그 사용자의 글을 가져올 수 있음
        verbose_name="작성자",
    )

    class Meta:
        db_table = "posts"
        ordering = ["-created_at", "-id"]  # 기본 정렬: 최신 글 먼저 (같은 시각이면 번호가 큰 글 먼저)

    def __str__(self):
        """관리자 화면 등에 보이는 이름"""
        return self.title


class Comment(models.Model):
    """comments 테이블 (댓글 하나가 한 행, post로 글과, author로 작성자와 연결)"""

    content = models.CharField("내용", max_length=1000)
    created_at = models.DateTimeField("작성 시각", auto_now_add=True)
    updated_at = models.DateTimeField("수정 시각", auto_now=True)
    # 글을 지우면 댓글도 함께 지움
    post = models.ForeignKey(Post, on_delete=models.DB_CASCADE, related_name="comments", verbose_name="글")
    # 사용자를 지우면 댓글도 함께 지움
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.DB_CASCADE, related_name="comments", verbose_name="작성자"
    )

    class Meta:
        db_table = "comments"
        ordering = ["created_at", "id"]  # 기본 정렬: 오래된 댓글 먼저

    def __str__(self):
        """관리자 화면 등에 보이는 이름 (앞 20자)"""
        return self.content[:20]
