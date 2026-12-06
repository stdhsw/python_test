"""설정 값 읽기

.env 파일(또는 환경 변수)에서 값을 읽어 settings 객체 하나로 모은다.
다른 파일에서는 `from app.config import settings`로 가져다 쓴다.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """앱 설정 값 모음 (값이 없거나 타입이 틀리면 앱이 시작할 때 오류가 난다)"""

    # .env 파일을 읽는다 (실행 위치 기준이므로 06_board에서 실행해야 한다)
    model_config = SettingsConfigDict(env_file=".env")

    # 변수 이름은 대소문자를 가리지 않는다 (DATABASE_URL → database_url)
    database_url: str  # 개발용 DB 접속 주소
    test_database_url: str  # 테스트용 DB 접속 주소
    db_schema: str = "board"  # 이 앱의 테이블을 둘 스키마 (dev_db 하나를 여러 프로젝트가 나눠 씀)
    jwt_secret_key: str  # 토큰 서명 키
    jwt_algorithm: str = "HS256"  # 토큰 서명 방식
    access_token_expire_minutes: int = 30  # 토큰 유효 시간(분)


settings = Settings()
