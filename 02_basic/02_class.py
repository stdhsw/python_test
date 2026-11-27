class FourCal:
    def __init__(self, num1=0, num2=0):
        self.num1 = num1
        self.num2 = num2

    def setdata(self, num1, num2):
        self.num1 = num1
        self.num2 = num2

    def add(self):
        return self.num1 + self.num2

    def sub(self):
        return self.num1 - self.num2

    def div(self):
        return self.num1 / self.num2


f1 = FourCal()
f2 = FourCal(10, 20)

print(f1.add())
print(f2.add())


# 클래스 상속
class MoreFourCal(FourCal):
    def pow(self):
        return self.num1**self.num2

    # 오버라이딩
    def div(self):
        if self.num2 == 0:
            return 0
        else:
            return self.num1 / self.num2


mf1 = MoreFourCal(10, 0)
print(mf1.add())
print(mf1.pow())
print(mf1.div())
