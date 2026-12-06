# PostgreSQL 기본 쿼리

> [schema.sql](schema.sql)로 만든 `users`, `todos` 테이블로 기본 쿼리를 직접 실행하며 익히는 문서입니다.
> FastAPI 실습에서 SQLModel이 대신 만들어 주는 SQL이 무엇인지 이해하는 것이 목표입니다.
>
> **시작 전 상태**: [환경준비.md](환경준비.md) 1-7까지 마쳐서 `dev_db`의 `todo` 스키마에 `users`, `todos` 테이블이 있어야 합니다.

## 0. 접속

**실행 위치**: `05_fastapi`

```bash
PGOPTIONS='-c search_path=todo' psql -h localhost -p 30432 -U dev_user -d dev_db    # 접속 후 dev_db=> 프롬프트에서 아래 쿼리 입력
```

`PGOPTIONS='-c search_path=todo'`는 스키마를 생략했을 때 `todo` 스키마에서 찾게 합니다. 그래서 `todo.users` 대신 `users`라고만 쓸 수 있습니다. 이미 접속했다면 psql 안에서 `SET search_path TO todo;`를 실행해도 됩니다.

| psql 입력 규칙 | 설명 |
|---|---|
| SQL은 `;`로 끝남 | `;`가 없으면 다음 줄을 계속 기다림 (`dev_db->` 프롬프트) |
| `\`로 시작하는 명령 | psql 전용 명령. `;` 필요 없음 |
| 입력 중 취소 | `Ctrl+C` |
| 나가기 | `\q` |

---

## 1. INSERT: 데이터 넣기

```sql
-- 사용자 한 명 넣기 (id, created_at은 자동으로 채워짐)
INSERT INTO users (email, hashed_password)
VALUES ('kim@example.com', 'hash-kim');

-- 여러 줄 한 번에 넣기
INSERT INTO users (email, hashed_password)
VALUES ('lee@example.com', 'hash-lee'),
       ('park@example.com', 'hash-park');

-- 넣고 나서 만들어진 값 바로 돌려받기 (RETURNING)
INSERT INTO todos (title, owner_id)
VALUES ('장보기', 1)
RETURNING id, title, done, created_at;
```

**할 일 데이터 더 넣기** (아래 장에서 사용)

```sql
INSERT INTO todos (title, description, done, due_date, owner_id)
VALUES ('운동하기',   '30분 걷기',      true,  '2026-12-05', 1),
       ('책 읽기',    NULL,             false, '2026-12-10', 1),
       ('보고서 작성', '월간 보고서',   false, '2026-12-03', 2),
       ('회의 준비',  NULL,             true,  NULL,         2),
       ('여행 계획',  '제주도',         false, '2027-01-15', 3);
```

| 문법 | 뜻 |
|---|---|
| `INSERT INTO 테이블 (컬럼들)` | 어느 테이블의 어느 컬럼에 넣을지 |
| `VALUES (...)` | 넣을 값. 컬럼 순서와 같아야 함 |
| 컬럼을 생략 | `DEFAULT`가 있으면 기본값, 없으면 `NULL` |
| `RETURNING` | 넣은 결과를 돌려받음. FastAPI에서 "만든 값을 응답으로 돌려줄 때" 쓰는 방식 |

> 문자열은 **작은따옴표**(`'...'`)를 씁니다. 큰따옴표(`"..."`)는 컬럼·테이블 이름에 쓰는 것이라 오류가 납니다.

---

## 2. SELECT: 조회하기

### 2-1. 기본 조회

```sql
SELECT * FROM users;                      -- 모든 컬럼
SELECT id, email FROM users;              -- 원하는 컬럼만
SELECT id, title AS 제목 FROM todos;      -- 결과에 보일 이름 바꾸기 (AS)
```

> 실무에서는 `SELECT *`보다 **필요한 컬럼만** 적습니다. 테이블에 컬럼이 늘어나도 결과가 바뀌지 않고, 불필요한 데이터를 읽지 않습니다.

### 2-2. 조건: WHERE

```sql
SELECT * FROM todos WHERE done = true;                          -- 완료된 것
SELECT * FROM todos WHERE owner_id = 1 AND done = false;        -- 1번 사용자의 미완료
SELECT * FROM todos WHERE owner_id = 1 OR owner_id = 2;         -- 1번 또는 2번
SELECT * FROM todos WHERE owner_id IN (1, 2);                   -- 위와 같음
SELECT * FROM todos WHERE due_date < '2026-12-06';              -- 마감일이 12월 6일 전
SELECT * FROM todos WHERE due_date BETWEEN '2026-12-01' AND '2026-12-31';   -- 12월 안
```

| 연산자 | 뜻 |
|---|---|
| `=`, `<>` (또는 `!=`) | 같다, 다르다 |
| `<`, `<=`, `>`, `>=` | 크기 비교 |
| `AND`, `OR`, `NOT` | 그리고, 또는, 아니다 |
| `IN (...)` | 목록 중 하나 |
| `BETWEEN a AND b` | a 이상 b 이하 |

### 2-3. NULL 다루기

```sql
SELECT * FROM todos WHERE description IS NULL;       -- 설명이 없는 것
SELECT * FROM todos WHERE description IS NOT NULL;   -- 설명이 있는 것
SELECT * FROM todos WHERE description = NULL;        -- ⚠️ 항상 0건 (잘못된 방법)
```

> `NULL`은 "값이 없음"이라 `=`로 비교할 수 없습니다. 반드시 `IS NULL`, `IS NOT NULL`을 씁니다.

```sql
SELECT title, COALESCE(description, '(설명 없음)') AS description FROM todos;   -- NULL이면 다른 값으로 보여 주기
```

### 2-4. 글자 검색: LIKE

```sql
SELECT * FROM users WHERE email LIKE 'kim%';          -- kim으로 시작
SELECT * FROM todos WHERE title LIKE '%하기';          -- 하기로 끝남
SELECT * FROM users WHERE email ILIKE '%EXAMPLE%';    -- 대소문자 구분 없이 (PostgreSQL 전용)
```

| 기호 | 뜻 |
|---|---|
| `%` | 아무 글자 0개 이상 |
| `_` | 아무 글자 1개 |

### 2-5. 정렬과 개수 제한

```sql
SELECT * FROM todos ORDER BY due_date;                       -- 마감일 오름차순 (NULL은 맨 뒤)
SELECT * FROM todos ORDER BY due_date DESC;                  -- 내림차순 (NULL은 맨 앞)
SELECT * FROM todos ORDER BY due_date NULLS FIRST;           -- NULL 위치 직접 지정
SELECT * FROM todos ORDER BY done, due_date;                 -- done으로 먼저, 같으면 due_date로
SELECT * FROM todos ORDER BY id LIMIT 2;                     -- 2개만
SELECT * FROM todos ORDER BY id LIMIT 2 OFFSET 2;            -- 3번째부터 2개 (페이지 나누기)
```

> `LIMIT`을 쓸 때는 `ORDER BY`를 **함께** 씁니다. 정렬이 없으면 DB가 돌려주는 순서가 보장되지 않아 페이지마다 결과가 섞일 수 있습니다.

---

## 3. UPDATE: 고치기

```sql
-- 하나 고치기
UPDATE todos SET done = true WHERE id = 3;

-- 여러 컬럼 한 번에, updated_at도 함께 갱신
UPDATE todos
SET title = '책 30쪽 읽기', updated_at = now()
WHERE id = 3
RETURNING id, title, updated_at;
```

> ⚠️ **`WHERE`를 빼먹으면 모든 행이 바뀝니다.** UPDATE를 실행하기 전에 같은 `WHERE`로 `SELECT`를 먼저 실행해서 대상이 맞는지 확인하는 습관을 들입니다.

---

## 4. DELETE: 지우기

```sql
DELETE FROM todos WHERE id = 5;                 -- 하나 지우기
DELETE FROM todos WHERE id = 5 RETURNING *;     -- 지운 내용 돌려받기
```

> ⚠️ `DELETE`도 **`WHERE`가 없으면 전부** 지웁니다.

---

## 5. 제약 조건 직접 확인하기

`schema.sql`에서 만든 규칙이 실제로 막아 주는지 일부러 틀린 값을 넣어 봅니다. 오류 메시지에 **제약 조건 이름**이 나오는 것을 확인합니다.

```sql
-- UNIQUE: 같은 이메일로 또 넣기 → users_email_key 위반
INSERT INTO users (email, hashed_password) VALUES ('kim@example.com', 'x');

-- NOT NULL: 제목 없이 넣기 → title 컬럼 NOT NULL 위반
INSERT INTO todos (owner_id) VALUES (1);

-- 외래 키: 없는 사용자의 할 일 → todos_owner_id_fkey 위반
INSERT INTO todos (title, owner_id) VALUES ('유령의 할 일', 999);

-- IDENTITY: id를 직접 넣기 → GENERATED ALWAYS라서 거부
INSERT INTO users (id, email, hashed_password) VALUES (100, 'x@example.com', 'x');
```

**ON DELETE CASCADE 확인**

```sql
SELECT id, title FROM todos WHERE owner_id = 3;   -- 3번 사용자의 할 일 확인
DELETE FROM users WHERE id = 3;                   -- 사용자 삭제
SELECT id, title FROM todos WHERE owner_id = 3;   -- 할 일도 함께 사라졌는지 확인
```

---

## 6. 집계: 개수, 묶어서 세기

```sql
SELECT count(*) FROM todos;                                  -- 전체 개수
SELECT count(*) FROM todos WHERE done = true;                -- 완료된 개수
SELECT count(description) FROM todos;                        -- description이 NULL이 아닌 것만 셈

-- 사용자별 할 일 개수
SELECT owner_id, count(*) AS todo_count
FROM todos
GROUP BY owner_id
ORDER BY owner_id;

-- 할 일이 2개 이상인 사용자만 (묶은 결과에 조건: HAVING)
SELECT owner_id, count(*) AS todo_count
FROM todos
GROUP BY owner_id
HAVING count(*) >= 2;
```

| 함수 | 뜻 |
|---|---|
| `count(*)` | 행 개수 |
| `count(컬럼)` | 그 컬럼이 NULL이 아닌 행 개수 |
| `min()`, `max()` | 가장 작은 값, 가장 큰 값 (예: 가장 빠른 마감일) |
| `sum()`, `avg()` | 합계, 평균 (숫자 컬럼) |

| `WHERE`와 `HAVING` 차이 | |
|---|---|
| `WHERE` | **묶기 전에** 행을 거름 |
| `HAVING` | **묶은 뒤에** 그룹을 거름 |

---

## 7. JOIN: 테이블 합쳐서 보기

```sql
-- 할 일 + 주인 이메일 (양쪽에 다 있는 것만)
SELECT t.id, t.title, u.email
FROM todos t
JOIN users u ON u.id = t.owner_id
ORDER BY t.id;

-- 모든 사용자 + 할 일 (할 일이 없는 사용자도 보임)
SELECT u.email, t.title
FROM users u
LEFT JOIN todos t ON t.owner_id = u.id
ORDER BY u.id;

-- 사용자별 할 일 개수 (할 일이 0개인 사용자도 0으로)
SELECT u.email, count(t.id) AS todo_count
FROM users u
LEFT JOIN todos t ON t.owner_id = u.id
GROUP BY u.id, u.email
ORDER BY u.id;
```

| 종류 | 결과 |
|---|---|
| `JOIN` (= `INNER JOIN`) | 양쪽 테이블에 **모두** 짝이 있는 행만 |
| `LEFT JOIN` | 왼쪽 테이블은 **전부**, 오른쪽은 짝이 없으면 `NULL` |

- `todos t`, `users u`: 테이블에 짧은 별명을 붙여 `t.title`, `u.email`처럼 씁니다.
- `ON u.id = t.owner_id`: 외래 키로 두 테이블을 연결합니다.

---

## 8. 트랜잭션: 묶어서 실행하고 되돌리기

여러 쿼리를 **모두 성공하거나 모두 취소**되게 묶습니다.

```sql
BEGIN;                                        -- 트랜잭션 시작
DELETE FROM todos WHERE owner_id = 1;         -- 지워 봄
SELECT count(*) FROM todos WHERE owner_id = 1;   -- 0건 (이 접속 안에서만 지워진 상태)
ROLLBACK;                                     -- 취소 → 지운 것이 되돌아옴
SELECT count(*) FROM todos WHERE owner_id = 1;   -- 원래 개수로 돌아왔는지 확인
```

| 명령 | 뜻 |
|---|---|
| `BEGIN` | 트랜잭션 시작 |
| `COMMIT` | 지금까지 한 일을 **확정** |
| `ROLLBACK` | 지금까지 한 일을 **취소** |

> 운영 DB에서 직접 UPDATE·DELETE를 해야 할 때는 `BEGIN`으로 시작해서 결과를 확인한 뒤 `COMMIT`합니다. 실수했으면 `ROLLBACK`으로 되돌릴 수 있습니다.
>
> FastAPI 실습에서 SQLModel의 `session.commit()`, `session.rollback()`이 바로 이 명령입니다.

---

## 9. 실행 계획: 인덱스를 쓰는지 확인

```sql
EXPLAIN SELECT * FROM todos WHERE owner_id = 1;
```

결과에 `Index Scan using todos_owner_id_idx` 또는 `Bitmap Index Scan`이 보이면 인덱스를 쓰는 것이고, `Seq Scan`이면 테이블 전체를 읽는 것입니다.

> 데이터가 몇 줄 안 되면 PostgreSQL이 "전체를 읽는 게 더 빠르다"고 판단해 `Seq Scan`을 고를 수 있습니다. 인덱스가 없어서가 아니라 **데이터가 적어서**입니다.

---

## 10. 정리: 실습 데이터 지우기

```sql
TRUNCATE users RESTART IDENTITY CASCADE;    -- users와 users를 참조하는 todos까지 모두 비우고, id 번호도 1부터 다시
```

| 명령 | 차이 |
|---|---|
| `DELETE FROM 테이블` | 한 줄씩 지움. `WHERE`로 골라 지울 수 있음 |
| `TRUNCATE 테이블` | 테이블을 통째로 비움. 빠르지만 골라 지울 수 없음 |
| `RESTART IDENTITY` | 자동 증가 번호를 1부터 다시 |
| `CASCADE` | 외래 키로 연결된 테이블도 함께 비움 |

---

## 11. 연습 문제

직접 쿼리를 작성해 보세요.

1. 마감일이 있고 아직 완료하지 않은 할 일을 마감일이 빠른 순서로 조회하기
2. 제목에 "보고"가 들어간 할 일 찾기
3. 2번 사용자의 할 일을 모두 완료(`done = true`)로 바꾸고, `updated_at`도 현재 시각으로 바꾸기
4. 사용자별로 **완료한 할 일 개수**와 **전체 할 일 개수**를 함께 보기 (힌트: `count(*) FILTER (WHERE done)`)
5. 할 일이 하나도 없는 사용자의 이메일 찾기 (힌트: `LEFT JOIN` + `IS NULL`). 5장에서 3번 사용자를 지웠다면 할 일 없는 사용자를 먼저 하나 넣어 보세요
6. 트랜잭션 안에서 사용자 하나를 지우고 할 일이 함께 사라지는 것을 확인한 뒤 `ROLLBACK`하기

---

## 쿼리 순서 한눈에 보기

```sql
SELECT   컬럼
FROM     테이블
JOIN     다른테이블 ON 조건
WHERE    행 조건
GROUP BY 묶을 컬럼
HAVING   그룹 조건
ORDER BY 정렬
LIMIT    개수 OFFSET 건너뛸 개수;
```

이 순서를 바꿔 쓰면 문법 오류가 납니다.

## 도움말 (인터넷 없이)

```text
\h SELECT        SQL 문법 도움말 (\h 뒤에 명령 이름)
\h               도움말이 있는 SQL 명령 목록
\?               psql 명령 목록
\d+ todos        테이블 구조와 설명
```
