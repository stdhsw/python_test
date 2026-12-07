-- 게시판(Board) 스키마
--
-- ⚠️ 설계 참고용입니다. 실제 테이블은 Django(manage.py migrate)가 dev_db의 board 스키마에 만듭니다.
--    이 파일을 실행하면 Django와 테이블이 겹치므로 실행하지 마세요.
--    Django가 실제로 실행하는 SQL은 `uv run python manage.py sqlmigrate posts 0001`로 볼 수 있습니다.
--    차이: users 테이블에 Django 로그인용 컬럼(last_login, is_staff 등)이 더 있고, id는 bigint이며,
--          DB 기본값(DEFAULT now())과 COMMENT는 없습니다 (Django가 값을 넣음).
--
-- 만드는 순서: users → posts (users 참조) → comments (posts, users 참조) → 인덱스
-- 지울 때는 반대 순서: DROP TABLE comments, posts, users;


-- ===========================================================================
-- users: 사용자
-- ===========================================================================
CREATE TABLE users (
    id              integer      GENERATED ALWAYS AS IDENTITY,   -- 자동 증가 번호
    email           varchar(255) NOT NULL,                       -- 로그인 아이디
    nickname        varchar(30)  NOT NULL,                       -- 게시판에 보이는 이름
    hashed_password varchar(255) NOT NULL,                       -- 해시한 비밀번호 (원래 비밀번호는 저장하지 않음)
    created_at      timestamptz  NOT NULL DEFAULT now(),         -- 가입 시각

    CONSTRAINT users_pkey         PRIMARY KEY (id),              -- 기본 키
    CONSTRAINT users_email_key    UNIQUE (email),                -- 같은 이메일로 두 번 가입할 수 없음
    CONSTRAINT users_nickname_key UNIQUE (nickname)              -- 같은 닉네임을 쓸 수 없음
);

COMMENT ON TABLE  users                 IS '사용자';
COMMENT ON COLUMN users.email           IS '로그인 아이디 (중복 불가)';
COMMENT ON COLUMN users.nickname        IS '게시판에 보이는 이름 (중복 불가)';
COMMENT ON COLUMN users.hashed_password IS '해시한 비밀번호';


-- ===========================================================================
-- posts: 게시글
-- ===========================================================================
CREATE TABLE posts (
    id          integer      GENERATED ALWAYS AS IDENTITY,       -- 자동 증가 번호
    title       varchar(200) NOT NULL,                           -- 제목
    content     text         NOT NULL,                           -- 본문 (길이 제한 없음)
    view_count  integer      NOT NULL DEFAULT 0,                 -- 조회수
    created_at  timestamptz  NOT NULL DEFAULT now(),             -- 작성 시각
    updated_at  timestamptz  NOT NULL DEFAULT now(),             -- 마지막 수정 시각
    author_id   integer      NOT NULL,                           -- 작성자 (users.id)

    CONSTRAINT posts_pkey             PRIMARY KEY (id),          -- 기본 키
    CONSTRAINT posts_view_count_check CHECK (view_count >= 0),   -- 조회수는 음수가 될 수 없음
    CONSTRAINT posts_author_id_fkey   FOREIGN KEY (author_id)    -- 외래 키: 있는 사용자만 글을 쓸 수 있음
        REFERENCES users (id) ON DELETE CASCADE                  -- 사용자를 지우면 그 사용자의 글도 함께 지움
);

COMMENT ON TABLE  posts            IS '게시글';
COMMENT ON COLUMN posts.title      IS '게시글 제목';
COMMENT ON COLUMN posts.content    IS '게시글 본문';
COMMENT ON COLUMN posts.view_count IS '조회수';


-- ===========================================================================
-- comments: 댓글
-- ===========================================================================
CREATE TABLE comments (
    id          integer       GENERATED ALWAYS AS IDENTITY,      -- 자동 증가 번호
    content     varchar(1000) NOT NULL,                          -- 댓글 내용
    created_at  timestamptz   NOT NULL DEFAULT now(),            -- 작성 시각
    updated_at  timestamptz   NOT NULL DEFAULT now(),            -- 마지막 수정 시각
    post_id     integer       NOT NULL,                          -- 어느 글의 댓글인지 (posts.id)
    author_id   integer       NOT NULL,                          -- 작성자 (users.id)

    CONSTRAINT comments_pkey           PRIMARY KEY (id),         -- 기본 키
    CONSTRAINT comments_post_id_fkey   FOREIGN KEY (post_id)     -- 외래 키: 있는 글에만 댓글을 달 수 있음
        REFERENCES posts (id) ON DELETE CASCADE,                 -- 글을 지우면 댓글도 함께 지움
    CONSTRAINT comments_author_id_fkey FOREIGN KEY (author_id)   -- 외래 키: 있는 사용자만 댓글을 쓸 수 있음
        REFERENCES users (id) ON DELETE CASCADE                  -- 사용자를 지우면 그 사용자의 댓글도 함께 지움
);

COMMENT ON TABLE  comments         IS '댓글';
COMMENT ON COLUMN comments.content IS '댓글 내용';


-- ===========================================================================
-- 인덱스 (외래 키는 인덱스가 자동으로 생기지 않음)
-- ===========================================================================
CREATE INDEX posts_created_at_idx   ON posts (created_at DESC);  -- 최신 글 목록 (게시판 첫 화면)
CREATE INDEX posts_author_id_idx    ON posts (author_id);        -- 내가 쓴 글 목록
CREATE INDEX comments_post_id_idx   ON comments (post_id);       -- 글 하나의 댓글 목록
CREATE INDEX comments_author_id_idx ON comments (author_id);     -- 내가 쓴 댓글 목록
