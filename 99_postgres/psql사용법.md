# psql 사용법

PostgreSQL 터미널 클라이언트 `psql`에서 자주 쓰는 명령을 정리한 문서입니다.
SQL 문법(INSERT, SELECT, JOIN 등)은 `05_fastapi/PostgreSQL기본쿼리.md`를 봅니다.

**이 문서에서 쓰는 접속 정보**

| 항목 | 값 |
|---|---|
| 주소 | `localhost` |
| 포트 | `30432` (Kubernetes NodePort) |
| 관리자 | `postgres` |
| 앱 사용자 | `dev_user` |
| DB | `dev_db` (개발), `dev_test` (테스트) |
| 비밀번호 확인 | 저장소 맨 위의 `pg_passwords.sh` |

---

## 1. 접속하기

```bash
psql -h localhost -p 30432 -U dev_user -d dev_db      # 접속 (비밀번호 입력)
```

| 옵션 | 뜻 |
|---|---|
| `-h` | 서버 주소 (host) |
| `-p` | 포트 (port) |
| `-U` | 사용자 (user) |
| `-d` | DB 이름 (database) |

```bash
psql -h localhost -p 30432 -U postgres -l             # DB 목록만 보고 끝냄
```

```bash
psql -h localhost -p 30432 -U dev_user -d dev_db -c "SELECT now();"   # SQL 하나 실행하고 끝냄
```

```bash
psql -h localhost -p 30432 -U dev_user -d dev_db -f schema.sql        # SQL 파일 실행하고 끝냄
```

접속하면 프롬프트가 `dev_db=>` (일반 사용자) 또는 `postgres=#` (관리자)로 바뀝니다.

### 1-1. 비밀번호 입력 줄이기 (개인 개발 환경에서만)

**방법 1: 환경 변수** (지금 터미널 창에서만 유지)

```bash
export PGPASSWORD='비밀번호'                           # 작은따옴표로 감쌈 (! 같은 특수 문자 때문)
```

**방법 2: `~/.pgpass` 파일** (계속 유지)

```text
localhost:30432:*:dev_user:비밀번호
localhost:30432:*:postgres:관리자비밀번호
```

형식은 `주소:포트:DB:사용자:비밀번호`이고, `*`는 "모든 DB"입니다.

```bash
chmod 600 ~/.pgpass                                   # 본인만 읽을 수 있게 (안 하면 무시됨)
```

### 1-2. 매번 옵션 입력 줄이기

```bash
export PGHOST=localhost PGPORT=30432 PGUSER=dev_user PGDATABASE=dev_db
psql                                                  # 옵션 없이 접속
```

---

## 2. 도움말 (인터넷 없이)

| 명령 | 내용 |
|---|---|
| `\?` | psql 메타 명령(`\`로 시작하는 명령) 전체 목록 |
| `\h` | SQL 명령 목록 |
| `\h CREATE TABLE` | 특정 SQL 문법 |
| `\h ALTER` | `ALTER`로 시작하는 명령들 |
| `psql --help` | 터미널에서 psql 옵션 목록 |

목록이 길어 화면이 넘어가면 `Space`로 다음 장, `q`로 빠져나옵니다.

---

## 3. 목록 보기

`\`로 시작하는 명령은 psql 전용 명령(메타 명령)이라 끝에 `;`가 필요 없습니다.

| 명령 | 보여 주는 것 |
|---|---|
| `\l` | DB 목록 |
| `\l+` | DB 목록 + 크기 |
| `\du` | 사용자(역할) 목록 |
| `\dn` | 스키마 목록 |
| `\dt` | 테이블 목록 |
| `\dt board.*` | `board` 스키마의 테이블 |
| `\dt *.*` | 모든 스키마의 테이블 (시스템 테이블 포함) |
| `\di` | 인덱스 목록 |
| `\ds` | 시퀀스 목록 |
| `\dv` | 뷰 목록 |
| `\df` | 함수 목록 |
| `\dp` | 테이블 권한 |

**`+` 붙이기:** 대부분의 명령에 `+`를 붙이면 크기, 설명 같은 정보가 더 나옵니다. 예: `\dt+`

**패턴:** 이름에 `*`를 쓸 수 있습니다. 예: `\dt user*`, `\l dev*`

---

## 4. 테이블 구조 보기

```sql
\d                -- 테이블, 뷰, 시퀀스 전체 목록
\d users          -- users 테이블의 컬럼, 인덱스, 제약 조건, 외래 키
\d+ users         -- 위 내용 + 컬럼 설명(COMMENT), 저장 방식, 크기
\d board.users    -- 스키마를 지정해서 보기
\d users_pkey     -- 인덱스 구조
```

`\d users` 결과에서 보는 곳:

| 구역 | 내용 |
|---|---|
| `Column`, `Type`, `Nullable`, `Default` | 컬럼 이름, 타입, NOT NULL 여부, 기본값 |
| `Indexes:` | 기본 키, UNIQUE, 일반 인덱스 |
| `Check constraints:` | CHECK 제약 |
| `Foreign-key constraints:` | 이 테이블이 참조하는 외래 키 |
| `Referenced by:` | 이 테이블을 참조하는 다른 테이블 |

---

## 5. 접속 이동과 정보

| 명령 | 내용 |
|---|---|
| `\c dev_test` | 다른 DB로 옮겨 접속 |
| `\c dev_db postgres` | DB와 사용자를 바꿔 접속 |
| `\conninfo` | 지금 접속 정보 (DB, 사용자, 주소, 포트) |
| `\q` | 종료 (`Ctrl + D`도 가능) |

```sql
SELECT current_user, current_database();   -- 지금 사용자와 DB
SHOW search_path;                          -- 스키마를 생략했을 때 찾는 순서
SELECT version();                          -- PostgreSQL 버전
```

---

## 6. 결과 보기 좋게 하기

| 명령 | 내용 |
|---|---|
| `\x` | 세로 출력 켜기/끄기 (컬럼이 많아 줄이 넘칠 때) |
| `\x auto` | 화면보다 넓을 때만 세로 출력 |
| `\pset null '(null)'` | NULL을 `(null)`로 표시 (빈 문자열과 구분) |
| `\timing` | 쿼리 실행 시간 표시 켜기/끄기 |
| `\pset pager off` | 결과가 길어도 페이지 넘김 없이 한 번에 출력 |

```sql
\x auto
\pset null '(null)'
\timing
```

매번 켜기 귀찮으면 `~/.psqlrc` 파일에 적어 두면 접속할 때마다 적용됩니다.

```text
\x auto
\pset null '(null)'
\timing
```

---

## 7. 입력과 편집

| 명령 / 키 | 내용 |
|---|---|
| `↑` `↓` | 이전 명령 불러오기 |
| `Tab` | 테이블·컬럼 이름 자동 완성 |
| `\e` | 마지막 쿼리를 에디터로 열어 고친 뒤 실행 |
| `\p` | 지금 입력 중인 쿼리 보기 |
| `\r` | 입력 중인 쿼리 지우기 |
| `\g` | 마지막 쿼리 다시 실행 |
| `\s` | 명령 기록 보기 |
| `Ctrl + C` | 실행 중인 쿼리 취소, 입력 중인 줄 지우기 |

**`;`를 안 쓰면 실행되지 않습니다.** 프롬프트가 `dev_db=>`에서 `dev_db->`로 바뀌면 아직 쿼리가 끝나지 않은 상태입니다. `;`를 입력하거나 `\r`로 지웁니다.

`\e`의 에디터는 환경 변수로 정합니다.

```bash
export EDITOR=vim                                     # 또는 nano, "code --wait"
```

---

## 8. 파일 실행과 저장

| 명령 | 내용 |
|---|---|
| `\i schema.sql` | SQL 파일 실행 (psql을 실행한 위치 기준 경로) |
| `\o result.txt` | 이후 결과를 파일로 저장 |
| `\o` | 다시 화면으로 출력 |
| `\! ls` | psql을 끄지 않고 셸 명령 실행 |

### 8-1. CSV 내보내기·가져오기

```sql
\copy users TO 'users.csv' WITH (FORMAT csv, HEADER)                            -- 내보내기
\copy (SELECT id, email FROM users) TO 'emails.csv' WITH (FORMAT csv, HEADER)   -- 쿼리 결과 내보내기
\copy users (email, nickname, hashed_password) FROM 'users.csv' WITH (FORMAT csv, HEADER)  -- 가져오기
```

`\copy`는 **내 컴퓨터**의 파일을 씁니다. `\` 없는 `COPY`는 DB 서버(Pod 안)의 파일을 쓰므로 보통 `\copy`를 씁니다.

---

## 9. 반복 실행과 변수

```sql
SELECT count(*) FROM pg_stat_activity;
\watch 2                                   -- 마지막 쿼리를 2초마다 다시 실행 (Ctrl + C로 멈춤)
```

```sql
\set user_id 1                             -- 변수 만들기
SELECT * FROM users WHERE id = :user_id;   -- 변수 쓰기
\echo :user_id                             -- 변수 값 출력
```

```sql
\set ON_ERROR_STOP on                      -- \i로 파일을 실행할 때 오류가 나면 바로 멈춤
```

---

## 10. 관리 작업 (관리자 `postgres`로 접속)

```bash
psql -h localhost -p 30432 -U postgres -d postgres
```

### 10-1. DB

```sql
CREATE DATABASE dev_db OWNER dev_user;            -- 만들기 (소유자 지정)
ALTER DATABASE dev_db RENAME TO new_db;           -- 이름 바꾸기 (접속 중인 곳이 없어야 함)
ALTER DATABASE dev_db OWNER TO dev_user;          -- 소유자 바꾸기
DROP DATABASE dev_db;                             -- 지우기 (되돌릴 수 없음)
DROP DATABASE IF EXISTS dev_db;                   -- 없어도 오류 없이
DROP DATABASE dev_db WITH (FORCE);                -- 접속을 강제로 끊고 지우기
```

지우려는 DB에 접속한 상태로는 지울 수 없습니다. `\c postgres`로 옮긴 뒤 실행합니다.

### 10-2. 사용자

```sql
CREATE ROLE dev_user LOGIN PASSWORD '비밀번호';   -- 만들기 (LOGIN: 접속 가능한 사용자)
ALTER ROLE dev_user PASSWORD '새비밀번호';         -- 비밀번호 바꾸기
ALTER ROLE todo_app RENAME TO dev_user;           -- 이름 바꾸기 (그 사용자로 접속 중이면 안 됨)
ALTER ROLE dev_user CREATEDB;                     -- DB를 만들 수 있게
DROP ROLE dev_user;                               -- 지우기 (가진 DB·테이블이 없어야 함)
```

```sql
\password dev_user                                -- 비밀번호를 화면에 안 보이게 입력해서 바꾸기 (명령 기록에도 안 남음)
```

### 10-3. 스키마

스키마는 DB 안의 디렉토리 같은 공간입니다. 같은 이름의 테이블도 스키마가 다르면 함께 있을 수 있습니다 (`todo.users`, `board.users`).

```sql
\c dev_db
CREATE SCHEMA board AUTHORIZATION dev_user;       -- 만들기 (소유자 지정)
DROP SCHEMA board;                                -- 지우기 (비어 있어야 함)
DROP SCHEMA board CASCADE;                        -- 안의 테이블까지 모두 지우기
SET search_path TO board, public;                 -- 지금 접속에서 스키마 생략 시 board를 먼저 찾음
```

### 10-4. 권한

```sql
GRANT ALL PRIVILEGES ON DATABASE dev_db TO dev_user;                  -- DB 권한
GRANT SELECT ON ALL TABLES IN SCHEMA board TO read_user;              -- 읽기 전용 사용자에게 조회만 허용
REVOKE ALL ON DATABASE dev_db FROM PUBLIC;                            -- 모든 사용자의 기본 접속 권한 회수
```

`\dp`로 테이블 권한을, `\l`의 `Access privileges` 열로 DB 권한을 확인합니다.

---

## 11. 상태 확인 쿼리

```sql
-- 지금 접속 중인 세션 (누가, 어느 DB에, 무엇을 실행 중인지)
SELECT pid, usename, datname, state, query
FROM pg_stat_activity
WHERE datname IS NOT NULL;
```

```sql
-- 특정 세션 끊기 (위에서 확인한 pid)
SELECT pg_terminate_backend(12345);
```

```sql
-- DB 크기
SELECT datname, pg_size_pretty(pg_database_size(datname)) FROM pg_database;
```

```sql
-- 테이블 크기 (인덱스 포함)
SELECT relname, pg_size_pretty(pg_total_relation_size(relid))
FROM pg_stat_user_tables
ORDER BY pg_total_relation_size(relid) DESC;
```

```sql
-- 테이블별 대략적인 행 수
SELECT relname, n_live_tup FROM pg_stat_user_tables ORDER BY n_live_tup DESC;
```

---

## 12. Pod 안에서 psql 쓰기

내 컴퓨터에 psql이 없거나 NodePort가 안 될 때, PostgreSQL Pod 안의 psql을 씁니다.

```bash
kubectl exec -it postgres-0 -n todo-dev -- psql -U postgres     # Pod 안에서 접속 (비밀번호 입력)
```

```bash
kubectl exec -i postgres-0 -n todo-dev -- psql -U postgres -d dev_db < schema.sql   # 내 컴퓨터의 SQL 파일 실행
```

---

## 13. 자주 나는 오류

| 오류 | 원인 | 해결 |
|---|---|---|
| `command not found: psql` | psql이 설치되지 않았거나 PATH에 없음 | `brew install libpq`, `~/.zshrc`에 PATH 추가 |
| `Connection refused` | 포트가 틀리거나 PostgreSQL이 꺼짐 | `kubectl get pod,svc -n todo-dev`로 확인 |
| `password authentication failed` | 비밀번호 또는 사용자 이름이 틀림 | `pg_passwords.sh`로 확인 |
| `database "xxx" does not exist` | DB 이름이 틀림 | `psql ... -l`로 목록 확인 |
| `relation "xxx" does not exist` | 테이블이 없거나 다른 스키마에 있음 | `\dt *.*`, `SHOW search_path;` 확인 |
| `permission denied for table xxx` | 그 테이블 권한이 없음 | `\dp xxx`로 확인, 관리자로 `GRANT` |
| `cannot drop the currently open database` | 지우려는 DB에 접속 중 | `\c postgres` 후 다시 실행 |
| `is being accessed by other users` | 다른 곳에서 접속 중 | `pg_stat_activity` 확인 후 끊기, 또는 `WITH (FORCE)` |
| 프롬프트가 `->`, `'>`로 바뀌고 실행이 안 됨 | `;`나 닫는 따옴표가 빠짐 | `;` 입력, 또는 `Ctrl + C` / `\r` |
