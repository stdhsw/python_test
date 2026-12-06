"""Alembic 실행 설정

alembic 명령을 실행하면 이 파일이 먼저 실행된다.
- 접속 주소: app/config.py의 settings.database_url (.env의 DATABASE_URL)
- 스키마: settings.db_schema (기본 board). 없으면 만들고, 테이블과 alembic_version을 이 스키마에 둔다
- 비교 대상: app/models.py의 테이블 모델 (autogenerate가 이걸 보고 마이그레이션을 만든다)
"""

from logging.config import fileConfig

from sqlalchemy import text
from sqlmodel import SQLModel

import app.models  # noqa: F401  테이블 모델을 불러와야 SQLModel.metadata에 등록된다
from alembic import context
from app.config import settings
from app.database import create_db_engine

config = context.config

# alembic.ini의 로그 설정 적용
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# autogenerate가 비교할 테이블 정보
target_metadata = SQLModel.metadata

# 접속 주소: 테스트 코드가 attributes로 넘겨주면 그 값(테스트 DB), 아니면 .env의 DATABASE_URL
database_url = config.attributes.get("database_url", settings.database_url)


def run_migrations_offline() -> None:
    """DB에 접속하지 않고 SQL만 출력 (alembic upgrade head --sql)"""
    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """DB에 접속해서 마이그레이션 실행"""
    connectable = create_db_engine(database_url)  # search_path가 db_schema로 지정된 engine

    with connectable.connect() as connection:
        # 스키마가 없으면 만든다 (dev_db, dev_test 어느 쪽이든 처음 한 번)
        connection.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{settings.db_schema}"'))
        connection.commit()

        # search_path가 db_schema라서 테이블과 alembic_version이 모두 이 스키마에 만들어진다
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
