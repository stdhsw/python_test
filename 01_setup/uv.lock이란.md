# uv.lock이란

> `uv.lock` 파일이 무엇이고 왜 필요한지 정리한 문서입니다.
> 예시는 [uv가상환경실습.md](uv가상환경실습.md)에서 만든 `myapp` 프로젝트의 실제 `uv.lock`입니다.

## 1. 한 줄 요약

**`uv.lock`은 이 프로젝트에 설치할 패키지의 "정확한 버전"을 모두 적어 둔 기록입니다.**

어느 PC에서, 언제 설치하든 **똑같은 버전**이 설치되게 해 줍니다.

---

## 2. 왜 필요한가

`pyproject.toml`에는 **범위**만 적힙니다.

```toml
dependencies = [
    "requests>=2.34.2",     # 2.34.2 "이상"이면 아무 버전이나 됨
]
```

범위만 있으면 이런 일이 생깁니다.

| 상황 | 설치되는 버전 |
|---|---|
| 오늘 내 맥북에서 설치 | requests 2.34.2 |
| 한 달 뒤 동료 PC에서 설치 | requests 2.35.0 (새 버전이 나옴) |
| 석 달 뒤 운영 서버에 설치 | requests 2.36.1 |

버전이 다르면 **내 PC에서는 되는데 서버에서는 안 되는** 문제가 생길 수 있습니다. 게다가 `requests`가 쓰는 의존 패키지(`urllib3` 등)는 `pyproject.toml`에 적혀 있지도 않아서 더 예측하기 어렵습니다.

`uv.lock`은 **실제로 설치한 버전을 의존 패키지까지 전부** 적어 둡니다. 그래서 언제 어디서 설치해도 똑같습니다.

| 파일 | 적는 내용 | 비유 |
|---|---|---|
| `pyproject.toml` | "requests 2.34.2 **이상**이 필요하다" | 장보기 목록: "우유 1L" |
| `uv.lock` | "requests **2.34.2**, urllib3 **2.8.0**, certifi **2026.11.20** ..." | 영수증: "OO우유 1L, 2,500원, 바코드 880..." |

---

## 3. 안에 무엇이 들어 있나

`myapp`의 `uv.lock`에는 **12개 패키지**가 적혀 있습니다. 주요 부분만 보면 이렇습니다.

### 파일 맨 위

```toml
version = 1
revision = 5
requires-python = ">=3.14"
```

- `version`, `revision`: `uv.lock` 파일 형식의 버전 (uv가 관리)
- `requires-python`: 이 기록이 맞는 Python 버전 범위

### 패키지 하나의 기록 (`requests`)

```toml
[[package]]
name = "requests"
version = "2.34.2"                                  # 정확한 버전
source = { registry = "https://pypi.org/simple" }   # 어디서 받았는지
dependencies = [                                    # 이 패키지가 필요로 하는 패키지
    { name = "certifi" },
    { name = "charset-normalizer" },
    { name = "idna" },
    { name = "urllib3" },
]
sdist = { url = "...", hash = "sha256:...", size = ... }
wheels = [
    { url = "...", hash = "sha256:...", size = ... },
]
```

| 항목 | 뜻 |
|---|---|
| `version` | **정확한 버전**. 범위가 아니라 하나로 고정됨 |
| `source` | 패키지를 받은 곳. `pypi.org`는 Python 공식 패키지 저장소 |
| `dependencies` | 이 패키지가 동작하려면 필요한 다른 패키지 |
| `sdist`, `wheels` | 설치 파일의 주소. `sdist`는 소스, `wheel`은 미리 빌드된 설치 파일 |
| `hash` | 설치 파일의 **지문**. 받은 파일이 기록과 다르면 설치를 거부함 (변조 방지) |

### 프로젝트 자신의 기록 (`myapp`)

```toml
[[package]]
name = "myapp"
version = "0.1.0"
source = { virtual = "." }
dependencies = [
    { name = "requests" },
]

[package.dev-dependencies]
dev = [
    { name = "pytest" },
]
```

- `myapp`이 직접 필요로 하는 패키지(`requests`)와 개발용 패키지(`pytest`)가 따로 적혀 있습니다.
- `source = { virtual = "." }`: `--no-package`로 만든 프로젝트라 자기 자신은 설치하지 않는다는 뜻입니다.

---

## 4. 모든 OS용 정보가 함께 들어 있다

`charset-normalizer`의 `wheels`를 보면 맥북용뿐 아니라 **다른 OS용 설치 파일도 모두** 적혀 있습니다.

```text
charset_normalizer-3.5.3-cp314-cp314-macosx_10_15_universal2.whl     ← macOS
charset_normalizer-3.5.3-cp314-cp314-manylinux..._x86_64.whl         ← Linux (Intel/AMD)
charset_normalizer-3.5.3-cp314-cp314-manylinux..._aarch64.whl        ← Linux (ARM)
charset_normalizer-3.5.3-cp314-cp314-win_amd64.whl                   ← Windows
```

그래서 **맥북에서 만든 `uv.lock` 하나로 Linux 서버나 Windows PC에서도** 같은 버전을 설치할 수 있습니다. 운영 서버가 Linux일 가능성이 높은 이 프로젝트에 중요한 특징입니다.

---

## 5. 언제 만들어지고 바뀌나

| 명령 | `uv.lock`에 하는 일 |
|---|---|
| `uv run`, `uv sync` (처음) | 없으면 **만듦** |
| `uv add 패키지` | 패키지와 의존 패키지를 **추가** |
| `uv remove 패키지` | 패키지를 **삭제** |
| `uv lock` | `pyproject.toml`을 보고 **다시 계산** |
| `uv lock --upgrade-package 패키지` | 그 패키지만 **새 버전으로** 바꿈 |
| `uv sync`, `uv run` (평소) | **읽기만** 하고, 적힌 대로 `.venv`에 설치 |

실습에서도 확인했습니다.
- 1-2의 `uv run`: 패키지 없이 `myapp`만 적힌 작은 파일(125바이트)로 **만들어짐**
- 1-3의 `uv add requests`: 패키지 정보가 더해져 32578바이트로 **커짐**
- 2-1의 `rm -rf .venv` 후 `uv run`: `uv.lock`을 **읽어서** 똑같은 10개 패키지를 다시 설치

---

## 6. 지켜야 할 것

| 규칙 | 이유 |
|---|---|
| **직접 고치지 않는다** | uv가 계산해서 만드는 파일. 직접 고치면 내용이 어긋남. 바꾸려면 `uv add`, `uv remove`, `uv lock`을 씀 |
| **Git에 올린다** | 다른 사람과 서버가 똑같은 버전을 설치하려면 이 파일이 있어야 함 |
| **`pyproject.toml`과 함께 커밋한다** | 둘이 짝이 맞아야 함. 하나만 바뀌면 `uv sync --locked`에서 오류가 남 |
| **운영 서버에서는 `--locked`로 설치한다** | `uv sync --locked`: `uv.lock`과 정확히 같은 버전만 설치하고, 어긋나면 멈춤 |

---

## 7. 다른 도구와 비교

다른 언어나 도구에도 같은 역할의 파일이 있습니다.

| 도구 | 범위를 적는 파일 | 정확한 버전을 적는 파일 |
|---|---|---|
| **uv** | `pyproject.toml` | **`uv.lock`** |
| pip | `requirements.in` (pip-tools) | `requirements.txt` (`pip freeze`) |
| Poetry | `pyproject.toml` | `poetry.lock` |
| Go | `go.mod` | `go.sum` |
| Node.js (npm) | `package.json` | `package-lock.json` |

Go를 쓰신다면 **`go.sum`과 같은 역할**이라고 생각하시면 됩니다.

---

## 8. 자주 쓰는 명령

```bash
uv lock                              # pyproject.toml을 보고 uv.lock 다시 만들기
uv lock --check                      # uv.lock이 pyproject.toml과 맞는지 확인만 하기
uv lock --upgrade-package requests   # requests만 새 버전으로
uv sync --locked                     # uv.lock과 정확히 같은 버전으로 설치 (어긋나면 오류)
uv export -o requirements.txt        # uv를 쓰지 않는 곳을 위해 requirements.txt로 내보내기
```

## 도움말 (인터넷 없이)

```bash
uv lock --help
uv sync --help
```
