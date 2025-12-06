def fibonacci(n):
    a, b = 0, 1
    seq = []
    for _ in range(n):
        seq.append(a)
        a, b = b, a + b
    return seq


def greet(name: str):
    return f"Hello, {name}!"


class Calculator:
    def add(self, x, y):
        return x + y

    def multiply(self, x, y):
        result = 0
        for _ in range(y):
            result += x
        return result
