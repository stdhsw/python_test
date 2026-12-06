"""게시글 API

GET    /posts             글 목록 (최신 글 먼저)
POST   /posts             글 작성 (로그인 필요)
GET    /posts/{post_id}   글 하나 보기 (조회수 1 증가)
PATCH  /posts/{post_id}   글 수정 (작성자만)
DELETE /posts/{post_id}   글 삭제 (작성자만, 댓글도 함께 삭제)
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlmodel import Session, select

from app.deps import CurrentUser, SessionDep
from app.models import Post, PostCreate, PostPublic, PostUpdate, User, utc_now

router = APIRouter(prefix="/posts", tags=["posts"])


def get_post_or_404(session: Session, post_id: int) -> Post:
    """글을 찾고, 없으면 404"""
    post = session.get(Post, post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="글을 찾을 수 없습니다")
    return post


def check_author(post: Post, user: User) -> None:
    """작성자가 아니면 403"""
    if post.author_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="작성자만 할 수 있습니다")


@router.get("")
def list_posts(
    session: SessionDep,
    offset: Annotated[int, Query(ge=0)] = 0,  # 건너뛸 개수
    limit: Annotated[int, Query(ge=1, le=100)] = 20,  # 가져올 개수 (최대 100)
) -> list[PostPublic]:
    """글 목록 (최신 글 먼저, offset·limit으로 페이지 나누기)"""
    statement = (
        select(Post)
        .order_by(Post.created_at.desc(), Post.id.desc())  # 최신 글 먼저 (같은 시각이면 번호가 큰 글 먼저)
        .offset(offset)
        .limit(limit)
    )
    return session.exec(statement).all()


@router.post("", status_code=status.HTTP_201_CREATED)
def create_post(session: SessionDep, current_user: CurrentUser, post_in: PostCreate) -> PostPublic:
    """글 작성 (작성자는 로그인한 사용자)"""
    # 요청 값 + 작성자 번호로 테이블 모델을 만든다
    post = Post.model_validate(post_in, update={"author_id": current_user.id})
    session.add(post)
    session.commit()
    session.refresh(post)
    return post


@router.get("/{post_id}")
def read_post(session: SessionDep, post_id: int) -> PostPublic:
    """글 하나 보기 (볼 때마다 조회수 1 증가, 없으면 404)"""
    post = get_post_or_404(session, post_id)
    post.view_count += 1  # 조회수 증가
    session.add(post)
    session.commit()
    session.refresh(post)
    return post


@router.patch("/{post_id}")
def update_post(session: SessionDep, current_user: CurrentUser, post_id: int, post_in: PostUpdate) -> PostPublic:
    """글 수정 (보낸 항목만 바뀜, 작성자가 아니면 403)"""
    post = get_post_or_404(session, post_id)
    check_author(post, current_user)

    # exclude_unset: 요청에 보낸 항목만, exclude_none: null로 보낸 항목은 무시
    changes = post_in.model_dump(exclude_unset=True, exclude_none=True)
    post.sqlmodel_update(changes)
    post.updated_at = utc_now()
    session.add(post)
    session.commit()
    session.refresh(post)
    return post


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(session: SessionDep, current_user: CurrentUser, post_id: int) -> None:
    """글 삭제 (댓글도 함께 삭제, 작성자가 아니면 403)"""
    post = get_post_or_404(session, post_id)
    check_author(post, current_user)
    session.delete(post)  # 댓글은 DB의 ON DELETE CASCADE로 함께 지워진다
    session.commit()
