"""비밀번호 해시와 JWT 토큰

- 비밀번호는 원래 값을 저장하지 않고 해시(argon2)만 저장한다.
- 로그인에 성공하면 JWT 토큰을 발급하고, 이후 요청은 이 토큰으로 사용자를 확인한다.
"""

from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.config import settings

password_hash = PasswordHash.recommended()  # 권장 방식(argon2)으로 해시


def hash_password(password: str) -> str:
    """비밀번호 → 해시"""
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    """입력한 비밀번호가 저장된 해시와 맞는지 확인"""
    return password_hash.verify(password, hashed)


def create_access_token(user_id: int) -> str:
    """사용자 번호를 담은 JWT 토큰 만들기"""
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),  # 토큰 주인 (문자열이어야 함)
        "iat": now,  # 발급 시각
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),  # 만료 시각
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> int | None:
    """토큰에서 사용자 번호 꺼내기 (위조·만료·형식 오류면 None)"""
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None
