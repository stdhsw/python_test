import sys

from mypkg import add, hello

print("sys.path[0] =", sys.path[0])
print(add(100, 200))
print(hello("myapp"))


if __name__ == "__main__":
    print("run app is main")
