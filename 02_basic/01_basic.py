def basic_print():
    print("\n=== 1. print ===")
    print("안녕하세요. 파이썬 테스트입니다.")


def basic_values():
    print("\n=== 2. values ===")
    name = "홍길동"  # str (문자열)
    age = 20  # int (정수)
    height = 175.5  # float (실수)
    is_student = True  # bool
    nothing = None  # None
    print(name, type(name))
    print(age, type(age))
    print(height, type(height))
    print(is_student, type(is_student))
    print(nothing, type(nothing))


def basic_operator():
    print("\n=== 3. operator ===")
    num1, num2 = 7, 2
    print("더하기", num1 + num2)
    print("거듭제곱", num1**num2)


def basic_string():
    print("\n=== 4. string ===")
    text = "Hello Python"
    print("length", len(text))


def basic_list():
    """list: 순서가 있고, 수정 가능"""
    print("\n=== 5. list ===")
    fruits = ["apple", "banana", "mango"]
    print(fruits)
    print(fruits[0])
    print(len(fruits))

    fruits[0] = "melon"
    fruits.append("grape")
    fruits.remove("banana")
    print(fruits)


def basic_tuple():
    """tuple: 순서가 있고, 수정 불가능"""
    print("\n=== 6. tuple ===")
    point = (10, 20)
    print(point)
    x, y = point
    print(f"x={x}, y={y}")


def basic_dict():
    """dict: key, value"""
    print("\n=== 7. dict ===")
    person = {"name": "Kim", "age": 40}
    print(person)
    print(person["name"])
    person["city"] = "seoul"
    print(person)
    print(list(person.keys()))
    print(list(person.values()))


def basic_set():
    """set: 중복 없음, 순서 없음"""
    print("\n=== 8. set ===")
    numbers = {1, 2, 2, 3, 3, 3, 4}
    print(numbers)
    s1, s2 = {1, 2, 3}, {2, 3, 4}
    print("합집합:", s1 | s2)
    print("교집합:", s1 & s2)
    print("차집합:", s1 - s2)


def basic_if():
    print("\n=== 9. if ===")
    score = 85
    if score >= 90:
        print("A")
    elif score >= 80:
        print("B")
    elif score >= 70:
        print("C")
    else:
        print("F")

    # 삼항 연산자
    result = "합격" if score >= 60 else "불합격"
    print(result)


def basic_loop():
    print("\n=== 10. loop ===")
    for i in range(1, 5):
        print(i)

    fruits = ["apple", "banana", "mango", "melon", "grape"]
    for fruit in fruits:
        print(fruit)
    for i, fruit in enumerate(fruits):
        print(f"{i}: {fruit}")

    person = {"name": "김철수", "age": 25, "city": "seoul"}
    for key, value in person.items():
        print(f"{key}: {value}")


def basic_min_max(values):
    return min(values), max(values)


# ===================================================
# main
# ===================================================
def main():
    print("start main ...")
    # basic_print()
    # basic_values()
    # basic_operator()
    # basic_string()
    # basic_list()
    # basic_tuple()
    # basic_dict()
    # basic_set()
    # basic_if()
    # basic_loop()
    min, max = basic_min_max([1, 2, 3, 4, 5, 6, 7, 8, 9])
    print("min:", min)
    print("max:", max)


if __name__ == "__main__":
    main()
