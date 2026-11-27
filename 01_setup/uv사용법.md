# uv 사용법

> uv로 Python 프로젝트를 만들고, 패키지를 관리하고, 실행하는 방법을 정리한 문서입니다.
> 개념은 [가상환경이란.md](가상환경이란.md)를 먼저 읽으면 이해가 쉽습니다.
>
> **기준 버전**: uv 0.13.10 (명령이나 옵션은 버전에 따라 바뀔 수 있으니 `--help`로 확인합니다)

## 목차

1. [uv 명령 한눈에 보기](#1-uv-명령-한눈에-보기)
2. [프로젝트 만들기: uv init](#2-프로젝트-만들기-uv-init)
3. [패키지 추가와 삭제: uv add, uv remove](#3-패키지-추가와-삭제-uv-add-uv-remove)
4. [실행하기: uv run](#4-실행하기-uv-run)
5. [환경 맞추기: uv sync, uv lock](#5-환경-맞추기-uv-sync-uv-lock)
6. [패키지 확인과 업데이트](#6-패키지-확인과-업데이트)
7. [Python 버전 관리: uv python](#7-python-버전-관리-uv-python)
8. [CLI 도구 설치: uv tool, uvx](#8-cli-도구-설치-uv-tool-uvx)
9. [파일 하나짜리 스크립트](#9-파일-하나짜리-스크립트)
10. [pip 방식으로 쓰기: uv pip, uv venv](#10-pip-방식으로-쓰기-uv-pip-uv-venv)
11. [상황별 작업 순서](#11-상황별-작업-순서)
12. [자주 겪는 문제](#12-자주-겪는-문제)
13. [명령 요약표](#13-명령-요약표)

---

## 1. uv 명령 한눈에 보기

uv 명령은 하는 일에 따라 크게 다섯 묶음으로 나뉩니다.

| 묶음 | 주요 명령 | 하는 일 |
|---|---|---|
| **프로젝트** | `init`, `add`, `remove`, `sync`, `lock`, `run`, `tree`, `export` | 프로젝트를 만들고 패키지를 관리하고 실행 |
| **Python** | `python install`, `python list`, `python pin` | Python 버전 설치와 선택 |
| **도구** | `tool install`, `tool list`, `uvx` | `ruff`, `httpie` 같은 CLI 도구 설치와 실행 |
| **pip 호환** | `venv`, `pip install`, `pip list` | 예전 `venv` + `pip` 방식 그대로 쓰기 |
| **관리** | `cache clean`, `self update` | 캐시 정리, uv 업데이트 |

**처음에는 "프로젝트" 묶음만 익히면 됩니다.** 대부분의 작업이 `init` → `add` → `run` 세 명령으로 끝납니다.

---

## 2. 프로젝트 만들기: `uv init`

```bash
uv init myproject
cd myproject
```

- `myproject` 폴더를 만들고, 그 안에 프로젝트 기본 파일을 만듭니다.
- 이미 있는 폴더에서 `uv init`(이름 없이)을 실행하면 지금 폴더를 프로젝트로 만듭니다.

**만들어지는 파일**

```text
myproject/
├── .git/              ← Git 저장소 (이미 Git 저장소 안이면 만들지 않음)
├── .gitignore         ← .venv 등을 Git에서 제외하는 설정
├── .python-version    ← 이 프로젝트가 쓸 Python 버전 (예: 3.14)
├── README.md
├── main.py            ← 예제 코드
└── pyproject.toml     ← 프로젝트 정보와 필요한 패키지 목록
```

`.venv`와 `uv.lock`은 아직 없습니다. 처음 `uv add`, `uv sync`, `uv run`을 실행할 때 자동으로 만들어집니다.

**`pyproject.toml` 예시**

```toml
[project]
name = "myproject"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.14"
dependencies = []
```

| 항목 | 뜻 |
|---|---|
| `name`, `version` | 프로젝트 이름과 버전 |
| `requires-python` | 이 프로젝트를 실행할 수 있는 Python 버전 |
| `dependencies` | 필요한 패키지 목록. `uv add`로 추가하면 여기에 기록됨 |

**자주 쓰는 옵션**

| 옵션 | 뜻 |
|---|---|
| `--python 3.13` | 다른 Python 버전으로 프로젝트를 만듦 |
| `--no-git` | Git 저장소를 만들지 않음 |
| `--app` | 실행하는 프로그램용 (기본값) |
| `--lib` | 다른 프로젝트에서 가져다 쓰는 라이브러리용. `src/` 폴더 구조로 만듦 |

---

## 3. 패키지 추가와 삭제: `uv add`, `uv remove`

### 패키지 추가

```bash
uv add requests
```

이 명령 하나가 세 가지 일을 합니다.

1. `pyproject.toml`의 `dependencies`에 `requests`를 기록합니다.
2. 정확한 버전을 정해 `uv.lock`에 기록합니다.
3. `.venv`에 실제로 설치합니다. (`.venv`가 없으면 먼저 만듦)

```toml
dependencies = [
    "requests>=2.32.5",
]
```

**버전을 지정해서 추가**

```bash
uv add "django>=5.2,<6"     # 5.2 이상 6 미만
uv add "fastapi==0.120.0"   # 정확히 이 버전
```

- `>=`, `<` 같은 기호가 셸에서 다르게 해석되지 않도록 **따옴표로 감쌉니다.**

### 개발할 때만 쓰는 패키지 추가

```bash
uv add --dev pytest ruff
```

- 테스트 도구처럼 **개발할 때만 필요하고 운영 서버에는 필요 없는** 패키지입니다.
- `pyproject.toml`의 `[dependency-groups]`의 `dev`에 따로 기록됩니다.

```toml
[dependency-groups]
dev = [
    "pytest>=9.0.0",
    "ruff>=0.14.0",
]
```

### 패키지 삭제

```bash
uv remove requests
uv remove --dev pytest
```

- `pyproject.toml`, `uv.lock`, `.venv`에서 모두 지웁니다.

> ⚠️ 프로젝트 안에서는 `pip install`을 쓰지 않습니다. `pip install`은 `.venv`에 설치만 하고 `pyproject.toml`에 기록하지 않아서, 다른 PC에서 같은 환경을 만들 수 없게 됩니다.

---

## 4. 실행하기: `uv run`

```bash
uv run main.py
uv run python main.py      # 위와 같음
```

`uv run`은 실행하기 전에 이 일들을 자동으로 합니다.

1. `.venv`가 없으면 만듭니다.
2. 설치된 패키지가 `uv.lock`과 다르면 맞춥니다.
3. `.venv`의 Python으로 명령을 실행합니다.

그래서 **`source .venv/bin/activate`를 하지 않아도** 프로젝트 환경에서 실행됩니다.

**Python 외의 명령도 실행할 수 있습니다**

```bash
uv run pytest              # 테스트 실행 (.venv에 설치된 pytest)
uv run ruff check .        # 코드 검사
uv run python              # 프로젝트 환경의 Python 대화형 모드
uv run python -c "import requests; print(requests.__version__)"
```

**activate 방식과 비교**

| 방식 | 명령 | 특징 |
|---|---|---|
| `uv run` | `uv run main.py` | 매번 환경을 자동으로 맞춤. **권장** |
| activate | `source .venv/bin/activate` 후 `python main.py` | 명령이 짧음. 대신 패키지를 바꾼 뒤 `uv sync`를 직접 해야 함 |

둘 다 같은 `.venv`를 쓰므로 섞어 써도 됩니다.

---

## 5. 환경 맞추기: `uv sync`, `uv lock`

### `uv sync`: `.venv`를 `uv.lock`에 맞추기

```bash
uv sync
```

- `uv.lock`에 적힌 패키지를 `.venv`에 정확히 설치합니다.
- `uv.lock`에 없는 패키지가 `.venv`에 있으면 지웁니다.
- **다른 사람의 프로젝트를 내려받았을 때**, 또는 `.venv`를 지우고 다시 만들 때 씁니다.

| 옵션 | 뜻 |
|---|---|
| `--no-dev` | 개발용 패키지(`--dev`로 추가한 것)는 빼고 설치. **운영 서버에서** 씀 |
| `--locked` | `uv.lock`이 `pyproject.toml`과 맞지 않으면 오류로 멈춤. CI에서 씀 |
| `--frozen` | `uv.lock`을 고치지 않고 그대로 설치 |

### `uv lock`: `uv.lock`만 다시 만들기

```bash
uv lock
```

- `pyproject.toml`을 직접 고쳤을 때 `uv.lock`을 다시 계산합니다.
- `.venv`에는 설치하지 않습니다. 설치까지 하려면 `uv sync`를 이어서 실행합니다.
- 보통은 `uv add`, `uv run`, `uv sync`가 알아서 해 주므로 직접 쓸 일은 많지 않습니다.

### 세 파일의 관계

```text
pyproject.toml  ──(uv lock)──>  uv.lock  ──(uv sync)──>  .venv
"무엇이 필요한가"              "정확히 어떤 버전인가"      "실제로 설치된 것"
```

| 파일 | 누가 고치나 | Git에 올리나 |
|---|---|---|
| `pyproject.toml` | 사람 (또는 `uv add`, `uv remove`) | 올림 |
| `uv.lock` | uv가 자동으로. **직접 고치지 않음** | 올림 |
| `.venv/` | uv가 자동으로 | 올리지 않음 |

---

## 6. 패키지 확인과 업데이트

### 설치된 패키지 보기

```bash
uv tree            # 패키지와 그 패키지가 필요로 하는 패키지를 나무 모양으로
uv pip list        # .venv에 설치된 패키지 목록
```

**`uv tree` 예시**

```text
myproject v0.1.0
└── requests v2.32.5
    ├── certifi v2025.x
    ├── charset-normalizer v3.x
    ├── idna v3.x
    └── urllib3 v2.x
```

- `requests` 하나만 추가했는데 네 개가 더 설치된 이유를 알 수 있습니다.

### 패키지 업데이트

```bash
uv lock --upgrade-package requests   # requests만 최신으로
uv lock --upgrade                    # 모든 패키지를 최신으로
uv sync                              # 바뀐 uv.lock을 .venv에 반영
```

- `pyproject.toml`에 적은 범위(`>=2.32.5` 등) 안에서 최신 버전으로 올립니다.
- 한꺼번에 올리면 어디서 문제가 생겼는지 찾기 어려우므로, **하나씩 올리는 것**을 권장합니다.

### `requirements.txt`로 내보내기

```bash
uv export -o requirements.txt
uv export --no-dev -o requirements.txt   # 개발용 패키지 제외
```

- uv를 쓰지 않는 곳(예: 폐쇄망 서버의 pip)에서 같은 패키지를 설치할 때 씁니다.

---

## 7. Python 버전 관리: `uv python`

```bash
uv python list                    # 설치할 수 있는 버전과 설치된 버전
uv python list --only-installed   # 설치된 버전만
uv python install 3.13            # 다른 버전 추가 설치
uv python uninstall 3.13          # 삭제
uv python find                    # 지금 쓸 Python 경로
uv python dir                     # Python 설치 폴더
```

### 프로젝트의 Python 버전 바꾸기

```bash
uv python pin 3.13
uv sync
```

- `.python-version` 파일을 `3.13`으로 바꿉니다.
- `uv sync`를 하면 `.venv`를 3.13으로 다시 만듭니다.
- `pyproject.toml`의 `requires-python`과 맞지 않으면 오류가 납니다. 그때는 `requires-python`도 함께 고칩니다.

---

## 8. CLI 도구 설치: `uv tool`, `uvx`

`ruff`, `httpie`, `pre-commit`처럼 **프로젝트와 상관없이 터미널에서 쓰는 도구**를 설치하는 방법입니다. 예전의 `pipx`와 같은 역할입니다.

### 설치해서 쓰기

```bash
uv tool install ruff
ruff --version

uv tool list              # 설치한 도구 목록
uv tool upgrade ruff      # 업데이트
uv tool uninstall ruff    # 삭제
```

- 도구마다 **전용 가상환경**을 따로 만들어 설치하므로 다른 프로젝트와 섞이지 않습니다.
- 도구는 `~/.local/share/uv/tools/`에, 실행 링크는 `~/.local/bin/`에 들어갑니다.

### 설치하지 않고 한 번만 쓰기

```bash
uvx ruff check .
uvx --from httpie http https://example.com
```

- `uvx`는 `uv tool run`의 줄임입니다. 임시로 내려받아 실행하고, 설치 목록에는 남기지 않습니다.
- 가끔 쓰는 도구에 좋습니다.

| 상황 | 방법 |
|---|---|
| 매일 쓰는 도구 | `uv tool install` |
| 가끔 한 번 쓰는 도구 | `uvx` |
| 프로젝트마다 버전을 맞춰야 하는 도구 (pytest, ruff) | `uv add --dev` 후 `uv run` |

---

## 9. 파일 하나짜리 스크립트

프로젝트를 만들 정도는 아닌 간단한 스크립트도 패키지를 쓸 수 있습니다.

```bash
uv add --script hello.py requests
uv run hello.py
```

`uv add --script`는 파일 맨 위에 필요한 패키지를 주석으로 적어 줍니다.

```python
# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "requests",
# ]
# ///

import requests
print(requests.get("https://example.com").status_code)
```

- `uv run hello.py`를 하면 uv가 이 주석을 읽고 **임시 환경**에 `requests`를 설치해 실행합니다.
- 파일 하나만 다른 사람에게 줘도 같은 방법으로 실행할 수 있습니다.

---

## 10. pip 방식으로 쓰기: `uv pip`, `uv venv`

예전 `venv` + `pip` 방식을 그대로 쓰면서 속도만 빠르게 하고 싶을 때 씁니다. `pyproject.toml` 없이 `requirements.txt`를 쓰는 기존 프로젝트에 맞습니다.

| 예전 방식 | uv 방식 |
|---|---|
| `python3 -m venv .venv` | `uv venv` |
| `pip install requests` | `uv pip install requests` |
| `pip install -r requirements.txt` | `uv pip install -r requirements.txt` |
| `pip freeze > requirements.txt` | `uv pip freeze > requirements.txt` |
| `pip list` | `uv pip list` |
| `pip uninstall requests` | `uv pip uninstall requests` |

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

> 새 프로젝트에서는 `uv add`, `uv sync`를 쓰는 **프로젝트 방식**을 권장합니다. `uv pip`은 `pyproject.toml`과 `uv.lock`에 기록하지 않습니다.

---

## 11. 상황별 작업 순서

### 새 프로젝트를 시작할 때

```bash
uv init myproject
cd myproject
uv add django
uv add --dev pytest ruff
uv run main.py
```

### 다른 사람의 프로젝트를 내려받았을 때

```bash
git clone <저장소 주소>
cd <프로젝트>
uv sync
uv run pytest
```

- `pyproject.toml`, `uv.lock`, `.python-version`만 있으면 `uv sync` 한 번으로 똑같은 환경이 만들어집니다. 필요한 Python 버전이 없으면 uv가 자동으로 내려받습니다.

### `.venv`가 이상할 때

```bash
rm -rf .venv
uv sync
```

### 운영 서버에 설치할 때

```bash
uv sync --locked --no-dev
uv run python main.py
```

- `--locked`: `uv.lock`과 정확히 같은 버전만 설치
- `--no-dev`: 테스트 도구 등 개발용 패키지 제외

### Git에 올릴 파일

| 올림 | 올리지 않음 |
|---|---|
| `pyproject.toml`, `uv.lock`, `.python-version`, 소스 코드 | `.venv/`, `__pycache__/` |

`uv init`이 만든 `.gitignore`에 `.venv`가 이미 들어 있습니다.

---

## 12. 자주 겪는 문제

### `error: No pyproject.toml found`

- **원인**: 프로젝트 폴더가 아닌 곳에서 `uv add`, `uv sync`를 실행했습니다.
- **해결**: `cd`로 프로젝트 폴더로 이동하거나, `uv init`으로 프로젝트를 먼저 만듭니다.

### 패키지를 추가했는데 `ModuleNotFoundError`가 나요

- **원인**: `.venv`가 아닌 다른 Python으로 실행했습니다. (예: `python3 main.py`)
- **해결**: `uv run main.py`로 실행합니다. VSCode라면 인터프리터를 프로젝트의 `.venv`로 선택합니다.

### `requires-python`과 Python 버전이 맞지 않는다는 오류

- **원인**: `.python-version`의 버전이 `pyproject.toml`의 `requires-python` 범위 밖입니다.
- **해결**: 둘 중 하나를 고쳐서 맞춥니다.

### 디스크 공간이 부족해요

```bash
uv cache dir     # 캐시 위치 (~/.cache/uv)
uv cache prune   # 쓰지 않는 캐시만 정리
uv cache clean   # 캐시 전체 삭제
```

- uv는 내려받은 패키지를 캐시에 보관해서, 다른 프로젝트에서 같은 패키지를 설치할 때 다시 받지 않습니다. 지워도 필요할 때 다시 받습니다.

---

## 13. 명령 요약표

| 하고 싶은 일 | 명령 |
|---|---|
| 프로젝트 만들기 | `uv init 이름` |
| 패키지 추가 | `uv add 패키지` |
| 개발용 패키지 추가 | `uv add --dev 패키지` |
| 패키지 삭제 | `uv remove 패키지` |
| 실행 | `uv run 파일.py` |
| 테스트 | `uv run pytest` |
| 환경 맞추기 | `uv sync` |
| 운영 서버 설치 | `uv sync --locked --no-dev` |
| 패키지 구조 보기 | `uv tree` |
| 패키지 하나 업데이트 | `uv lock --upgrade-package 패키지` 후 `uv sync` |
| requirements.txt 만들기 | `uv export -o requirements.txt` |
| Python 버전 바꾸기 | `uv python pin 버전` 후 `uv sync` |
| CLI 도구 설치 | `uv tool install 도구` |
| CLI 도구 한 번 실행 | `uvx 도구` |
| 캐시 정리 | `uv cache prune` |

## 도움말 (인터넷 없이)

```bash
uv help              # 전체 명령 목록
uv add --help        # 명령별 옵션
uv help add          # 명령별 자세한 설명
```
