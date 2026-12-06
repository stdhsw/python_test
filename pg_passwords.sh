#!/usr/bin/env bash
# PostgreSQL 비밀번호 2개를 Kubernetes Secret에서 꺼내 base64 디코딩해서 출력한다.
#
# 사용법 (실행 위치: python_test, 저장소 맨 위)
#   ./pg_passwords.sh              # 기본 네임스페이스 todo-dev
#   ./pg_passwords.sh 다른네임스페이스
#   (다른 디렉토리에서는 ../pg_passwords.sh 처럼 경로를 맞춰 실행)
#
# ⚠️ 비밀번호가 화면에 그대로 나온다. 화면 공유 중에는 실행하지 않는다.

set -euo pipefail                      # 오류가 나면 바로 멈춤, 없는 변수 사용 금지

NAMESPACE="${1:-todo-dev}"             # 첫 번째 인자가 없으면 todo-dev
SECRET="postgres-auth"                 # 환경준비.md 1-2에서 만든 Secret

# Secret에서 키 하나를 꺼내 base64 디코딩
get_password() {
    local key="$1"
    kubectl get secret "$SECRET" -n "$NAMESPACE" \
        -o jsonpath="{.data.${key}}" | base64 -d
}

# Secret이 없으면 알기 쉬운 메시지를 내고 멈춤
if ! kubectl get secret "$SECRET" -n "$NAMESPACE" >/dev/null 2>&1; then
    echo "Secret '$SECRET'을(를) 네임스페이스 '$NAMESPACE'에서 찾을 수 없습니다." >&2
    exit 1
fi

echo "네임스페이스: $NAMESPACE / Secret: $SECRET"
echo "관리자 (postgres)   : $(get_password postgres-password)"
echo "앱 사용자 (dev_user): $(get_password password)"
