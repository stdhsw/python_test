"""전체 주소 목록 (settings.py의 ROOT_URLCONF)

요청이 오면 Django가 위에서부터 차례로 주소를 비교해서 맞는 view를 실행한다.
앱별 주소는 각 앱의 urls.py에 두고 include로 붙인다.
"""

from django.contrib import admin
from django.urls import include, path
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    """서버가 살아 있는지 확인 (GET /health)"""
    return Response({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),  # 관리자 화면
    path("health", health, name="health"),
    path("", include("accounts.urls")),  # /users, /users/me, /auth/token
    path("", include("posts.urls")),  # /posts, /comments
]
