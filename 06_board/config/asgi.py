"""ASGI 시작점 (비동기 서버용)

uvicorn 같은 ASGI 서버가 이 파일의 application을 불러 요청을 넘긴다.
예: uvicorn config.asgi:application
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")  # 어느 설정 파일을 쓸지

application = get_asgi_application()
