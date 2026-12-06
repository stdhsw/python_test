"""사용자 API

POST /users     회원가입
GET  /users/me  내 정보 (로그인 필요)
"""

from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from app.deps import CurrentUser, SessionDep
from app.models import User, UserCreate, UserPublic
from app.security import hash_password

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_user(session: SessionDep, user_in: UserCreate) -> UserPublic:
    """회원가입 (이메일이나 닉네임이 이미 있으면 409)"""
    # 중복 확인 (DB의 UNIQUE 제약이 최종 방어선이고, 여기서는 알기 쉬운 메시지를 주기 위해 먼저 확인)
    if session.exec(select(User).where(User.email == user_in.email)).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="이미 가입된 이메일입니다")
    if session.exec(select(User).where(User.nickname == user_in.nickname)).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="이미 사용 중인 닉네임입니다")

    user = User(
        email=user_in.email,
        nickname=user_in.nickname,
        hashed_password=hash_password(user_in.password),  # 원래 비밀번호는 저장하지 않음
    )
    session.add(user)  # INSERT 준비
    session.commit()  # DB에 반영
    session.refresh(user)  # DB가 매긴 id 등을 다시 읽어 옴
    return user  # 반환 타입이 UserPublic이라 hashed_password는 빠진다


@router.get("/me")
def read_me(current_user: CurrentUser) -> UserPublic:
    """로그인한 내 정보 보기 (토큰이 없거나 틀리면 401)"""
    return current_user
