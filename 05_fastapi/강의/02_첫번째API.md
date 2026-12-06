# 2장. 첫 번째 API (첫 TDD 사이클)

> [실습리스트.md](../실습리스트.md) 2장을 따라 치며 배우는 강의입니다.
> `GET /`로 요청하면 `{"message": "hello"}`를 돌려주는 API를 **테스트 먼저** 만듭니다.
>
> **실습 환경**: Python 3.14.10, FastAPI 0.165.0, pytest 9.2.0
> **정상 결과**는 같은 환경에서 미리 실행해 본 출력입니다. 경로와 시간은 다를 수 있습니다.

## 이번 장에서 만드는 파일

```text
practice/
├── app/
│   ├── __init__.py        (이미 있음)
│   └── main.py            ← 2-2, 2-3 (API 코드)
└── tests/
    ├── __init__.py        (이미 있음)
    ├── conftest.py        ← 2-4 (테스트 준비 코드)
    └── test_main.py       ← 2-1 (테스트 코드)
```

**실행 위치**: 이 장은 모두 `05_fastapi/practice`

```bash
cd ~/Desktop/practice/python_test/05_fastapi/practice
code .                         # VSCode로 열기
```

---

## 2-1. 테스트 먼저 쓰기 (Red)

**만들 API를 "이렇게 동작해야 한다"고 테스트로 먼저 적습니다.** 아직 API 코드는 없습니다.

**파일**: `tests/test_main.py` (새 파일)

```python
from fastapi.testclient import TestClient    # 서버를 띄우지 않고 API를 호출해 보는 도구

from app.main import app                      # 테스트할 API 서버 객체 (아직 없음)

client = TestClient(app)                      # app에 요청을 보낼 가짜 클라이언트


def test_read_root():
    response = client.get("/")                # GET / 요청 보내기
    assert response.status_code == 200        # 상태 코드가 200(성공)이어야 함
    assert response.json() == {"message": "hello"}   # 응답 본문(JSON)이 이 값이어야 함
```

| 코드 | 뜻 |
|---|---|
| `TestClient(app)` | 실제로 서버를 켜지 않고도 `app`에 HTTP 요청을 보낼 수 있게 해 줌 |
| `client.get("/")` | 브라우저에서 `http://주소/`를 여는 것과 같은 GET 요청 |
| `response.status_code` | 응답 상태 코드. `200`은 성공, `404`는 없음 |
| `response.json()` | 응답 본문(JSON)을 Python **딕셔너리**로 바꿔 줌 |

```bash
uv run pytest
```

**정상 결과** (일부)

```text
tests/test_main.py:3: in <module>
    from app.main import app
E   ModuleNotFoundError: No module named 'app.main'
=========================== short test summary info ============================
ERROR tests/test_main.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
=============================== 1 error in 0.57s ===============================
```

**오류 읽는 법**

| 출력 | 뜻 |
|---|---|
| `tests/test_main.py:3` | 3번째 줄에서 오류 |
| `ModuleNotFoundError: No module named 'app.main'` | `app/main.py` 파일이 없음 |
| `ERROR` (`FAILED`가 아님) | 테스트를 **실행하기도 전에** 파일을 불러오다 실패함 |

> 유닛 테스트 강의 4장에서 본 `ERROR collecting`과 같은 종류입니다. 테스트 결과가 틀린 게 아니라, 아직 코드가 없어서 불러오지 못한 것입니다.

---

## 2-2. 빈 서버 만들기 (아직 Red)

API 서버 객체만 만들고, 주소(`/`)는 아직 만들지 않습니다.

**파일**: `app/main.py` (새 파일)

```python
from fastapi import FastAPI    # FastAPI 클래스 가져오기

app = FastAPI()                # API 서버 객체 만들기 (클래스로 객체를 만드는 것과 같음)
```

```bash
uv run pytest
```

**정상 결과** (일부)

```text
collected 1 item

tests/test_main.py F                                                     [100%]

=================================== FAILURES ===================================
________________________________ test_read_root ________________________________

    def test_read_root():
        response = client.get("/")
>       assert response.status_code == 200
E       assert 404 == 200
E        +  where 404 = <Response [404 Not Found]>.status_code

tests/test_main.py:10: AssertionError
=========================== short test summary info ============================
FAILED tests/test_main.py::test_read_root - assert 404 == 200
============================== 1 failed in 0.37s ===============================
```

**오류 읽는 법**

| 출력 | 뜻 |
|---|---|
| `F` | 테스트 1개가 **실패**(이번에는 실행은 됨) |
| `>` 표시 줄 | 실패한 코드: 상태 코드 확인 |
| `assert 404 == 200` | 실제 값은 **404**(없는 주소), 기대한 값은 **200** |

서버(`app`)는 생겼지만 `/` 주소가 없어서 `404 Not Found`가 왔습니다. 이것이 **제대로 된 Red**입니다. 테스트가 "아직 기능이 없다"는 것을 정확히 알려 주고 있습니다.

---

## 2-3. 주소 만들기 (Green)

**파일**: `app/main.py`를 아래처럼 바꿉니다.

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")                         # GET / 요청이 오면 바로 아래 함수를 실행
def read_root():                      # 함수 이름은 자유 (API 문서에 표시됨)
    return {"message": "hello"}       # 딕셔너리를 돌려주면 FastAPI가 JSON으로 바꿔서 응답
```

**새로 나온 Python 문법**

| 코드 | 설명 |
|---|---|
| `@app.get("/")` | **데코레이터**. "아래 함수를 `GET /` 주소에 등록해라"라는 뜻. 함수를 직접 부르지 않아도 요청이 오면 FastAPI가 대신 불러 줌 |
| `{"message": "hello"}` | **딕셔너리**. `키: 값` 묶음. JSON과 모양이 거의 같아서 그대로 응답이 됨 |

| HTTP 메서드 | 데코레이터 | 용도 |
|---|---|---|
| GET | `@app.get(...)` | 조회 (2~5장) |
| POST | `@app.post(...)` | 추가 (4~5장) |
| PUT | `@app.put(...)` | 수정 (5장) |
| DELETE | `@app.delete(...)` | 삭제 (5장) |

```bash
uv run pytest -v
```

**정상 결과**

```text
collecting ... collected 1 item

tests/test_main.py::test_read_root PASSED                                [100%]

============================== 1 passed in 0.34s ===============================
```

**Green**입니다. 테스트를 통과할 만큼만 코드를 썼습니다.

---

## 2-4. 테스트 코드 정리 (Refactor)

앞으로 테스트 파일이 늘어나면 파일마다 `client = TestClient(app)`를 반복하게 됩니다. 유닛 테스트 강의 6장의 **fixture**로 한곳에 모읍니다.

**파일**: `tests/conftest.py` (새 파일)

```python
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture                # 테스트 준비 코드로 등록
def client():
    return TestClient(app)     # 테스트마다 새 클라이언트를 만들어 줌
```

**파일**: `tests/test_main.py`를 아래처럼 바꿉니다.

```python
def test_read_root(client):                   # 인자 이름을 fixture 이름(client)과 같게 쓰면 자동으로 받음
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "hello"}
```

| 파일 | 역할 |
|---|---|
| `conftest.py` | pytest가 **자동으로 읽는** 특별한 파일. 여기 있는 fixture는 같은 디렉토리의 모든 테스트 파일에서 import 없이 쓸 수 있음 |

```bash
uv run pytest -v
```

**정상 결과**

```text
tests/test_main.py::test_read_root PASSED                                [100%]

============================== 1 passed in 0.01s ===============================
```

코드를 정리했는데 **여전히 통과**합니다. 이것이 Refactor 단계에서 확인할 것입니다.

---

## 2-5. 개발 서버로 직접 확인하기

테스트로 확인했으니, 이번에는 실제로 서버를 켜서 눈으로 봅니다.

```bash
uv run fastapi dev app/main.py      # 개발 서버 실행 (끌 때는 Ctrl+C)
```

**정상 결과** (일부)

```text
 ⚡️ Starting FastAPI in development mode

 🐍 Using import string: app.main:app

 🌐 Server started at http://127.0.0.1:8000
    Documentation at http://127.0.0.1:8000/docs

  Logs:

INFO:     Will watch for changes in these directories: ['.../practice']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

| 출력 | 뜻 |
|---|---|
| `app.main:app` | `app/main.py` 파일 안의 `app` 객체를 실행함 |
| `http://127.0.0.1:8000` | 서버 주소 (`127.0.0.1`은 `localhost`와 같음) |
| `Will watch for changes` | 파일을 저장하면 **자동으로 다시 시작**함 |

### 호출해 보기

서버를 켠 터미널은 그대로 두고, **VSCode에서 터미널을 하나 더 열어서** 실행합니다.

```bash
curl localhost:8000/                # 만든 API 호출
curl -i localhost:8000/nothing      # 없는 주소 (-i: 상태 코드도 보기)
```

**정상 결과**

```text
{"message":"hello"}

HTTP/1.1 404 Not Found
...
{"detail":"Not Found"}
```

브라우저에서도 열어 봅니다.

| 주소 | 보이는 것 |
|---|---|
| http://localhost:8000/ | `{"message":"hello"}` |
| http://localhost:8000/docs | **API 문서 화면 (Swagger UI)**. `GET /` → **Try it out** → **Execute**로 직접 호출 가능 |
| http://localhost:8000/redoc | 읽기 전용 API 문서 (ReDoc) |

> `/docs`는 코드에 적은 데코레이터와 함수만 보고 FastAPI가 **자동으로** 만든 화면입니다. 앞으로 API를 만들 때마다 여기서 바로 눌러 볼 수 있습니다.

서버 터미널에는 요청마다 로그가 찍힙니다.

```text
INFO:     127.0.0.1:60098 - "GET / HTTP/1.1" 200 OK
INFO:     127.0.0.1:60104 - "GET /nothing HTTP/1.1" 404 Not Found
```

### 자동 재시작 확인

서버를 켠 상태에서 `app/main.py`의 `"hello"`를 `"hi"`로 바꾸고 저장합니다.

**서버 터미널**

```text
WARNING:  WatchFiles detected changes in 'app/main.py'. Reloading...
```

```bash
curl localhost:8000/
```

```text
{"message":"hi"}
```

서버를 다시 켜지 않아도 바뀐 코드가 바로 반영됩니다.

이제 `uv run pytest`를 실행하면 **테스트가 실패**합니다. 테스트가 "`hello`여야 한다"고 지키고 있기 때문입니다. 확인한 뒤 `"hello"`로 되돌리고, `Ctrl+C`로 서버를 끕니다.

---

## 정리

**이번 장에서 만든 코드 전체**

```python
# app/main.py
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "hello"}
```

```python
# tests/conftest.py
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)
```

```python
# tests/test_main.py
def test_read_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "hello"}
```

**TDD 한 바퀴**

| 단계 | 한 일 | 결과 |
|---|---|---|
| Red | 테스트 먼저 작성 | `ModuleNotFoundError` → `assert 404 == 200` |
| Green | `@app.get("/")` 함수 작성 | `1 passed` |
| Refactor | `client`를 fixture로 옮김 | 계속 `1 passed` |

**자주 쓰는 명령**

| 명령 | 뜻 |
|---|---|
| `uv run pytest` | 테스트 실행 (`-v`: 자세히) |
| `uv run fastapi dev app/main.py` | 개발 서버 실행 (저장하면 자동 재시작) |
| `curl localhost:8000/주소` | 터미널에서 API 호출 |

**자주 만나는 오류**

| 오류 | 원인 | 해결 |
|---|---|---|
| `ModuleNotFoundError: No module named 'app.main'` | `app/main.py`가 없거나 파일 이름이 다름 | 파일 위치와 이름 확인 |
| `ModuleNotFoundError: No module named 'app'` | `practice`가 아닌 곳에서 실행했거나 pytest 설정이 없음 | `practice`에서 실행, `pyproject.toml`의 `pythonpath` 확인 |
| `fixture 'client' not found` | `conftest.py` 이름이나 위치가 틀림 | `tests/conftest.py`인지 확인 |
| `address already in use` | 다른 터미널에서 서버가 이미 켜져 있음 | 그 터미널에서 `Ctrl+C`, 또는 `--port 8001` |
| `assert 404 == 200` | 주소가 등록되지 않음 | 데코레이터(`@app.get("/")`)와 주소 철자 확인 |

## 연습 문제

직접 해 보세요. **테스트를 먼저** 쓰고 실패를 확인한 뒤 구현합니다.

1. `GET /hello/me`로 요청하면 `{"message": "hello, me"}`를 돌려주는 API 만들기
2. `GET /version`으로 요청하면 `{"version": "0.1.0"}`을 돌려주는 API 만들기
3. 1, 2번을 만든 뒤 `/docs`에서 세 API가 모두 보이는지 확인하기

## 도움말 (인터넷 없이)

```bash
uv run fastapi --help            # fastapi 명령 옵션
uv run fastapi dev --help        # 개발 서버 옵션 (--port 등)
uv run python -c "import fastapi; help(fastapi.FastAPI)"   # FastAPI 클래스 설명 (q로 나옴)
```
