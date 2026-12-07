"""accounts 앱 설정

앱이 준비되면(ready) migrate 직전에 스키마를 만드는 함수를 등록한다.
"""

from django.apps import AppConfig
from django.conf import settings
from django.db import connections
from django.db.models.signals import pre_migrate


def create_db_schema(sender, using, **kwargs):
    """migrate 직전에 DB_SCHEMA 스키마가 없으면 만들기

    search_path가 board로 정해져 있어도 board 스키마가 없으면 테이블을 만들 곳이 없어 migrate가 실패한다.
    dev_db에서 처음 migrate할 때와, 테스트용 DB(test_board)를 새로 만들 때 필요하다.
    """
    with connections[using].cursor() as cursor:
        cursor.execute(f'CREATE SCHEMA IF NOT EXISTS "{settings.DB_SCHEMA}"')


class AccountsConfig(AppConfig):
    """accounts 앱 정보 (INSTALLED_APPS의 "accounts"가 이 클래스를 가리킨다)"""

    name = "accounts"

    def ready(self):
        """앱이 모두 불러와진 뒤 한 번 실행: migrate 직전(pre_migrate)에 스키마 만들기 함수를 연결"""
        pre_migrate.connect(create_db_schema, sender=self)
