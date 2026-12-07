"""사용자 Serializer

Serializer는 FastAPI 버전의 요청·응답 모델(UserCreate, UserPublic) 역할을 한다.
- 요청 JSON → 검사(validation) → 모델 객체
- 모델 객체 → 응답 JSON
"""

from rest_framework import serializers

from accounts.models import User


class UserSerializer(serializers.ModelSerializer):
    """회원가입 요청과 사용자 응답을 함께 처리

    - 요청에 쓰는 항목: email, nickname, password
    - 응답에 나가는 항목: id, email, nickname, created_at (password는 나가지 않음)
    """

    # write_only: 요청으로만 받고 응답에는 넣지 않는다
    password = serializers.CharField(write_only=True, min_length=8, max_length=100)
    # 모델의 date_joined 컬럼을 created_at이라는 이름으로 내보낸다
    created_at = serializers.DateTimeField(source="date_joined", read_only=True)

    class Meta:
        model = User
        fields = ["id", "email", "nickname", "password", "created_at"]
        # email, nickname은 모델에 unique=True라서 중복이면 자동으로 400 오류가 난다

    def create(self, validated_data):
        """검사를 통과한 값으로 사용자 만들기 (create_user가 비밀번호를 해시해서 저장)"""
        return User.objects.create_user(**validated_data)
