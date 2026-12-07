"""WSGI 시작점 (운영 서버용)

gunicorn 같은 WSGI 서버가 이 파일의 application을 불러 요청을 넘긴다.
예: gunicorn config.wsgi:application
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")  # 어느 설정 파일을 쓸지

application = get_wsgi_application()
