"""블로그 API 앱 패키지

파일 역할
- config.py    .env 설정 값 읽기
- database.py  DB 연결(engine)과 요청마다 쓰는 Session
- models.py    테이블 모델과 요청·응답 모델
- security.py  비밀번호 해시와 JWT 토큰
- deps.py      라우터가 함께 쓰는 의존성 (DB Session, 로그인한 사용자)
- routers/     기능별 API (auth, users, posts, comments)
- main.py      앱 시작점, 라우터 연결
"""
