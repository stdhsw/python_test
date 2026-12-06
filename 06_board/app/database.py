"""DB 연결

engine: DB와의 연결을 관리하는 객체 (앱 전체에서 하나)
get_session: 요청 하나마다 Session을 열고, 요청이 끝나면 닫는다

dev_db 하나를 여러 프로젝트가 스키마로 나눠 쓴다 (todo 스키마, board 스키마).
접속할 때 search_path를 settings.db_schema로 정해 두면,
코드에서 `users`라고만 써도 `board.users`를 가리킨다.
"""

from collections.abc import Iterator

from sqlalchemy import Engine
from sqlmodel import Session, create_engine

from app.config import settings


def create_db_engine(url: str) -> Engine:
    """search_path를 이 앱의 스키마로 지정한 engine 만들기 (앱, 테스트, Alembic이 함께 씀)"""
    # options: 접속할 때 PostgreSQL 설정을 함께 보냄 (SET search_path TO board 와 같은 효과)
    return create_engine(url, connect_args={"options": f"-c search_path={settings.db_schema}"})


engine = create_db_engine(settings.database_url)


def get_session() -> Iterator[Session]:
    """요청 하나에 쓸 DB Session을 주고, 응답이 끝나면 닫기 (FastAPI 의존성으로 사용)"""
    # with 블록이 끝나면 Session이 자동으로 닫힌다
    with Session(engine) as session:
        yield session  # 이 값을 라우터 함수에 넘겨주고, 응답이 끝나면 다음 줄로 돌아온다
