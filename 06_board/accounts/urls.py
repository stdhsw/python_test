"""accounts 앱의 주소 목록 (config/urls.py에서 include로 붙인다)"""

from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts.views import MeView, SignupView

urlpatterns = [
    path("users", SignupView.as_view(), name="signup"),
    path("users/me", MeView.as_view(), name="me"),
    # 로그인: {"email", "password"}를 보내면 {"access", "refresh"} 토큰을 준다
    path("auth/token", TokenObtainPairView.as_view(), name="token"),
    # 토큰 다시 받기: {"refresh"}를 보내면 새 {"access"}를 준다
    path("auth/token/refresh", TokenRefreshView.as_view(), name="token-refresh"),
]
