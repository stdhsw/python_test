def add(a, b):
    return a + b


def sub(a, b):
    return a - b


def div(a, b):
    if b == 0:
        raise ValueError("0으로 나눌 수 없습니다.")  # 0으로 나누면 오류를 일으킴
    return a / b


def mul(a, b):
    return a * b


class Calculator:
    def __init__(self):
        self.history = []

    def add(self, a, b):
        result = a + b
        self.history.append(f"{a} + {b} = {result}")
        return result
