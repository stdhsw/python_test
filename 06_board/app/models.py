"""모델 정의

두 종류의 모델이 있다.
- 테이블 모델 (table=True): DB 테이블과 1:1로 대응한다. Alembic이 이걸 보고 마이그레이션을 만든다.
- 요청·응답 모델: API로 주고받는 데이터 모양. 비밀번호처럼 밖으로 내보내면 안 되는 값을 걸러낸다.
"""

from datetime import UTC, datetime

from pydantic import EmailStr
from sqlalchemy import CheckConstraint, DateTime, Identity, Text
from sqlmodel import Field, SQLModel

# 제약 조건과 인덱스 이름 규칙 (schema.sql과 같은 PostgreSQL 기본 이름 형식)
# 예: users_pkey, users_email_key, posts_author_id_fkey, posts_author_id_idx
SQLModel.metadata.naming_convention = {
    "pk": "%(table_name)s_pkey",
    "uq": "%(table_name)s_%(column_0_name)s_key",
    "fk": "%(table_name)s_%(column_0_name)s_fkey",
    "ix": "%(table_name)s_%(column_0_name)s_idx",
    "ck": "%(table_name)s_%(constraint_name)s_check",
}


def utc_now() -> datetime:
    """지금 시각 (UTC)"""
    return datetime.now(UTC)


# ===========================================================================
# users: 사용자
# ===========================================================================
class User(SQLModel, table=True):
    """users 테이블 (회원 한 명이 한 행)"""

    __tablename__ = "users"

    # GENERATED ALWAYS AS IDENTITY: DB가 번호를 자동으로 매긴다
    id: int | None = Field(default=None, primary_key=True, sa_column_args=[Identity(always=True)])
    email: str = Field(max_length=255, unique=True)  # 로그인 아이디 (중복 불가)
    nickname: str = Field(max_length=30, unique=True)  # 게시판에 보이는 이름 (중복 불가)
    hashed_password: str = Field(max_length=255)  # 해시한 비밀번호
    created_at: datetime = Field(default_factory=utc_now, sa_type=DateTime(timezone=True))


class UserCreate(SQLModel):
    """회원가입 요청"""

    email: EmailStr = Field(max_length=255)  # EmailStr: 이메일 형식이 아니면 422
    nickname: str = Field(min_length=1, max_length=30)
    password: str = Field(min_length=8, max_length=100)


class UserPublic(SQLModel):
    """사용자 응답 (hashed_password는 내보내지 않음)"""

    id: int
    email: str
    nickname: str
    created_at: datetime


class Token(SQLModel):
    """로그인 응답"""

    access_token: str
    token_type: str = "bearer"


# ===========================================================================
# posts: 게시글
# ===========================================================================
class Post(SQLModel, table=True):
    """posts 테이블 (글 하나가 한 행, 작성자는 author_id로 users와 연결)"""

    __tablename__ = "posts"
    __table_args__ = (CheckConstraint("view_count >= 0", name="view_count"),)  # 조회수는 음수 불가

    id: int | None = Field(default=None, primary_key=True, sa_column_args=[Identity(always=True)])
    title: str = Field(max_length=200)
    content: str = Field(sa_type=Text)  # 길이 제한 없는 text
    view_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=utc_now, sa_type=DateTime(timezone=True), index=True)
    updated_at: datetime = Field(default_factory=utc_now, sa_type=DateTime(timezone=True))
    # 사용자를 지우면 글도 함께 지움, 외래 키에는 인덱스를 따로 만든다
    author_id: int = Field(foreign_key="users.id", ondelete="CASCADE", index=True)


class PostCreate(SQLModel):
    """글 작성 요청"""

    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)


class PostUpdate(SQLModel):
    """글 수정 요청 (보낸 항목만 바뀜)"""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, min_length=1)


class PostPublic(SQLModel):
    """글 응답"""

    id: int
    title: str
    content: str
    view_count: int
    created_at: datetime
    updated_at: datetime
    author_id: int


# ===========================================================================
# comments: 댓글
# ===========================================================================
class Comment(SQLModel, table=True):
    """comments 테이블 (댓글 하나가 한 행, post_id로 글과, author_id로 작성자와 연결)"""

    __tablename__ = "comments"

    id: int | None = Field(default=None, primary_key=True, sa_column_args=[Identity(always=True)])
    content: str = Field(max_length=1000)
    created_at: datetime = Field(default_factory=utc_now, sa_type=DateTime(timezone=True))
    updated_at: datetime = Field(default_factory=utc_now, sa_type=DateTime(timezone=True))
    # 글을 지우면 댓글도 함께 지움
    post_id: int = Field(foreign_key="posts.id", ondelete="CASCADE", index=True)
    # 사용자를 지우면 댓글도 함께 지움
    author_id: int = Field(foreign_key="users.id", ondelete="CASCADE", index=True)


class CommentCreate(SQLModel):
    """댓글 작성 요청"""

    content: str = Field(min_length=1, max_length=1000)


class CommentUpdate(SQLModel):
    """댓글 수정 요청"""

    content: str = Field(min_length=1, max_length=1000)


class CommentPublic(SQLModel):
    """댓글 응답"""

    id: int
    content: str
    created_at: datetime
    updated_at: datetime
    post_id: int
    author_id: int
