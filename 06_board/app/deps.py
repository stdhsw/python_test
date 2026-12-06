"""라우터에서 함께 쓰는 의존성 (Depends)

SessionDep: 요청마다 DB Session을 받는다
CurrentUser: Authorization 헤더의 토큰으로 로그인한 사용자를 받는다 (없거나 틀리면 401)
"""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from app.database import get_session
from app.models import User
from app.security import decode_access_token

SessionDep = Annotated[Session, Depends(get_session)]

# Authorization: Bearer <토큰> 헤더에서 토큰을 꺼낸다
# tokenUrl은 /docs의 Authorize 버튼이 로그인할 주소
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def get_current_user(session: SessionDep, token: Annotated[str, Depends(oauth2_scheme)]) -> User:
    """토큰을 풀어 로그인한 사용자를 DB에서 찾기 (토큰이 틀리거나 사용자가 없으면 401)"""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="인증 정보가 올바르지 않습니다",
        headers={"WWW-Authenticate": "Bearer"},
    )
    user_id = decode_access_token(token)
    if user_id is None:
        raise unauthorized
    user = session.get(User, user_id)
    if user is None:  # 토큰은 맞지만 사용자가 지워진 경우
        raise unauthorized
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
