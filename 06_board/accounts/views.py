"""사용자 API

POST /users     회원가입
GET  /users/me  내 정보 (로그인 필요)

로그인(POST /auth/token)은 simplejwt가 제공하는 view를 accounts/urls.py에서 그대로 쓴다.
"""

from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated

from accounts.models import User
from accounts.serializers import UserSerializer


class SignupView(generics.CreateAPIView):
    """회원가입 (성공하면 201, 이메일·닉네임이 이미 있거나 값이 규칙에 맞지 않으면 400)"""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]  # 로그인하지 않아도 가입할 수 있어야 함 (기본값은 쓰기에 로그인 필요)


class MeView(generics.RetrieveAPIView):
    """로그인한 내 정보 보기 (토큰이 없거나 틀리면 401)"""

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        """보여 줄 객체: 주소의 번호 대신 토큰으로 확인한 사용자(request.user)"""
        return self.request.user
