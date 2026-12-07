"""posts 앱 설정"""

from django.apps import AppConfig


class PostsConfig(AppConfig):
    """posts 앱 정보 (INSTALLED_APPS의 "posts"가 이 클래스를 가리킨다)"""

    name = "posts"
