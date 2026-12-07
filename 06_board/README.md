# 06_board

Django REST Framework로 만든 블로그(게시판) API 예제입니다.
회원가입·로그인(JWT), 글, 댓글 기능이 있고 `07_todo` 실습의 참고 구조로 씁니다.

처음에는 FastAPI로 만들었다가 Django로 다시 만들었습니다. FastAPI 버전은 git 커밋 `3d5bac6`에 남아 있습니다 (10장 참고).

| 구분 | 사용 기술 |
|---|---|
| 웹 프레임워크 | Django 6.1 + Django REST Framework (DRF) |
| DB | PostgreSQL (Kubernetes `todo-dev` 네임스페이스, NodePort 30432) |
| DB 위치 | 사용자 `dev_user`, DB `dev_db`의 **`board` 스키마** (테스트는 임시 DB `test_board`) |
| ORM, 마이그레이션 | Django 내장 (`models.py`, `makemigrations`, `migrate`) |
| 인증 | JWT (djangorestframework-simplejwt), 비밀번호 해시는 Django 내장 |
| 설정 파일 읽기 | django-environ (`.env`) |
| 테스트 | pytest, pytest-django |

---

## 1. 디렉토리 구조

```text
06_board/
├── manage.py                # Django 관리 명령 실행 (migrate, runserver 등)
├── config/                  # 프로젝트 설정 (startproject로 만듦)
│   ├── settings.py          #   설정: .env 읽기, DB(search_path), 앱 목록, DRF, JWT
│   ├── urls.py              #   전체 주소 목록, /health
│   ├── wsgi.py, asgi.py     #   운영 서버 시작점
├── accounts/                # 사용자 앱 (startapp으로 만듦)
│   ├── models.py            #   User (이메일로 로그인, 닉네임)
│   ├── serializers.py       #   요청 검사와 응답 JSON
│   ├── views.py             #   회원가입, 내 정보
│   ├── urls.py              #   /users, /users/me, /auth/token
│   ├── admin.py             #   관리자 화면 등록
│   ├── apps.py              #   migrate 직전에 board 스키마 만들기
│   └── migrations/          #   테이블 변경 이력
├── posts/                   # 글·댓글 앱
│   ├── models.py            #   Post, Comment
│   ├── serializers.py
│   ├── permissions.py       #   작성자만 수정·삭제
│   ├── views.py             #   글 ViewSet, 댓글 view
│   ├── urls.py              #   /posts, /posts/{id}/comments, /comments/{id}
│   ├── admin.py
│   └── migrations/
├── tests/
│   ├── conftest.py          # 테스트 공통 준비 (APIClient, 로그인 사용자)
│   ├── test_auth.py
│   ├── test_users.py
│   ├── test_posts.py
│   └── test_comments.py
├── pyproject.toml           # 패키지 목록, pytest 설정
├── uv.lock                  # 설치된 정확한 버전
├── .env.example             # .env 예시 (실제 .env는 git에 올리지 않음)
└── schema.sql               # 테이블 설계 참고용 SQL (실행하지 않음)
```

**Django 용어**

| 용어 | 뜻 |
|---|---|
| 프로젝트 | 전체 설정 묶음 (`config/`). 하나만 있음 |
| 앱 | 기능 단위 묶음 (`accounts/`, `posts/`). 모델·view·주소를 앱마다 따로 둠 |
| 모델 (Model) | 테이블 하나를 나타내는 클래스 |
| 마이그레이션 | 모델 변경을 DB에 반영하는 파일 (`migrations/`) |
| Serializer (DRF) | 요청 JSON 검사 + 모델 → 응답 JSON 변환 |
| View / ViewSet (DRF) | 요청을 받아 처리하는 곳. ViewSet은 목록·작성·보기·수정·삭제를 한 클래스에 묶은 것 |
| Router (DRF) | ViewSet을 보고 주소(`/posts`, `/posts/{id}`)를 자동으로 만들어 줌 |
| Permission (DRF) | 요청을 허용할지 판단 (로그인 여부, 작성자 여부) |

**FastAPI 버전과 대응**

| FastAPI 버전 | Django 버전 |
|---|---|
| `app/config.py` (pydantic-settings) | `config/settings.py` (django-environ) |
| `app/database.py` (engine, Session) | `settings.py`의 `DATABASES` (연결은 Django가 관리) |
| `app/models.py`의 테이블 모델 | 각 앱의 `models.py` |
| `app/models.py`의 요청·응답 모델 | 각 앱의 `serializers.py` |
| `app/security.py` (pwdlib, PyJWT) | Django 내장 비밀번호 해시 + simplejwt |
| `app/deps.py`의 `CurrentUser` | `request.user` (settings의 인증 클래스가 채워 줌) |
| `check_author()` | `posts/permissions.py`의 `IsAuthorOrReadOnly` |
| `app/routers/*.py` | 각 앱의 `views.py` + `urls.py` |
| Alembic | `makemigrations`, `migrate` |
| `/docs` (Swagger) | 브라우저로 API 주소를 열면 DRF 화면 (4장), `/admin` 관리자 화면 |

**DB 구조**

DB 하나(`dev_db`)를 여러 프로젝트가 **스키마**로 나눠 씁니다. 스키마는 DB 안의 디렉토리 같은 공간이라, 같은 `users` 테이블도 `todo.users`와 `board.users`로 나뉘어 겹치지 않습니다.

```text
dev_user (사용자 하나, 비밀번호 하나)
├── dev_db        개발용
│   ├── board     스키마 → users, posts, comments + Django 기본 테이블 (06_board)
│   └── todo      스키마 → 07_todo의 테이블
└── test_board    테스트할 때만 Django가 잠깐 만들었다가 지우는 DB
```

- Django는 접속할 때 `search_path`를 `.env`의 `DB_SCHEMA`(기본 `board`)로 지정합니다 (`config/settings.py`의 `OPTIONS`). 그래서 Django가 만드는 테이블이 모두 `board` 스키마에 들어갑니다.
- `board` 스키마가 없으면 `migrate`할 때 `accounts/apps.py`가 먼저 만듭니다.
- Django 기본 테이블은 `django_migrations`(마이그레이션 기록), `django_session`, `django_admin_log`, `django_content_type`, `auth_*`(권한)입니다.

**요청 하나가 처리되는 흐름**

```text
요청 → config/urls.py → posts/urls.py → posts/views.py
                                          ├ 인증: JWT 토큰 확인 → request.user
                                          ├ 권한: permissions.py (로그인? 작성자?)
                                          ├ serializers.py (요청 값 검사)
                                          └ models.py (DB 저장·조회)
     ← 응답 (serializers.py가 JSON으로 변환)
```

---

## 2. 처음 실행하기

실행 위치는 모두 `06_board`입니다.

### 2-1. DB 확인

**왜:** 개발용 DB `dev_db`가 있어야 합니다. 테스트용 DB는 Django가 `test_board`라는 이름으로 직접 만들고 지우므로, `dev_user`에 DB 생성 권한(Create DB)이 있어야 합니다.

```bash
psql -h localhost -p 30432 -U dev_user -l           # 목록에 dev_db가 있는지 확인
```

```bash
psql -h localhost -p 30432 -U dev_user -d dev_db -c '\du dev_user'   # Attributes에 Create DB가 있는지 확인
```

없으면 관리자로 만듭니다 (`../pg_passwords.sh`로 관리자 비밀번호 확인).

```bash
psql -h localhost -p 30432 -U postgres -d postgres  # 관리자로 접속
```

psql 안에서:

```sql
CREATE DATABASE dev_db OWNER dev_user;   -- 개발용 DB가 없을 때
ALTER ROLE dev_user CREATEDB;            -- DB 생성 권한이 없을 때
\q
```

**FastAPI 버전의 테이블이 남아 있다면** (`alembic upgrade head`를 실행했던 경우) 이름이 겹쳐서 `migrate`가 실패합니다. 지우고 시작합니다. `board` 스키마의 데이터가 모두 지워집니다.

```bash
psql -h localhost -p 30432 -U dev_user -d dev_db -c '\dt board.*'   # alembic_version이 보이면 FastAPI 버전 테이블
```

```bash
psql -h localhost -p 30432 -U dev_user -d dev_db -c 'DROP SCHEMA board CASCADE'
```

`dev_test`의 `board` 스키마도 FastAPI 테스트용이라 더는 쓰지 않습니다. 정리하려면 같은 명령을 `-d dev_test`로 실행합니다.

### 2-2. `.env` 만들기 (처음 한 번)

**왜:** DB 비밀번호와 서명 키는 코드에 적지 않고 `.env`에서 읽습니다. `.env`는 `.gitignore`에 있어 git에 올라가지 않습니다.

```bash
cp .env.example .env                                # 예시를 복사
```

```bash
openssl rand -hex 32                                # 서명 키로 쓸 값 만들기 (두 번 실행해서 두 개)
```

`.env`를 에디터로 열고 `CHANGE_ME` 세 곳을 바꿉니다.

| 항목 | 넣을 값 |
|---|---|
| `DJANGO_SECRET_KEY` | 위에서 만든 64자 값 하나 |
| `DB_PASSWORD` | `dev_user` 비밀번호 (`../pg_passwords.sh`의 앱 사용자 비밀번호) |
| `JWT_SECRET_KEY` | 위에서 만든 다른 64자 값 |

나머지 항목의 뜻:

| 항목 | 기본값 | 뜻 |
|---|---|---|
| `DEBUG` | `true` | 오류 화면에 자세한 정보 표시 (운영에서는 `false`) |
| `DB_NAME`, `DB_USER`, `DB_HOST`, `DB_PORT` | `dev_db`, `dev_user`, `localhost`, `30432` | DB 접속 정보 |
| `DB_SCHEMA` | `board` | 테이블을 둘 스키마. 테스트 DB 이름도 `test_` + 이 값 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | access 토큰 유효 시간(분) |

비밀번호에 `!` 같은 특수 문자가 있어도 `.env`에는 따옴표 없이 그대로 적습니다.

### 2-3. 패키지 설치

```bash
uv sync                                             # pyproject.toml, uv.lock대로 .venv에 설치
```

### 2-4. 테이블 만들기

**왜:** `accounts/migrations/`, `posts/migrations/`와 Django 기본 앱의 마이그레이션을 `dev_db`의 `board` 스키마에 적용합니다.

```bash
uv run python manage.py migrate                     # board 스키마가 없으면 만들고, 모든 마이그레이션 적용
```

정상이면 `Applying accounts.0001_initial... OK` 같은 줄이 여러 개 나옵니다.

```bash
psql -h localhost -p 30432 -U dev_user -d dev_db -c '\dt board.*'   # users, posts, comments, django_* 등 12개 확인
```

### 2-5. 관리자 계정 만들기 (선택)

**왜:** `/admin` 관리자 화면에서 사용자·글·댓글을 직접 보고 고칠 수 있습니다.

```bash
uv run python manage.py createsuperuser             # 이메일, 닉네임, 비밀번호를 차례로 물어봄
```

### 2-6. 테스트

```bash
uv run pytest                                       # 전체 테스트 (test_board DB를 만들고, 끝나면 지움)
```

```bash
uv run pytest -v                                    # 테스트 이름까지 보기
```

```bash
uv run pytest --reuse-db                            # 테스트 DB를 지우지 않고 다음에 다시 씀 (조금 빨라짐)
```

`--reuse-db`로 남긴 DB는 모델을 바꾼 뒤 `uv run pytest --create-db`로 한 번 새로 만듭니다.

### 2-7. 서버 실행

```bash
uv run python manage.py runserver                   # 코드를 고치면 자동 재시작
```

| 주소 | 내용 |
|---|---|
| http://127.0.0.1:8000/posts | 글 목록 (브라우저로 열면 DRF 화면) |
| http://127.0.0.1:8000/admin/ | 관리자 화면 (2-5에서 만든 계정으로 로그인) |
| http://127.0.0.1:8000/health | 서버 상태 확인 |

종료는 `Ctrl + C`입니다.

---

## 3. API 목록

🔒는 로그인(토큰)이 필요한 API입니다.

| 메서드 | 주소 | 설명 | 성공 | 주요 오류 |
|---|---|---|---|---|
| POST | `/users` | 회원가입 | 201 | 400 |
| POST | `/auth/token` | 로그인 → `access`, `refresh` 토큰 | 200 | 401 |
| POST | `/auth/token/refresh` | `refresh`로 새 `access` 받기 | 200 | 401 |
| GET | `/users/me` | 🔒 내 정보 | 200 | 401 |
| GET | `/posts?offset=0&limit=20` | 글 목록 (최신 글 먼저) | 200 | |
| POST | `/posts` | 🔒 글 작성 | 201 | 400, 401 |
| GET | `/posts/{id}` | 글 보기 (조회수 +1) | 200 | 404 |
| PATCH | `/posts/{id}` | 🔒 글 수정 (작성자만) | 200 | 400, 401, 403, 404 |
| DELETE | `/posts/{id}` | 🔒 글 삭제 (댓글도 삭제) | 204 | 401, 403, 404 |
| GET | `/posts/{post_id}/comments` | 댓글 목록 (오래된 댓글 먼저) | 200 | 404 |
| POST | `/posts/{post_id}/comments` | 🔒 댓글 작성 | 201 | 400, 401, 404 |
| GET | `/comments/{id}` | 댓글 보기 | 200 | 404 |
| PATCH | `/comments/{id}` | 🔒 댓글 수정 (작성자만) | 200 | 400, 401, 403, 404 |
| DELETE | `/comments/{id}` | 🔒 댓글 삭제 (작성자만) | 204 | 401, 403, 404 |

| 상태 코드 | 뜻 |
|---|---|
| 400 | 요청 값이 틀림 (빈 제목, 이메일 형식 아님, 비밀번호 8자 미만, 이메일·닉네임 중복 등). 응답에 항목별 오류 메시지가 있음 |
| 401 | 토큰이 없거나 틀림 / 로그인 실패 |
| 403 | 로그인은 했지만 작성자가 아님 |
| 404 | 글이나 댓글이 없음 |
| 405 | 지원하지 않는 메서드 (예: PUT) |

**FastAPI 버전과 달라진 점**

| 항목 | FastAPI 버전 | Django 버전 |
|---|---|---|
| 로그인 요청 | form 형식, 이메일은 `username`에 | JSON `{"email", "password"}` |
| 로그인 응답 | `access_token`, `token_type` | `access`, `refresh` |
| 값 오류, 중복 | 422, 409 | 모두 400 (DRF 기본) |
| 글 목록 응답 | 배열 `[...]` | `{"count", "next", "previous", "results": [...]}` |
| 사용자 응답의 `id` | 정수 (integer) | 정수 (bigint) |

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
# 2. 로그인
curl -X POST http://127.0.0.1:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "password": "password123"}'
```

응답의 `access` 값을 복사해 변수에 넣습니다.

```bash
TOKEN=복사한_access_값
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

**브라우저로 보기 (DRF 화면):** http://127.0.0.1:8000/posts 처럼 API 주소를 브라우저로 열면 DRF가 응답을 보기 좋은 화면으로 보여 줍니다. GET 요청은 바로 볼 수 있습니다. 토큰이 필요한 요청은 이 화면에서 보낼 수 없으니 curl을 씁니다.

---

## 5. 테이블을 바꿀 때 (마이그레이션)

**흐름:** `models.py` 수정 → 마이그레이션 파일 만들기 → 내용 확인 → 적용

```bash
uv run python manage.py makemigrations              # 모델과 기존 마이그레이션을 비교해 새 파일 생성
```

각 앱의 `migrations/`에 생긴 파일(예: `posts/migrations/0002_post_is_pinned.py`)을 열어 의도한 변경만 있는지 확인합니다.

```bash
uv run python manage.py sqlmigrate posts 0002       # 실제로 실행될 SQL 보기 (실행하지 않음)
```

```bash
uv run python manage.py migrate                     # 적용
```

| 명령 | 설명 |
|---|---|
| `uv run python manage.py showmigrations` | 마이그레이션 목록과 적용 여부 (`[X]` 적용됨) |
| `uv run python manage.py makemigrations --check` | 모델이 바뀌었는데 마이그레이션을 안 만들었으면 오류 |
| `uv run python manage.py migrate posts 0001` | posts 앱을 0001까지 되돌리기 |
| `uv run python manage.py migrate posts zero` | posts 앱의 마이그레이션을 모두 되돌리기 (테이블 삭제) |
| `uv run python manage.py sqlmigrate posts 0001` | 마이그레이션의 SQL 보기 |

Alembic과 다른 점: Alembic은 모델과 **DB**를 비교했지만, Django는 모델과 **기존 마이그레이션 파일**을 비교합니다. 그래서 `makemigrations`는 DB에 접속하지 않아도 됩니다.

---

## 6. 테스트 구조

| fixture (`conftest.py`) | 하는 일 |
|---|---|
| `enable_db` | 모든 테스트에서 DB를 쓸 수 있게 함 (테스트마다 트랜잭션을 열고 끝나면 되돌림) |
| `client` | DRF의 `APIClient` (서버를 띄우지 않고 Django에 바로 요청) |
| `make_user` | 회원가입 + 로그인 후 인증 헤더를 돌려주는 함수 |
| `auth_headers`, `other_headers` | alice, bob으로 로그인한 헤더 (권한 테스트용) |
| `post_id` | alice가 쓴 글 하나의 번호 |

pytest-django가 하는 일:

1. 테스트 시작 시 `test_board` DB를 만들고 `migrate` (스키마도 이때 만들어짐)
2. 테스트마다 트랜잭션 안에서 실행하고 끝나면 되돌림 (데이터가 남지 않음, id 번호는 되돌아가지 않음)
3. 모든 테스트가 끝나면 `test_board` DB 삭제

`APIClient`는 헤더를 `HTTP_AUTHORIZATION="Bearer ..."`처럼 Django 방식 이름으로 받습니다.

```python
def test_update_post_by_other_user(client, other_headers, post_id):  # bob이 alice의 글을 수정
    response = client.patch(f"/posts/{post_id}", {"title": "남의 글 수정"}, format="json", **other_headers)
    assert response.status_code == 403
```

---

## 7. `07_todo`를 만들 때 참고

같은 구조로 만들고, 아래처럼 바꿔 생각하면 됩니다.

| 06_board | 07_todo |
|---|---|
| `posts` 앱 (Post, Comment) | `todos` 앱 (Todo) |
| `PostViewSet` | `TodoViewSet` |
| 글 목록은 누구나 봄 | 할 일 목록은 **내 것만** 봄 (`get_queryset()`에서 `Todo.objects.filter(owner=self.request.user)`) |
| 남의 글 수정 → 403 | 남의 할 일 → 404 (`get_queryset()`에서 걸러지므로 있는지도 알려주지 않음) |
| 기본 권한 `IsAuthenticatedOrReadOnly` | 모든 요청에 로그인 필요 `IsAuthenticated` |
| `.env`의 `DB_SCHEMA=board` | `.env`의 `DB_SCHEMA=todo` (DB는 똑같이 `dev_db`, 테스트 DB는 `test_todo`) |

**만드는 순서 (추천)**

1. `uv init`, `uv add django djangorestframework djangorestframework-simplejwt django-environ "psycopg[binary]"`, `uv add --dev pytest pytest-django`
2. `uv run django-admin startproject config .` → `settings.py` 수정 (`.env`, `DATABASES`, `AUTH_USER_MODEL`, DRF, JWT)
3. `uv run python manage.py startapp accounts` → User 모델, `apps.py`(스키마 만들기)
4. **첫 `migrate` 전에** User 모델과 `AUTH_USER_MODEL`을 정합니다 (나중에 바꾸기 매우 어려움)
5. `uv run python manage.py startapp todos` → Todo 모델 → `makemigrations` → `migrate`
6. serializers → views → urls (accounts, todos)
7. 각 단계마다 `tests/`에 테스트 먼저 작성 → 실행 (Red → Green)

---

## 8. 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| `ImproperlyConfigured: Set the DJANGO_SECRET_KEY environment variable` | `.env`가 없거나 항목이 빠짐 | `.env` 확인 (2-2) |
| `password authentication failed for user "dev_user"` | `.env`의 `DB_PASSWORD`가 틀림 | `../pg_passwords.sh`로 확인 |
| `database "dev_db" does not exist` | DB가 없음 | 2-1 실행 |
| `relation "users" does not exist` | `migrate`를 안 했거나 `DB_SCHEMA`가 틀림 | `uv run python manage.py migrate`, `.env`의 `DB_SCHEMA` 확인 |
| `relation "users" already exists` (migrate 중) | FastAPI 버전이나 `schema.sql`로 만든 테이블이 남아 있음 | 2-1의 `DROP SCHEMA board CASCADE` 후 다시 migrate |
| `permission denied to create database` (pytest) | `dev_user`에 DB 생성 권한이 없음 | 2-1의 `ALTER ROLE dev_user CREATEDB` |
| `database "test_board" already exists` (pytest) | 이전 테스트가 중간에 멈춰 DB가 남음 | 그대로 다시 실행하면 지우고 새로 만듦. 안 되면 `uv run pytest --create-db` |
| psql에서 `\dt`를 했는데 테이블이 안 보임 | psql은 기본으로 `public` 스키마만 봄 | `\dt board.*` 또는 `SET search_path TO board;` |
| `You have N unapplied migration(s)` (runserver) | 마이그레이션을 아직 적용하지 않음 | `uv run python manage.py migrate` |
| 주소 끝에 `/`를 붙였더니 404 | 이 프로젝트의 주소는 끝에 `/`가 없음 (`/admin/`만 예외) | `/posts/1/` 대신 `/posts/1` |

---

## 9. 도움말 (인터넷 없이)

```bash
uv run python manage.py help                        # manage.py 명령 목록
```

```bash
uv run python manage.py help migrate                # 명령 하나의 옵션 설명
```

```bash
uv run python manage.py shell                       # 모델을 직접 다뤄 보는 Python 셸 (예: Post.objects.all())
```

```bash
uv run python manage.py dbshell                     # settings의 DB로 psql 접속
```

```bash
uv run pytest --fixtures tests                      # 사용할 수 있는 fixture 목록과 설명
```

```bash
uv run python -c "import rest_framework.viewsets as v; help(v.ModelViewSet)"   # ModelViewSet 설명
```

---

## 10. FastAPI 버전 보기

FastAPI로 만든 버전은 커밋 `3d5bac6`에 있습니다. 실행 위치는 `python_test`입니다.

```bash
git show 3d5bac6 --stat -- 06_board                 # 그 커밋의 06_board 파일 목록
```

```bash
git show 3d5bac6:06_board/app/routers/posts.py      # 파일 하나 내용 보기
```

```bash
git worktree add ../board_fastapi 3d5bac6           # 다른 디렉토리에 그 시점 전체를 꺼내 보기 (현재 작업에 영향 없음)
```

다 본 뒤 `git worktree remove ../board_fastapi`로 지웁니다.
