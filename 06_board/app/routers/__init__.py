"""기능별 API 라우터

- auth.py      로그인 (/auth)
- users.py     회원가입, 내 정보 (/users)
- posts.py     게시글 (/posts)
- comments.py  댓글 (/posts/{post_id}/comments, /comments)

각 파일의 router를 app/main.py에서 app.include_router()로 붙인다.
"""
