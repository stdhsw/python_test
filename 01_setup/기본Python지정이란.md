# 기본 Python 지정이란

> uv로 Python을 설치할 때 `--default` 옵션으로 "기본 Python"을 지정하는 것이 무엇이고, 왜 필요한지 정리한 문서입니다.
> `01_환경구성하기.md`의 **1-7. 기본 Python 지정**을 고르기 전에 읽는 용도입니다.
> 먼저 [가상환경이란.md](가상환경이란.md)를 읽으면 이해가 쉽습니다.

## 목차

1. [한 줄 요약](#1-한-줄-요약)
2. [먼저 알아 둘 것: PATH](#2-먼저-알아-둘-것-path)
3. [--default가 하는 일](#3---default가-하는-일)
4. [무엇이 달라지는가](#4-무엇이-달라지는가)
5. [기본으로 지정할 때](#5-기본으로-지정할-때)
6. [기본으로 지정하지 않을 때](#6-기본으로-지정하지-않을-때)
7. [한눈에 비교](#7-한눈에-비교)
8. [추천](#8-추천)
9. [확인하고 되돌리는 방법](#9-확인하고-되돌리는-방법)

---

## 1. 한 줄 요약

**기본 Python 지정은 "가상환경 밖에서 `python3`, `python`을 입력했을 때 어떤 Python을 실행할지" 정하는 것입니다.**

프로젝트 안(가상환경, `uv run`)에서는 지정 여부와 관계없이 프로젝트의 Python이 실행됩니다.

---

## 2. 먼저 알아 둘 것: PATH

터미널에 `python3`를 입력하면, 셸은 **PATH에 적힌 폴더를 앞에서부터 차례로** 뒤져서 처음 찾은 `python3`를 실행합니다.

```bash
echo $PATH | tr ':' '\n'
```

이 맥북의 PATH 앞부분은 대략 이런 순서입니다.

```text
/Users/사용자/.local/bin      ← ~/.zshrc 134행에서 추가 (가장 먼저 찾음)
/opt/homebrew/bin             ← Homebrew
/usr/local/bin
/usr/bin                      ← 시스템 Python(/usr/bin/python3)이 있는 곳
...
```

그래서 **`~/.local/bin`에 `python3`가 있으면 그것이 실행되고, 없으면 `/usr/bin/python3`(시스템 Python 3.9)가 실행됩니다.** 기본 Python 지정은 바로 이 `~/.local/bin`에 `python3`를 두느냐 마느냐의 문제입니다.

```bash
which -a python3    # PATH에서 찾은 모든 python3. 맨 위가 실제로 실행되는 것
```

---

## 3. `--default`가 하는 일

### 지정하지 않을 때

```bash
uv python install 3.14
```

`~/.local/bin`에 **버전이 붙은 링크 하나**만 만듭니다.

```text
~/.local/bin/python3.14
```

### 지정할 때

```bash
uv python install 3.14 --default
```

**버전 없는 링크 두 개가 더** 생깁니다.

```text
~/.local/bin/python3.14
~/.local/bin/python3     ← 추가
~/.local/bin/python      ← 추가
```

세 링크 모두 같은 Python(`~/.local/share/uv/python/` 안의 3.14)을 가리킵니다. **Python을 하나 더 설치하는 것이 아니라, 부르는 이름을 늘리는 것**입니다.

> uv 버전에 따라 `--default`가 미리보기(preview) 기능일 수 있습니다. 오류가 나면 `uv python install --help`로 옵션을 확인합니다.

---

## 4. 무엇이 달라지는가

| 입력한 명령 | 기본으로 지정함 | 지정하지 않음 |
|---|---|---|
| `python3` (가상환경 밖) | **uv의 3.14** | **시스템 3.9** |
| `python` (가상환경 밖) | **uv의 3.14** | **없음** (`command not found`) |
| `python3.14` | uv의 3.14 | uv의 3.14 |
| `uv run python` | 프로젝트 Python (프로젝트 밖에서는 uv의 3.14) | 같음 |
| 가상환경 안의 `python` | 프로젝트 Python | 같음 |

**핵심**: 차이는 **가상환경 밖에서 `python3`, `python`을 입력할 때만** 생깁니다.

---

## 5. 기본으로 지정할 때

### 좋은 점

| 상황 | 결과 |
|---|---|
| 터미널에서 간단히 계산하거나 문법을 확인할 때 | `python3`만 입력하면 최신 3.14가 열림 |
| 책이나 인터넷 예제를 따라 할 때 | `python3 파일.py`, `python 파일.py`가 그대로 동작함 |
| 첫 줄이 `#!/usr/bin/env python3`인 스크립트를 실행할 때 | 3.9가 아니라 3.14로 실행됨 |
| `python` 명령을 찾는 다른 도구를 쓸 때 | `python`이 있어서 오류가 나지 않음 |

### 주의할 점

**1. 전역에 패키지를 설치하고 싶어집니다**

`python3`가 최신 버전이라 "여기에 설치해서 쓰자"는 유혹이 생깁니다.

```bash
python3 -m pip install requests   # ← 가상환경 밖에서는 하지 않음
```

초기화 때 `~/Library/Python/3.9`에 패키지 40개(95MB)가 쌓여 있던 것이 바로 이렇게 생긴 것입니다.
uv가 설치한 Python은 전역 설치를 막도록 표시되어 있을 수 있지만(PEP 668), 옵션으로 우회할 수 있으므로 **"가상환경 밖에서 pip install 하지 않는다"는 원칙**을 스스로 지켜야 합니다.

**2. 시스템 Python과 헷갈릴 수 있습니다**

macOS 관련 자료에서 말하는 `python3`는 보통 시스템 Python입니다. 이 맥북에서는 `python3`가 uv의 Python이 되므로, 헷갈릴 때는 `which -a python3`로 확인합니다.

---

## 6. 기본으로 지정하지 않을 때

### 좋은 점

| 상황 | 결과 |
|---|---|
| 전역 설치 실수 | `python3`가 오래된 시스템 3.9라 "여기 설치하면 안 되겠다"는 감각이 생김 |
| 습관 | 무엇을 하든 `uv run`이나 가상환경으로 실행하는 습관이 자연스럽게 듦 |
| 시스템 영향 | `python3`가 macOS 기본 그대로라, 시스템 Python을 기대하는 도구와 부딪히지 않음 |

### 불편한 점

**1. 실수로 3.9로 실행할 수 있습니다**

```bash
python3 main.py    # uv run을 빼먹으면 시스템 3.9로 실행됨
```

3.10 이후 문법을 쓴 코드는 3.9에서 오류가 납니다. 오류 메시지만으로는 원인이 **버전 차이**라는 것을 알기 어렵습니다.

| 3.10 이후 문법 예 | 3.9에서 |
|---|---|
| `match` 문 | `SyntaxError` |
| `def f(x: int \| None)` 타입 표기 | `TypeError` |

**2. 간단한 확인도 길게 입력해야 합니다**

```bash
uv run python      # 또는
python3.14
```

**3. `python` 명령이 없습니다**

`python 파일.py`로 적힌 예제는 `command not found: python`이 나옵니다.

---

## 7. 한눈에 비교

| 항목 | 기본으로 지정함 | 지정하지 않음 |
|---|---|---|
| 가상환경 밖 `python3` | uv 3.14 | 시스템 3.9 |
| 가상환경 밖 `python` | uv 3.14 | 없음 |
| 프로젝트 안 | 같음 | 같음 |
| 간단한 확인 | 편함 | `uv run python` 필요 |
| 예제 따라 하기 | 그대로 됨 | `python`을 바꿔 입력해야 할 때가 있음 |
| 전역 설치 실수 위험 | **조금 높음** | 낮음 |
| 오래된 버전으로 잘못 실행할 위험 | 낮음 | **조금 높음** (3.9) |
| `uv run` 습관 | 의식해서 들여야 함 | 자연스럽게 듦 |

---

## 8. 추천

**기본으로 지정하는 것**을 추천합니다.

- 시스템 Python 3.9는 **지원이 끝난 버전**입니다. 실수로 3.9로 실행되는 쪽이, 전역 설치 실수보다 원인을 찾기 더 어렵습니다.
- 전역 설치 실수는 **원칙 하나**("가상환경 밖에서 pip install 하지 않기")로 막을 수 있습니다.
- Python을 다시 배우는 중이라, 예제를 그대로 따라 할 수 있는 편이 학습에 도움이 됩니다.

`uv run` 습관을 확실히 들이고 싶다면 지정하지 않는 것도 좋은 선택입니다. 나중에 언제든 바꿀 수 있습니다.

---

## 9. 확인하고 되돌리는 방법

### 지금 어떤 Python이 기본인지 확인

```bash
which -a python3
ls -l ~/.local/bin/python*
python3 --version
```

| 결과 | 뜻 |
|---|---|
| 맨 위가 `~/.local/bin/python3` | uv의 Python이 기본으로 지정됨 |
| `/usr/bin/python3`만 나옴 | 지정하지 않음 (시스템 Python) |

### 나중에 기본으로 지정하기

```bash
uv python install 3.14 --default
```

이미 설치된 버전이라도 `--default`로 다시 실행하면 링크만 추가됩니다.

### 기본 지정 해제하기

```bash
rm ~/.local/bin/python ~/.local/bin/python3
```

- `python3.14` 링크와 Python 자체는 그대로 두고, 버전 없는 링크 두 개만 지웁니다.
- 지운 뒤 `which -a python3`가 `/usr/bin/python3`만 보여 주면 해제된 것입니다.

## 도움말 (인터넷 없이)

```bash
uv python install --help
uv python list --only-installed
echo $PATH | tr ':' '\n'
```
