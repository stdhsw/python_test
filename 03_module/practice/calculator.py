PI = 3.141592


def add(a, b):
    return a + b


def sub(a, b):
    return a - b


class Calculator:
    def __init__(self):
        self.history = []

    def add(self, a, b):
        result = a + b
        self.history.append(f"{a} + {b} = {result}")
        return result


print("calculator 모듈을 불러왔습니다. __name__=", __name__)

if __name__ == "__main__":
    print("calculator.py를 직접 실행하였습니다.")
    print(add(1, 2))
