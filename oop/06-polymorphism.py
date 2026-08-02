from math import pi


class Form:
    def area(self):
        raise NotImplementedError("Subclasses must implement this method")

    def describe(self):
        print(f"{type(self).__name__} Area: {self.area():.2f}")


class Circle(Form):
    def __init__(self, radius: float):
        self.radius = radius

    def area(self):
        return pi * self.radius ** 2


class Rectangle(Form):
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height


class Triangle(Form):
    def __init__(self, base: float, height: float):
        self.base = base
        self.height = height

    def area(self):
        return (self.base * self.height) / 2


def total_area(forms: list[Form]):
    return sum(form.area() for form in forms)


forms = [Circle(5), Rectangle(4, 6), Triangle(3, 8)]
print(f"Total area: {total_area(forms):.2f}")

for form in forms:
    print(type(form))
    form.describe()
