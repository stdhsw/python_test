from .calculator import add  # 점(.)은 같은 패키지 안의 모듈이라는 뜻


def hello(name):
    return f"안녕하세요, {name}님! 1 + 1 = {add(1, 1)}"
