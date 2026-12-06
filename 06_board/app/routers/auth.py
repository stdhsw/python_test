"""로그인 API

POST /auth/token: 이메일과 비밀번호로 로그인하고 JWT 토큰을 받는다
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select

from app.deps import SessionDep
from app.models import Token, User
from app.security import create_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token")
def login(session: SessionDep, form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> Token:
    """이메일과 비밀번호를 확인하고 JWT 토큰 발급 (틀리면 401)"""
    # OAuth2 표준 때문에 JSON이 아닌 form 형식이고, 이메일은 username 칸에 넣는다
    user = session.exec(select(User).where(User.email == form.username)).first()

    # 이메일이 없는 경우와 비밀번호가 틀린 경우를 같은 메시지로 응답 (어느 쪽이 틀렸는지 알려주지 않음)
    if user is None or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="이메일 또는 비밀번호가 올바르지 않습니다",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return Token(access_token=create_access_token(user.id))
