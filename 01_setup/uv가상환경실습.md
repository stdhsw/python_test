# uv 가상환경 실습

> uv로 가상환경을 **만들고, 확인하고, 테스트하고, 지우고, 다시 만드는** 과정을 직접 따라 하는 실습 문서입니다.
> 개념은 [가상환경이란.md](가상환경이란.md), 명령 설명은 [uv사용법.md](uv사용법.md)를 참고합니다.
>
> **실습 환경**: macOS, uv 0.13.10, Python 3.14.10
> **정상 결과**는 2026-11-26에 같은 환경에서 미리 실행해 본 출력입니다. 경로나 패키지 버전은 조금 다를 수 있습니다.

## 시작 전에 알아 둘 것

### 이 실습에서 쓰는 말

| 말 | 쉬운 설명 |
|---|---|
| **프로젝트** | 하나의 프로그램을 만들기 위한 디렉토리. 코드와 설정 파일이 함께 들어 있음 |
| **패키지** | 다른 사람이 만들어 둔 코드 묶음. 설치해서 가져다 씀 (예: `requests`, `pytest`) |
| **가상환경 (`.venv`)** | 이 프로젝트 전용 패키지 보관함. 다른 프로젝트와 패키지가 섞이지 않게 함 |
| **`pyproject.toml`** | 프로젝트 이름, Python 버전, **필요한 패키지 목록**을 적어 두는 설정 파일 |
| **`uv.lock`** | 실제로 설치한 패키지의 **정확한 버전**을 기록한 파일. uv가 자동으로 만들고 관리함 |
| **`uv run`** | 프로젝트의 가상환경으로 명령을 실행하는 uv 명령 |

### 실습 흐름

```text
프로젝트 만들기 → 실행하기 → 패키지 넣기 → 코드에서 쓰기 → 테스트하기
      (1-1)         (1-2)        (1-3)         (1-4)          (1-5)
                                    ↓
              가상환경 지우고 다시 만들기 (실습 2) → 개발용 패키지 빼기 (실습 3)
```

### 문서 읽는 법

- `bash` 상자 안의 명령을 **한 줄씩** 터미널에 입력합니다. `#` 뒤는 설명(주석)이라 입력하지 않아도 되고, 같이 복사해도 실행에는 영향이 없습니다.
- **정상 결과**와 내 화면을 비교합니다. 날짜, 시간, 경로, 버전 숫자는 조금 달라도 괜찮습니다.
- 실습한 뒤에는 **정상 결과**를 내 화면의 실제 결과로 바꿔 기록합니다.

## 실습 구성

| 실습 | 내용 | 방식 |
|---|---|---|
| [실습 1](#실습-1-uv-프로젝트로-가상환경-쓰기) | 프로젝트를 만들고 패키지를 넣어 테스트하기 | `uv init`, `uv add`, `uv run` |
| [실습 2](#실습-2-가상환경-지우고-다시-만들기) | 가상환경을 지우고 똑같이 다시 만들기 | `uv sync` |
| [실습 3](#실습-3-개발용-패키지-빼고-설치하기) | 운영 서버처럼 개발용 패키지 빼고 설치하기 | `uv sync --no-dev` |
| [실습 4](#실습-4-정리) | 실습 디렉토리 정리 | `rm -rf` |

실습은 모두 **`~/Desktop/practice/uv-practice` 디렉토리 안에서만** 합니다. 다른 프로젝트에는 영향이 없습니다.

| 실습 | 실행 위치 |
|---|---|
| 준비 | `~/Desktop/practice/uv-practice` |
| 1-1 | `~/Desktop/practice/uv-practice`에서 시작 → `myapp` 안으로 이동 |
| 1-2 ~ 실습 3 | `~/Desktop/practice/uv-practice/myapp` |
| 실습 4 | `~` (홈 디렉토리) |

명령을 실행하기 전에 `pwd`로 지금 위치를 확인합니다.

---

## 준비

**이 단계에서 하는 일**: 실습할 디렉토리를 만들고, uv와 Python이 제대로 설치되어 있는지 확인합니다.

**실행 위치**: `~/Desktop/practice/uv-practice`

```bash
mkdir -p ~/Desktop/practice/uv-practice   # 실습 디렉토리 만들기 (-p: 이미 있어도 오류 없이 넘어감)
cd ~/Desktop/practice/uv-practice         # 실습 디렉토리로 이동
uv --version               # uv 버전 확인
python3 --version          # Python 버전 확인
```

**정상 결과**

```text
uv 0.13.10 (Homebrew 2026-11-24 aarch64-apple-darwin)
Python 3.14.10
```

- 두 줄 모두 버전이 나오면 준비가 끝난 것입니다.
- `command not found`가 나오면 [01_환경구성하기.md](01_환경구성하기.md)의 uv와 Python 설치를 먼저 합니다.

---

## 실습 1. uv 프로젝트로 가상환경 쓰기

uv가 가상환경을 **자동으로** 만들고 관리하게 합니다. 직접 가상환경을 만들거나 켜지 않아도 된다는 점이 uv의 가장 편한 점입니다.

### 1-1. 프로젝트 만들기

**이 단계에서 하는 일**: `myapp`이라는 이름의 Python 프로젝트 디렉토리를 만들고, 안에 무엇이 생겼는지 봅니다.

**실행 위치**: `~/Desktop/practice/uv-practice`에서 시작 → `cd myapp`으로 `~/Desktop/practice/uv-practice/myapp`에 들어감

```bash
cd ~/Desktop/practice/uv-practice   # 실습 디렉토리로 이동
uv init --no-package myapp     # myapp 프로젝트 만들기
cd myapp                       # 만든 프로젝트 디렉토리로 이동
ls -la                         # 디렉토리 안의 파일 보기 (-a: 점(.)으로 시작하는 숨김 파일까지)
cat pyproject.toml             # 프로젝트 설정 파일 내용 보기
cat main.py                    # 예제 코드 보기
```

- `--no-package`: 실행용 프로그램 구조(`main.py` 하나)로 만듭니다.
- 이 옵션 없이 `uv init`만 쓰면, 이 맥북의 uv 0.13.10에서는 **`src/` 디렉토리가 있는 패키지 구조**로 만들어졌습니다. 처음 실습에는 단순한 구조가 이해하기 쉬워서 `--no-package`를 씁니다.

**정상 결과**

```text
Initialized project `myapp` at `/Users/hsw/Desktop/practice/uv-practice/myapp`

.git/
.gitignore
.python-version
README.md
main.py
pyproject.toml

[project]
name = "myapp"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.14"
dependencies = []

def main():
    print("Hello from myapp!")


if __name__ == "__main__":
    main()
```

**만들어진 파일 설명**

| 파일 | 하는 일 |
|---|---|
| `.git/` | Git 저장소. 코드 변경 이력을 관리함. 만들지 않으려면 `--vcs none`을 붙임 |
| `.gitignore` | Git에 올리지 않을 파일 목록. `.venv`가 이미 들어 있음 |
| `.python-version` | 이 프로젝트가 쓸 Python 버전 (`3.14`) |
| `README.md` | 프로젝트 설명을 적는 빈 문서 |
| `main.py` | 예제 코드. 실행하면 인사말을 출력함 |
| `pyproject.toml` | 프로젝트 설정. `dependencies = []`는 **아직 설치한 패키지가 없다**는 뜻 |

- **아직 `.venv`가 없습니다.** 처음 필요할 때 uv가 자동으로 만듭니다.
- `main.py`의 `if __name__ == "__main__":`은 "이 파일을 직접 실행했을 때만 `main()`을 실행하라"는 Python의 관용 표현입니다.

### 1-2. 처음 실행하기

**이 단계에서 하는 일**: 프로젝트를 처음 실행해서, uv가 가상환경을 자동으로 만드는 모습을 봅니다.

**실행 위치**: `~/Desktop/practice/uv-practice/myapp`

```bash
uv run main.py     # 프로젝트의 가상환경으로 main.py 실행
ls -la             # .venv 디렉토리가 생겼는지 확인
```

**정상 결과**

```text
Using CPython 3.14.10
Creating virtual environment at: .venv
Hello from myapp!
```

| 출력 | 뜻 |
|---|---|
| `Using CPython 3.14.10` | Python 3.14.10을 쓰겠다 (CPython은 공식 Python을 부르는 이름) |
| `Creating virtual environment at: .venv` | `.venv`가 없어서 가상환경을 새로 만든다 |
| `Hello from myapp!` | `main.py`가 실행된 결과 |

- `uv run`이 `.venv`가 없는 것을 보고 **먼저 만든 뒤** 실행했습니다.
- 한 번 더 `uv run main.py`를 실행하면 앞의 두 줄 없이 `Hello from myapp!`만 나옵니다. 이미 가상환경이 있기 때문입니다.

### 1-3. 패키지 추가하기

**이 단계에서 하는 일**: `requests` 패키지를 프로젝트에 추가하고, 그 기록이 파일에 남는 것을 확인합니다.

**실행 위치**: `~/Desktop/practice/uv-practice/myapp`

> `requests`는 인터넷(웹 사이트, API)에 요청을 보낼 때 쓰는 패키지입니다. Python에 기본으로 들어 있지 않아서, 가상환경에 설치되었는지 확인하기 좋습니다.

```bash
uv add requests        # requests 패키지 추가 (기록 + 설치를 한 번에)
cat pyproject.toml     # dependencies에 requests가 기록되었는지 확인
ls -la                 # uv.lock 파일이 새로 생겼는지 확인
uv tree                # 설치된 패키지의 관계를 나무 모양으로 보기
```

**정상 결과** (실습 결과, 2026-11-26)

```text
❯ uv add requests
Resolved 6 packages in 70ms
Installed 5 packages in 3ms
 + certifi==2026.11.20
 + charset-normalizer==3.5.3
 + idna==3.20
 + requests==2.34.2
 + urllib3==2.8.0

❯ cat pyproject.toml
[project]
name = "myapp"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.14"
dependencies = [
    "requests>=2.34.2",
]

❯ ls -al
drwxr-xr-x@ 10 hsw  staff    320 11월 26 17:21 .
drwxr-xr-x@  3 hsw  staff     96 11월 26 17:21 ..
drwxr-xr-x@ 10 hsw  staff    320 11월 26 17:17 .git
-rw-r--r--@  1 hsw  staff    109 11월 26 17:16 .gitignore
-rw-r--r--@  1 hsw  staff      5 11월 26 17:16 .python-version
drwxr-xr-x@  8 hsw  staff    256 11월 26 17:21 .venv
-rw-r--r--@  1 hsw  staff     83 11월 26 17:16 main.py
-rw-r--r--@  1 hsw  staff    176 11월 26 17:21 pyproject.toml
-rw-r--r--@  1 hsw  staff      0 11월 26 17:16 README.md
-rw-r--r--@  1 hsw  staff  32578 11월 26 17:21 uv.lock

❯ uv tree
Resolved 6 packages in 3ms
myapp v0.1.0
└── requests v2.34.2
    ├── certifi v2026.11.20
    ├── charset-normalizer v3.5.3
    ├── idna v3.20
    └── urllib3 v2.8.0
```

- `pyproject.toml`(176바이트)과 `uv.lock`(32578바이트)이 17:21에 함께 바뀌었습니다. `uv add`가 두 파일에 기록한 것입니다.
- 프롬프트의 `on main ?6`은 Git 상태 표시입니다. `main` 브랜치이고, Git에 아직 올리지 않은 새 파일이 6개 있다는 뜻입니다.

| 출력 | 뜻 |
|---|---|
| `Resolved 6 packages` | 필요한 패키지와 버전을 계산했다 (myapp 자신 포함 6개) |
| `Installed 5 packages` | 실제로 5개를 설치했다 |
| `+ requests==2.34.2` | `+`는 새로 설치, `==` 뒤는 설치된 버전 |
| `"requests>=2.34.2"` | 2.34.2 **이상**의 버전이 필요하다는 기록 |

| 확인할 것 | 뜻 |
|---|---|
| `pyproject.toml`의 `dependencies` | `requests`가 **자동으로 기록됨** |
| `uv.lock` 파일이 커짐 | 정확한 버전이 기록됨. 1-2의 `uv run` 때 `myapp`만 적힌 작은 파일(125바이트)로 먼저 생겼다가, 패키지 정보가 더해져 32578바이트가 됨 |
| `uv tree` | `requests`가 쓰는 패키지 4개가 함께 설치됨 |

- `requests` 하나만 추가했는데 5개가 설치된 이유는, `requests`가 동작하려면 다른 패키지 4개가 필요하기 때문입니다. 이런 패키지를 **의존 패키지**라고 합니다.
- **무엇을 설치했는지 파일에 남는 것**이 프로젝트 방식의 가장 큰 장점입니다. 나중에 다른 PC에서도 똑같이 설치할 수 있습니다.

### 1-4. 코드에서 패키지 써 보기

**이 단계에서 하는 일**: 설치한 `requests`를 코드에서 불러와 보고, **가상환경 안과 밖에서 실행했을 때의 차이**를 확인합니다.

**실행 위치**: `~/Desktop/practice/uv-practice/myapp`

`main.py`를 편집기로 열어 아래처럼 바꿉니다.

```bash
code main.py     # VSCode로 main.py 열기
```

```python
import sys          # Python 실행 정보를 알려 주는 기본 모듈

import requests     # 방금 설치한 패키지 불러오기


def main():
    print("Python:", sys.version.split()[0])       # 지금 실행 중인 Python 버전
    print("가상환경:", sys.prefix)                   # 지금 Python이 기준으로 삼는 디렉토리
    print("requests:", requests.__version__)       # 불러온 requests의 버전


if __name__ == "__main__":
    main()
```

- `sys.prefix`: 지금 실행 중인 Python의 기준 디렉토리입니다. 가상환경 안에서 실행하면 `.venv` 디렉토리가 나옵니다.

저장한 뒤 두 가지 방법으로 실행합니다.

```bash
uv run main.py     # 가상환경 안에서 실행
python3 main.py    # 가상환경 밖에서 실행 (일부러 오류를 내 보는 것)
```

**정상 결과** (실습 결과, 2026-11-26)

```text
❯ uv run main.py
Python: 3.14.10
가상환경: /Users/hsw/Desktop/practice/uv-practice/myapp/.venv
requests: 2.34.2

❯ python3 main.py
Traceback (most recent call last):
  File "/Users/hsw/Desktop/practice/uv-practice/myapp/main.py", line 3, in <module>
    import requests
ModuleNotFoundError: No module named 'requests'
```

- `Traceback`은 오류가 어디서 났는지 알려 주는 안내입니다. **아래에서 위로** 읽습니다.
  - 맨 아래 줄: 무슨 오류인지 (`requests`라는 모듈을 찾을 수 없음)
  - 그 위: 어느 파일 몇 번째 줄에서 났는지 (`main.py` 3번째 줄 `import requests`)

- `uv run`은 `.venv`에서 실행해서 `requests`를 찾습니다.
- `python3`로 바로 실행하면 가상환경 **밖**이라 `requests`가 없습니다. `ModuleNotFoundError`는 "그런 모듈(패키지)을 찾을 수 없다"는 오류입니다.
- **이 오류가 나는 것이 정상입니다.** 패키지가 가상환경 안에만 설치되었다는 증거입니다.
- **"패키지를 설치했는데 import가 안 된다"는 문제의 대표적인 원인**이 바로 이것입니다. 이럴 때는 `uv run`으로 실행했는지 먼저 확인합니다.

### 1-5. 테스트 도구 추가하고 테스트하기

**이 단계에서 하는 일**: 테스트 도구 `pytest`를 설치하고, 가상환경이 제대로 동작하는지 **코드로 자동 검사**합니다.

**실행 위치**: `~/Desktop/practice/uv-practice/myapp`

> **테스트**란 "내 코드가 기대한 대로 동작하는지" 자동으로 확인하는 코드입니다. `pytest`는 Python에서 가장 많이 쓰는 테스트 도구입니다.

`pytest`는 개발할 때만 필요하고 실제 프로그램 실행에는 필요 없으므로 `--dev`로 추가합니다.

```bash
uv add --dev pytest        # 개발용 패키지로 pytest 추가
mkdir -p tests             # 테스트 코드를 넣을 디렉토리 만들기
code tests/test_env.py     # 테스트 파일 만들어 열기
```

`tests/test_env.py`에 아래 내용을 적고 저장합니다.

```python
import sys

import requests


def test_running_in_venv():
    # 가상환경 안에서 실행되면 sys.prefix가 .venv로 끝난다
    assert sys.prefix.endswith(".venv")


def test_requests_installed():
    # requests가 가상환경에 설치되어 있어야 한다
    assert requests.__version__
```

| 코드 | 뜻 |
|---|---|
| `test_`로 시작하는 파일과 함수 | pytest는 이름이 `test_`로 시작하는 것을 테스트로 찾아서 실행함 |
| `assert 조건` | "이 조건은 참이어야 한다". 거짓이면 테스트 실패 |
| `sys.prefix.endswith(".venv")` | 기준 디렉토리 이름이 `.venv`로 끝나는가 → 가상환경 안인가 |
| `requests.__version__` | 버전 정보가 있는가 → `requests`가 설치되어 있는가 |

```bash
uv run pytest -v     # 가상환경 안에서 테스트 실행 (-v: 테스트마다 결과를 자세히 보여 줌)
```

**정상 결과** (실습 결과, 2026-11-26)

```text
❯ uv run pytest -v
======================== test session starts =========================
platform darwin -- Python 3.14.10, pytest-9.2.0, pluggy-1.7.0 -- /Users/hsw/Desktop/practice/uv-practice/myapp/.venv/bin/python
cachedir: .pytest_cache
rootdir: /Users/hsw/Desktop/practice/uv-practice/myapp
configfile: pyproject.toml
collected 2 items

tests/test_env.py::test_running_in_venv PASSED                  [ 50%]
tests/test_env.py::test_requests_installed PASSED               [100%]

========================= 2 passed in 0.04s ==========================
```

| 출력 | 뜻 |
|---|---|
| `platform darwin -- Python 3.14.10, pytest-9.2.0` | macOS(darwin)에서 Python 3.14.10, pytest 9.2.0으로 실행 |
| `-- .../myapp/.venv/bin/python` | **가상환경의 Python**으로 테스트를 실행함 |
| `cachedir: .pytest_cache` | pytest가 실행 기록을 저장하는 디렉토리. 새로 생기지만 지워도 됨 |
| `rootdir`, `configfile: pyproject.toml` | 프로젝트 기준 디렉토리와, pytest가 읽은 설정 파일 |
| `collected 2 items` | `test_`로 시작하는 테스트 함수 2개를 찾음 |
| `[ 50%]`, `[100%]` | 전체 테스트 중 몇 %까지 진행했는지 |
| `2 passed in 0.04s` | 2개 모두 통과, 0.04초 걸림 |

- `PASSED`는 통과, `FAILED`는 실패입니다.
- 두 테스트가 모두 통과하면 **가상환경이 제대로 동작한다**는 뜻입니다.
- `pyproject.toml`을 열어 보면 `[dependency-groups]`의 `dev` 아래에 `pytest`가 따로 기록된 것을 볼 수 있습니다. 일반 패키지(`dependencies`)와 구분해서 관리됩니다.

### 1-6. activate 방식으로도 해 보기

**이 단계에서 하는 일**: `uv run`을 쓰지 않고, 가상환경을 직접 켜서(activate) 같은 결과가 나오는지 확인합니다.

**실행 위치**: `~/Desktop/practice/uv-practice/myapp`

> **activate**는 "지금 터미널에서는 이 가상환경의 Python을 먼저 쓰겠다"고 설정하는 것입니다. 예전부터 쓰던 방식이라 다른 문서나 팀에서 자주 보게 됩니다.

```bash
source .venv/bin/activate      # 가상환경 켜기: PATH 맨 앞에 .venv/bin을 넣음
echo $VIRTUAL_ENV              # activate 상태 확인 → 가상환경 경로가 나오면 켜진 것, 빈 줄이면 꺼진 것
which python                   # 지금 실행될 python의 위치 확인 → .venv/bin/python이어야 함
python main.py                 # uv run 없이 실행
pytest -v                      # uv run 없이 테스트
deactivate                     # 가상환경 끄기: PATH를 원래대로 되돌림
```

**정상 결과** (실습 결과, 2026-11-26)

```text
 ~/Desktop/practice/uv-practice/myapp │ on main ?7                     myapp  │ at 18:02:15
❯ python main.py
Python: 3.14.10
가상환경: /Users/hsw/Desktop/practice/uv-practice/myapp/.venv
requests: 2.34.2

❯ pytest -v
platform darwin -- Python 3.14.10, pytest-9.2.0, pluggy-1.7.0 -- /Users/hsw/Desktop/practice/uv-practice/myapp/.venv/bin/python
collected 2 items

tests/test_env.py::test_running_in_venv PASSED                  [ 50%]
tests/test_env.py::test_requests_installed PASSED               [100%]

========================= 2 passed in 0.03s ==========================

❯ deactivate
```

- 프롬프트 오른쪽에 **`myapp`**이 표시되어 activate 상태인 것을 알 수 있습니다.
- `uv run` 없이 `python`, `pytest`만 입력했는데 1-4, 1-5와 **같은 결과**가 나왔습니다.
- `pytest` 출력의 일부 줄(`cachedir`, `rootdir`, `configfile`)은 1-5와 같아서 줄였습니다.

- 둘 다 **같은 `.venv`**를 쓰므로 결과가 같습니다.
- activate하면 `uv run`을 붙이지 않아도 됩니다. 대신 **새 터미널을 열 때마다 다시 activate**해야 합니다.
- 이 맥북의 프롬프트 테마(Powerlevel10k)는 가상환경이 켜지면 이름(`myapp`)을 프롬프트 **오른쪽**에 표시합니다. 표시가 사라지면 꺼진 것입니다.

| 방식 | 장점 | 단점 |
|---|---|---|
| `uv run` | 켜고 끌 필요 없음. 패키지도 자동으로 맞춰 줌 | 명령마다 `uv run`을 붙여야 함 |
| activate | 명령이 짧음 | 켜는 것을 잊기 쉬움. 패키지를 바꾸면 `uv sync`를 직접 해야 함 |

---

## 실습 2. 가상환경 지우고 다시 만들기

가상환경은 **언제든 지우고 다시 만들 수 있다**는 것을 확인합니다. 가상환경이 이상해졌을 때 가장 확실한 해결 방법이기도 합니다.

### 2-1. 지우고 실행하기

**이 단계에서 하는 일**: `.venv`를 지운 뒤 실행해서, uv가 똑같이 다시 만드는 것을 봅니다.

**실행 위치**: `~/Desktop/practice/uv-practice/myapp` (⚠️ `rm -rf .venv` 전에 `pwd`로 꼭 확인)

```bash
rm -rf .venv       # 가상환경 디렉토리 지우기
uv run main.py     # 실행 → .venv가 없으니 다시 만든 뒤 실행
```

- `rm -rf`: 디렉토리와 안의 내용을 **확인 없이** 지웁니다. 휴지통을 거치지 않으니 지울 이름(`.venv`)을 정확히 입력했는지 꼭 확인합니다.

**정상 결과** (실습 결과, 2026-11-26)

```text
❯ rm -rf .venv

❯ uv run main.py
Using CPython 3.14.10
Creating virtual environment at: .venv
Installed 10 packages in 17ms
Python: 3.14.10
가상환경: /Users/hsw/Desktop/practice/uv-practice/myapp/.venv
requests: 2.34.2
```

- `.venv`를 지워도 `uv run`이 `uv.lock`을 보고 **똑같은 패키지로 다시 만든 뒤** 실행했습니다.
- `requests`와 의존 패키지 5개, `pytest`(개발용)와 의존 패키지 5개를 합쳐 **10개**가 설치되었습니다.
- `rm -rf`는 성공하면 아무 메시지도 출력하지 않습니다.
- 패키지를 다시 내려받지 않고 uv 캐시에서 가져오기 때문에 몇 초 안에 끝납니다.

### 2-2. `uv sync`로 다시 만들기

**이 단계에서 하는 일**: 실행하지 않고 **환경만** 다시 만듭니다. 다른 사람의 프로젝트를 내려받았을 때 가장 먼저 하는 작업입니다.

**실행 위치**: `~/Desktop/practice/uv-practice/myapp`

```bash
rm -rf .venv         # 가상환경 디렉토리 지우기
uv sync              # uv.lock에 적힌 대로 가상환경 만들고 패키지 설치
uv run pytest -v     # 테스트로 잘 만들어졌는지 확인
```

**정상 결과**

```text
Using CPython 3.14.10
Creating virtual environment at: .venv
Installed 10 packages in ...
 + certifi==2026.11.20
 + charset-normalizer==3.5.3
 + idna==3.20
 + iniconfig==2.3.1
 + packaging==26.4
 + pluggy==1.7.0
 + pygments==2.21.0
 + pytest==9.2.0
 + requests==2.34.2
 + urllib3==2.8.0

2 passed in 0.40s
```

- `pyproject.toml`과 `uv.lock`만 있으면 `.venv`를 **똑같이** 되살릴 수 있습니다.
- 그래서 `.venv`는 Git에 올리지 않고, 이 두 파일만 올립니다.

| `uv run` | `uv sync` |
|---|---|
| 환경을 맞추고 **명령까지 실행** | 환경만 맞추고 끝 |
| 평소 개발할 때 | 프로젝트를 처음 받았을 때, 환경만 준비할 때 |

---

## 실습 3. 개발용 패키지 빼고 설치하기

**이 단계에서 하는 일**: 운영 서버처럼 **개발용 패키지(pytest)를 빼고** 설치해 봅니다.

**실행 위치**: `~/Desktop/practice/uv-practice/myapp`

> 운영 서버는 프로그램을 실제로 돌리는 곳이라 테스트 도구가 필요 없습니다. 필요 없는 패키지를 빼면 설치가 빠르고, 보안상으로도 더 안전합니다.

```bash
uv sync --no-dev                              # 개발용 패키지를 빼고 환경 맞추기
uv run --no-sync python -c "import pytest"    # pytest가 빠졌는지 확인 → 오류가 나야 정상
uv run --no-sync main.py                      # 프로그램은 그대로 실행되는지 확인
```

| 옵션 | 뜻 |
|---|---|
| `--no-dev` | `--dev`로 추가한 패키지를 빼고 설치합니다. 이미 설치되어 있으면 지웁니다 |
| `--no-sync` | `uv run`이 환경을 다시 맞추지 않게 합니다. 이 옵션이 없으면 `uv run`이 `pytest`를 다시 설치해 버립니다 |
| `python -c "코드"` | 파일 없이 따옴표 안의 코드를 바로 실행합니다 |

**정상 결과**

```text
Uninstalled 5 packages in ...
 - iniconfig==2.3.1
 - packaging==26.4
 - pluggy==1.7.0
 - pygments==2.21.0
 - pytest==9.2.0

ModuleNotFoundError: No module named 'pytest'

Python: 3.14.10
가상환경: /Users/hsw/Desktop/practice/uv-practice/myapp/.venv
requests: 2.34.2
```

- `-`는 지운 패키지입니다. `pytest`와 pytest가 쓰던 패키지 4개가 함께 빠졌습니다.
- `pytest`는 빠졌고, 프로그램 실행에 필요한 `requests`는 남아 있어서 `main.py`는 그대로 실행됩니다.
- 운영 서버에서는 `uv sync --locked --no-dev`처럼 `--locked`까지 붙여 `uv.lock`과 정확히 같은 버전만 설치합니다.

다시 개발 환경으로 돌아갑니다.

```bash
uv sync     # 개발용 패키지까지 다시 설치
```

---

## 실습 4. 정리

**이 단계에서 하는 일**: 실습에 쓴 디렉토리를 모두 지웁니다.

**실행 위치**: `~` (홈 디렉토리). 지울 디렉토리 안에 있으면 안 되므로 먼저 홈으로 이동합니다.

```bash
cd ~                     # 홈 디렉토리로 이동 (지울 디렉토리 안에 있으면 안 되므로)
rm -rf ~/Desktop/practice/uv-practice     # 실습 디렉토리 통째로 지우기
ls -d ~/Desktop/practice/uv-practice      # 지워졌는지 확인 → 없다는 메시지가 나와야 정상
```

**정상 결과**

```text
ls: /Users/hsw/Desktop/practice/uv-practice: No such file or directory
```

- 실습 디렉토리를 지우면 가상환경, 프로젝트, Git 저장소가 모두 사라집니다.
- 내려받은 패키지는 uv 캐시(`~/.cache/uv`)에 남아 있어서 다음에 같은 패키지를 설치할 때 빠릅니다.

---

## 실습 완료 확인

- [ ] 준비
- [ ] 실습 1. uv 프로젝트로 가상환경 쓰기 (`uv init`, `uv add`, `uv run`, pytest, activate)
- [ ] 실습 2. 가상환경 지우고 다시 만들기 (`uv run`, `uv sync`)
- [ ] 실습 3. 개발용 패키지 빼고 설치하기 (`uv sync --no-dev`)
- [ ] 실습 4. 정리

## 실습으로 확인한 것

| 확인한 사실 | 실습 |
|---|---|
| `uv run`은 `.venv`가 없으면 자동으로 만든다 | 1-2 |
| 프로젝트 방식은 설치한 패키지를 파일에 기록한다 | 1-3 |
| 패키지 하나를 설치하면 의존 패키지도 함께 설치된다 | 1-3 |
| 어떤 `python`으로 실행했는지가 가상환경을 결정한다 | 1-4 |
| 패키지는 가상환경 안에만 설치된다 | 1-4 |
| `uv run`과 activate는 같은 `.venv`를 쓴다 | 1-6 |
| `.venv`는 지워도 `uv.lock`으로 똑같이 되살릴 수 있다 | 2-1, 2-2 |
| 개발용 패키지는 빼고 설치할 수 있다 | 3 |

## 도움말 (인터넷 없이)

```bash
uv init --help     # uv init의 옵션 보기
uv add --help      # uv add의 옵션 보기
uv sync --help     # uv sync의 옵션 보기
uv run --help      # uv run의 옵션 보기
```
