"""댓글 API

GET    /posts/{post_id}/comments   글 하나의 댓글 목록 (오래된 댓글 먼저)
POST   /posts/{post_id}/comments   댓글 작성 (로그인 필요)
PATCH  /comments/{comment_id}      댓글 수정 (작성자만)
DELETE /comments/{comment_id}      댓글 삭제 (작성자만)
"""

from fastapi import APIRouter, HTTPException, status
from sqlmodel import Session, select

from app.deps import CurrentUser, SessionDep
from app.models import Comment, CommentCreate, CommentPublic, CommentUpdate, User, utc_now
from app.routers.posts import get_post_or_404

# 주소가 /posts/... 와 /comments/... 두 가지라 prefix를 쓰지 않는다
router = APIRouter(tags=["comments"])


def get_comment_or_404(session: Session, comment_id: int) -> Comment:
    """댓글을 찾고, 없으면 404"""
    comment = session.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="댓글을 찾을 수 없습니다")
    return comment


def check_author(comment: Comment, user: User) -> None:
    """작성자가 아니면 403"""
    if comment.author_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="작성자만 할 수 있습니다")


@router.get("/posts/{post_id}/comments")
def list_comments(session: SessionDep, post_id: int) -> list[CommentPublic]:
    """글 하나의 댓글 목록 (오래된 댓글 먼저, 글이 없으면 404)"""
    get_post_or_404(session, post_id)  # 없는 글이면 404
    statement = select(Comment).where(Comment.post_id == post_id).order_by(Comment.created_at, Comment.id)
    return session.exec(statement).all()


@router.post("/posts/{post_id}/comments", status_code=status.HTTP_201_CREATED)
def create_comment(
    session: SessionDep, current_user: CurrentUser, post_id: int, comment_in: CommentCreate
) -> CommentPublic:
    """댓글 작성 (작성자는 로그인한 사용자, 글이 없으면 404)"""
    get_post_or_404(session, post_id)
    comment =Comment.model_validate(comment_in, update={"post_id": post_id, "author_id": current_user.id})
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return comment


@router.patch("/comments/{comment_id}")
def update_comment(
    session: SessionDep, current_user: CurrentUser, comment_id: int, comment_in: CommentUpdate
) -> CommentPublic:
    """댓글 수정 (작성자가 아니면 403)"""
    comment = get_comment_or_404(session, comment_id)
    check_author(comment, current_user)
    comment.content = comment_in.content
    comment.updated_at = utc_now()
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return comment


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(session: SessionDep, current_user: CurrentUser, comment_id: int) -> None:
    """댓글 삭제 (작성자가 아니면 403)"""
    comment = get_comment_or_404(session, comment_id)
    check_author(comment, current_user)
    session.delete(comment)
    session.commit()
