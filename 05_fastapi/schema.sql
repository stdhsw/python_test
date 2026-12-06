-- 할 일(Todo) API 스키마
-- 설계 문서: 데이터스키마.md
-- 실행: psql -h localhost -p 30432 -U dev_user -d dev_db -f schema.sql
--
-- 위치: dev_db의 todo 스키마 (dev_db 하나를 여러 프로젝트가 스키마로 나눠 씀)
-- 만드는 순서: 스키마 → users → todos (todos가 users를 외래 키로 참조) → 인덱스

CREATE SCHEMA IF NOT EXISTS todo;   -- todo 스키마가 없으면 만듦
SET search_path TO todo;            -- 이 파일의 테이블을 todo 스키마에 만듦 (지금 접속에서만 적용)


-- ===========================================================================
-- users: 사용자
-- ===========================================================================
CREATE TABLE users (
    id              integer      GENERATED ALWAYS AS IDENTITY,   -- 자동 증가 번호
    email           varchar(255) NOT NULL,                       -- 로그인 아이디
    hashed_password varchar(255) NOT NULL,                       -- 해시한 비밀번호 (원래 비밀번호는 저장하지 않음)
    created_at      timestamptz  NOT NULL DEFAULT now(),         -- 가입 시각

    CONSTRAINT users_pkey      PRIMARY KEY (id),                 -- 기본 키
    CONSTRAINT users_email_key UNIQUE (email)                    -- 같은 이메일로 두 번 가입할 수 없음
);

COMMENT ON TABLE  users                 IS '사용자';
COMMENT ON COLUMN users.email           IS '로그인 아이디 (중복 불가)';
COMMENT ON COLUMN users.hashed_password IS '해시한 비밀번호';


-- ===========================================================================
-- todos: 할 일
-- ===========================================================================
CREATE TABLE todos (
    id          integer       GENERATED ALWAYS AS IDENTITY,      -- 자동 증가 번호
    title       varchar(100)  NOT NULL,                          -- 제목
    description varchar(1000),                                   -- 자세한 내용 (없어도 됨)
    done        boolean       NOT NULL DEFAULT false,            -- 완료 여부
    created_at  timestamptz   NOT NULL DEFAULT now(),            -- 만든 시각
    updated_at  timestamptz   NOT NULL DEFAULT now(),            -- 마지막 수정 시각
    due_date    date,                                            -- 마감일 (없어도 됨)
    owner_id    integer       NOT NULL,                          -- 주인 (users.id)

    CONSTRAINT todos_pkey          PRIMARY KEY (id),             -- 기본 키
    CONSTRAINT todos_owner_id_fkey FOREIGN KEY (owner_id)        -- 외래 키: 있는 사용자만 주인이 될 수 있음
        REFERENCES users (id) ON DELETE CASCADE                  -- 사용자를 지우면 할 일도 함께 지움
);

COMMENT ON TABLE  todos             IS '할 일';
COMMENT ON COLUMN todos.title       IS '할 일 제목';
COMMENT ON COLUMN todos.description IS '자세한 내용';


-- ===========================================================================
-- 인덱스
-- ===========================================================================
CREATE INDEX todos_owner_id_idx ON todos (owner_id);            -- 내 할 일 목록 조회를 빠르게 (외래 키는 인덱스가 자동으로 생기지 않음)
