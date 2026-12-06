# 06_board

FastAPI로 만든 블로그(게시판) API 예제입니다.
회원가입·로그인(JWT), 글, 댓글 기능이 있고 `07_todo` 실습의 참고 구조로 씁니다.

| 구분 | 사용 기술 |
|---|---|
| 웹 프레임워크 | FastAPI |
| DB | PostgreSQL (Kubernetes `todo-dev` 네임스페이스, NodePort 30432) |
| DB 위치 | 사용자 `dev_user`, DB `dev_db`(개발)·`dev_test`(테스트)의 **`board` 스키마** |
| ORM | SQLModel |
| 마이그레이션 | Alembic |
| 인증 | JWT (PyJWT), 비밀번호 해시 (pwdlib argon2) |
| 테스트 | pytest, pytest-cov |

---

## 1. 디렉토리 구조

```text
06_board/
├── app/
│   ├── main.py              # 앱 시작점, 라우터 연결
│   ├── config.py            # .env 읽기 (settings)
│   ├── database.py          # DB 연결 (engine, get_session, search_path를 board로 지정)
│   ├── models.py            # 테이블 모델 + 요청·응답 모델
│   ├── security.py          # 비밀번호 해시, JWT 발급·확인
│   ├── deps.py              # 공통 의존성 (SessionDep, CurrentUser)
│   └── routers/             # 기능별 API
│       ├── auth.py          #   로그인
│       ├── users.py         #   회원가입, 내 정보
│       ├── posts.py         #   글
│       └── comments.py      #   댓글
├── alembic/
│   ├── env.py               # Alembic 설정 (.env의 DATABASE_URL, models.py를 읽음, 스키마 자동 생성)
│   ├── script.py.mako       # 마이그레이션 파일 틀
│   └── versions/            # 마이그레이션 파일 (테이블 변경 이력)
├── tests/
│   ├── conftest.py          # 테스트 공통 준비 (테스트 DB, TestClient, 로그인 사용자)
│   ├── test_auth.py
│   ├── test_users.py
│   ├── test_posts.py
│   └── test_comments.py
├── alembic.ini              # Alembic 기본 설정
├── pyproject.toml           # 패키지 목록, pytest 설정
├── uv.lock                  # 설치된 정확한 버전
├── .env.example             # .env 예시 (실제 .env는 git에 올리지 않음)
└── schema.sql               # 테이블 설계 참고용 SQL (실행하지 않음)
```

**DB 구조**

DB 하나(`dev_db`)를 여러 프로젝트가 **스키마**로 나눠 씁니다. 스키마는 DB 안의 디렉토리 같은 공간이라, 같은 `users` 테이블도 `todo.users`와 `board.users`로 나뉘어 겹치지 않습니다.

```text
dev_user (사용자 하나, 비밀번호 하나)
├── dev_db     개발용
│   ├── board  스키마 → users, posts, comments, alembic_version   (06_board)
│   └── todo   스키마 → users, todos, alembic_version             (07_todo)
└── dev_test   테스트용 (같은 스키마 구조)
```

앱은 접속할 때 `search_path`를 `.env`의 `DB_SCHEMA`(기본 `board`)로 지정합니다 (`app/database.py`). 그래서 코드에서는 스키마 없이 `users`라고만 써도 `board.users`를 가리킵니다.

**요청 하나가 처리되는 흐름**

```text
요청 → main.py → routers/posts.py → deps.py (Session, 로그인 사용자 확인)
                                  → models.py (요청 값 검사, DB 저장)
     ← 응답 (PostPublic 모양으로 변환)
```

---

## 2. 처음 실행하기

실행 위치는 모두 `06_board`입니다.

### 2-1. DB 확인

**왜:** 개발용(`dev_db`)과 테스트용(`dev_test`) DB가 있어야 합니다. 테스트는 매번 데이터를 지우기 때문에 DB를 나눕니다.

```bash
psql -h localhost -p 30432 -U dev_user -l           # 목록에 dev_db, dev_test가 있는지 확인
```

없으면 관리자로 만듭니다 (`../pg_passwords.sh`로 관리자 비밀번호 확인).

```bash
psql -h localhost -p 30432 -U postgres -d postgres  # 관리자로 접속
```

psql 안에서:

```sql
CREATE DATABASE dev_db   OWNER dev_user;   -- 개발용
CREATE DATABASE dev_test OWNER dev_user;   -- 테스트용
\q
```

`board` 스키마는 만들지 않아도 됩니다. 2-4의 `alembic upgrade head`가 없으면 자동으로 만듭니다.

### 2-2. `.env` 만들기 (처음 한 번)

**왜:** DB 비밀번호와 JWT 키는 코드에 적지 않고 `.env`에서 읽습니다. `.env`는 `.gitignore`에 있어 git에 올라가지 않습니다.

```bash
cp .env.example .env                                # 예시를 복사
```

```bash
openssl rand -hex 32                                # JWT_SECRET_KEY로 쓸 값 만들기
```

`.env`를 에디터로 열고 `CHANGE_ME` 세 곳을 바꿉니다.

| 항목 | 넣을 값 |
|---|---|
| `DATABASE_URL`, `TEST_DATABASE_URL`의 `CHANGE_ME` | `dev_user` 비밀번호 (`../pg_passwords.sh`의 앱 사용자 비밀번호) |
| `JWT_SECRET_KEY` | 위에서 만든 64자 값 |

`DB_SCHEMA=board`는 그대로 둡니다. 07_todo에서는 `DB_SCHEMA=todo`로 씁니다.

### 2-3. 패키지 설치

```bash
uv sync                                             # pyproject.toml, uv.lock대로 .venv에 설치
```

### 2-4. 테이블 만들기

**왜:** `alembic/versions/`의 마이그레이션을 `dev_db`의 `board` 스키마에 적용합니다.

```bash
uv run alembic upgrade head                         # board 스키마가 없으면 만들고, 최신 버전까지 적용
```

```bash
psql -h localhost -p 30432 -U dev_user -d dev_db -c '\dt board.*'   # users, posts, comments, alembic_version 확인
```

`dev_test`는 테스트가 실행될 때 자동으로 적용되므로 따로 하지 않습니다.

### 2-5. 테스트

```bash
uv run pytest                                       # 전체 테스트
```

```bash
uv run pytest -v                                    # 테스트 이름까지 보기
```

```bash
uv run pytest --cov=app --cov-report=term-missing   # 커버리지와 테스트 안 된 줄 번호
```

### 2-6. 서버 실행

```bash
uv run fastapi dev app/main.py                      # 코드를 고치면 자동 재시작
```

| 주소 | 내용 |
|---|---|
| http://127.0.0.1:8000/docs | API 문서 (직접 호출 가능) |
| http://127.0.0.1:8000/health | 서버 상태 확인 |

종료는 `Ctrl + C`입니다.

---

## 3. API 목록

🔒는 로그인(토큰)이 필요한 API입니다.

| 메서드 | 주소 | 설명 | 성공 | 주요 오류 |
|---|---|---|---|---|
| POST | `/users` | 회원가입 | 201 | 409 중복, 422 형식 |
| POST | `/auth/token` | 로그인 (form 형식) | 200 | 401 |
| GET | `/users/me` | 🔒 내 정보 | 200 | 401 |
| GET | `/posts?offset=0&limit=20` | 글 목록 (최신 글 먼저) | 200 | 422 |
| POST | `/posts` | 🔒 글 작성 | 201 | 401, 422 |
| GET | `/posts/{post_id}` | 글 보기 (조회수 +1) | 200 | 404 |
| PATCH | `/posts/{post_id}` | 🔒 글 수정 (작성자만) | 200 | 401, 403, 404 |
| DELETE | `/posts/{post_id}` | 🔒 글 삭제 (댓글도 삭제) | 204 | 401, 403, 404 |
| GET | `/posts/{post_id}/comments` | 댓글 목록 (오래된 댓글 먼저) | 200 | 404 |
| POST | `/posts/{post_id}/comments` | 🔒 댓글 작성 | 201 | 401, 404 |
| PATCH | `/comments/{comment_id}` | 🔒 댓글 수정 (작성자만) | 200 | 401, 403, 404 |
| DELETE | `/comments/{comment_id}` | 🔒 댓글 삭제 (작성자만) | 204 | 401, 403, 404 |

| 상태 코드 | 뜻 |
|---|---|
| 401 | 토큰이 없거나 틀림 / 로그인 실패 |
| 403 | 로그인은 했지만 작성자가 아님 |
| 404 | 글이나 댓글이 없음 |
| 409 | 이메일이나 닉네임이 이미 있음 |
| 422 | 요청 값 형식이 틀림 (빈 제목, 이메일 형식 아님, 비밀번호 8자 미만 등) |

---

## 4. 사용 예 (curl)

서버를 켠 상태에서 다른 터미널에서 실행합니다.

```bash
# 1. 회원가입
curl -X POST http://127.0.0.1:8000/users \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "nickname": "alice", "password": "password123"}'
```

```bash
# 2. 로그인 (JSON이 아닌 form 형식, 이메일은 username에)
curl -X POST http://127.0.0.1:8000/auth/token \
  -d "username=alice@example.com" -d "password=password123"
```

응답의 `access_token` 값을 복사해 변수에 넣습니다.

```bash
TOKEN=복사한_토큰_값
```

```bash
# 3. 글 작성
curl -X POST http://127.0.0.1:8000/posts \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "첫 글", "content": "안녕하세요"}'
```

```bash
# 4. 글 목록
curl http://127.0.0.1:8000/posts
```

```bash
# 5. 1번 글에 댓글 작성
curl -X POST http://127.0.0.1:8000/posts/1/comments \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content": "좋은 글이네요"}'
```

```bash
# 6. 1번 글 제목만 수정
curl -X PATCH http://127.0.0.1:8000/posts/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "고친 제목"}'
```

**`/docs`에서 로그인하기:** 오른쪽 위 **Authorize** 버튼 → `username`에 이메일, `password`에 비밀번호 → Authorize. 이후 🔒 API를 Try it out으로 바로 호출할 수 있습니다.

---

## 5. 테이블을 바꿀 때 (Alembic)

**흐름:** `models.py` 수정 → 마이그레이션 자동 생성 → 내용 확인 → 적용

```bash
uv run alembic revision --autogenerate -m "add posts.is_pinned"   # models.py와 DB를 비교해 파일 생성
```

`alembic/versions/`에 생긴 파일을 열어 의도한 변경만 있는지 확인합니다. 자동 생성은 컬럼 이름 변경 같은 일부 변경을 "삭제 후 추가"로 만들 수 있으므로 꼭 읽어 봅니다.

```bash
uv run alembic upgrade head                         # 적용
```

| 명령 | 설명 |
|---|---|
| `uv run alembic current` | DB에 적용된 버전 |
| `uv run alembic history` | 마이그레이션 목록 |
| `uv run alembic downgrade -1` | 한 단계 되돌리기 |
| `uv run alembic downgrade base` | 모두 되돌리기 (테이블 삭제) |
| `uv run alembic check` | `models.py`와 마이그레이션이 일치하는지 확인 |
| `uv run alembic upgrade head --sql` | 실행하지 않고 SQL만 출력 |

---

## 6. 테스트 구조

| fixture (`conftest.py`) | 하는 일 |
|---|---|
| `migrate_test_db` | 테스트 시작 시 한 번, `dev_test`의 `board` 스키마에 `alembic upgrade head` |
| `session` | 테스트마다 데이터를 비우고(TRUNCATE) DB Session을 줌 |
| `client` | 앱이 `dev_db` 대신 `dev_test`를 쓰게 바꾼 TestClient |
| `make_user` | 회원가입 + 로그인 후 인증 헤더를 돌려주는 함수 |
| `auth_headers`, `other_headers` | alice, bob으로 로그인한 헤더 (권한 테스트용) |
| `post_id` | alice가 쓴 글 하나의 번호 |

테스트 함수의 인자 이름이 fixture 이름과 같으면 pytest가 자동으로 넣어 줍니다.

```python
def test_update_post_by_other_user(client, other_headers, post_id):  # bob이 alice의 글을 수정
    response = client.patch(f"/posts/{post_id}", json={"title": "남의 글 수정"}, headers=other_headers)
    assert response.status_code == 403
```

---

## 7. `07_todo`를 만들 때 참고

같은 구조로 만들고, 아래처럼 바꿔 생각하면 됩니다.

| 06_board | 07_todo |
|---|---|
| `posts` (글) | `todos` (할 일) |
| `comments` | 없음 (필요하면 나중에) |
| `routers/posts.py` | `routers/todos.py` |
| 글 목록은 누구나 봄 | 할 일 목록은 **내 것만** 봄 (`where(Todo.owner_id == current_user.id)`) |
| 남의 글 수정 → 403 | 남의 할 일 → 404 (있는지도 알려주지 않음) |
| `.env`의 `DB_SCHEMA=board` | `.env`의 `DB_SCHEMA=todo` (DB는 똑같이 `dev_db`, `dev_test`) |

**만드는 순서 (추천)**

1. `uv init`, `uv add`, `pyproject.toml`의 pytest 설정 (2-3장)
2. `config.py` (`db_schema` 포함), `database.py` (`create_db_engine`), `.env` (`DB_SCHEMA=todo`)
3. `models.py` (User, Todo)
4. `uv run alembic init alembic` → `env.py`(스키마 생성 포함), `script.py.mako` 수정 → `revision --autogenerate` → `upgrade head`
5. `security.py`, `deps.py`, `routers/auth.py`, `routers/users.py`
6. `routers/todos.py`
7. 각 단계마다 `tests/`에 테스트 먼저 작성 → 실행 (Red → Green)

`revision --autogenerate`는 **`DB_SCHEMA` 스키마만** 비교합니다. 그래서 같은 `dev_db`에 `board` 스키마가 있어도 07_todo의 마이그레이션에는 섞여 들어가지 않습니다.

---

## 8. 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| `ValidationError: database_url Field required` | `.env`가 없거나 실행 위치가 `06_board`가 아님 | `06_board`에서 실행, `.env` 확인 |
| `password authentication failed for user "dev_user"` | `.env`의 비밀번호가 틀림 | `../pg_passwords.sh`로 확인 |
| `database "dev_db" does not exist` | DB가 없음 | 2-1 실행 |
| `relation "users" does not exist` | 테이블을 안 만들었거나 `DB_SCHEMA`가 틀림 | `uv run alembic upgrade head`, `.env`의 `DB_SCHEMA` 확인 |
| psql에서 `\dt`를 했는데 테이블이 안 보임 | psql은 기본으로 `public` 스키마만 봄 | `\dt board.*` 또는 `SET search_path TO board;` |
| `relation "users" already exists` (upgrade 중) | `schema.sql` 등으로 테이블을 이미 만듦 | `DROP SCHEMA board CASCADE;` 후 다시 upgrade (board 스키마의 데이터가 모두 지워짐) |
| `NameError: name 'sqlmodel' is not defined` (마이그레이션) | 마이그레이션 파일에 `import sqlmodel` 없음 | 파일 위쪽에 `import sqlmodel` 추가 |

## 9. 도움말 (인터넷 없이)

```bash
uv run alembic --help                               # Alembic 명령 목록
```

```bash
uv run fastapi --help                               # fastapi 명령 목록
```

```bash
uv run pytest --fixtures tests                      # 사용할 수 있는 fixture 목록과 설명
```

```bash
uv run python -c "import sqlmodel; help(sqlmodel.Field)"   # Field 옵션 설명
```
