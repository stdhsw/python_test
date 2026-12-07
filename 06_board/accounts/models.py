"""사용자 모델

Django 기본 User는 username으로 로그인한다.
이 프로젝트는 이메일로 로그인하고 닉네임을 따로 두기 위해 User를 직접 정의한다.
(settings.py의 AUTH_USER_MODEL = "accounts.User")
"""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """User.objects: 사용자를 만드는 방법을 정한다 (username 대신 email을 받음)"""

    use_in_migrations = True

    def create_user(self, email, nickname, password=None, **extra_fields):
        """일반 사용자 만들기 (비밀번호는 해시해서 저장)"""
        if not email:
            raise ValueError("이메일은 꼭 있어야 합니다")
        user = self.model(email=self.normalize_email(email), nickname=nickname, **extra_fields)
        user.set_password(password)  # 원래 비밀번호는 저장하지 않고 해시만 저장
        user.save(using=self._db)
        return user

    def create_superuser(self, email, nickname, password=None, **extra_fields):
        """관리자 만들기 (manage.py createsuperuser가 호출)"""
        extra_fields.setdefault("is_staff", True)  # 관리자 화면 접속 가능
        extra_fields.setdefault("is_superuser", True)  # 모든 권한
        return self.create_user(email, nickname, password, **extra_fields)


class User(AbstractUser):
    """users 테이블 (회원 한 명이 한 행)

    AbstractUser에서 물려받는 컬럼: password(해시), last_login, is_superuser, is_staff, is_active, date_joined(가입 시각)
    """

    # AbstractUser에 있는 컬럼 중 쓰지 않는 것은 None으로 지운다
    username = None
    first_name = None
    last_name = None

    email = models.EmailField("이메일", max_length=255, unique=True)  # 로그인 아이디 (중복 불가)
    nickname = models.CharField("닉네임", max_length=30, unique=True)  # 게시판에 보이는 이름 (중복 불가)

    USERNAME_FIELD = "email"  # 로그인할 때 쓰는 컬럼
    REQUIRED_FIELDS = ["nickname"]  # createsuperuser가 이메일·비밀번호 외에 더 묻는 항목

    objects = UserManager()

    class Meta:
        db_table = "users"  # 테이블 이름 (지정하지 않으면 accounts_user)

    def __str__(self):
        """관리자 화면 등에 보이는 이름"""
        return self.nickname
