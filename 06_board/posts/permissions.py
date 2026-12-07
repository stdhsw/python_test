"""글·댓글 권한

DRF의 권한 클래스는 요청을 처리하기 전에 "해도 되는지"를 True/False로 답한다.
False면 로그인하지 않은 경우 401, 로그인했으면 403을 응답한다.
"""

from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAuthorOrReadOnly(BasePermission):
    """읽기는 누구나, 수정·삭제는 작성자만 (FastAPI 버전의 check_author 역할)"""

    message = "작성자만 할 수 있습니다"  # 403일 때 detail에 들어갈 메시지

    def has_object_permission(self, request, view, obj):
        """글이나 댓글 하나(obj)에 대해 이 요청을 허용할지 판단"""
        if request.method in SAFE_METHODS:  # GET, HEAD, OPTIONS
            return True
        return obj.author_id == request.user.id
