import calculator
import calculator as calc
from calculator import Calculator, sub

print(calculator.add(3, 5))
print(calculator.PI)
print(sub(10, 4))
print(calc.add(1, 1))

c = Calculator()
c.add(2, 3)
print(c.history)

print("main.py의 __name__=", __name__)
