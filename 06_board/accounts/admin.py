"""관리자 화면(/admin)에 사용자 목록을 보이게 등록"""

from django.contrib import admin

from accounts.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """관리자 화면의 사용자 목록·상세 화면 설정

    비밀번호는 해시만 보이게 읽기 전용으로 둔다.
    사용자는 API(POST /users)나 manage.py createsuperuser로 만든다.
    """

    list_display = ["id", "email", "nickname", "is_staff", "date_joined"]  # 목록에 보일 컬럼
    search_fields = ["email", "nickname"]  # 검색창에서 찾을 컬럼
    fields = ["email", "nickname", "password", "is_active", "is_staff", "is_superuser", "last_login", "date_joined"]
    readonly_fields = ["password", "last_login", "date_joined"]
