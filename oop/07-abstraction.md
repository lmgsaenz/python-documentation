# 7. Abstraction

## Key idea

Abstraction = defining **what** a class must do (its "contract"), without necessarily specifying **how** each concrete implementation does it. It formalizes the idea that "all subclasses must implement this — it's mandatory."

---

## 7.1 The problem with hand-rolled abstraction (`NotImplementedError`)

```python
class Form:
    def area(self):
        raise NotImplementedError("Subclasses must implement this method")

f = Form()  # ❌ Python lets you create this, even though it shouldn't exist
f.area()    # the error only appears HERE, when you call the method — too late
```

The error fires when you **use** the object, not when you **create** it. An abstract class should prevent creation from the start.

---

## 7.2 The formal solution: `ABC` (Abstract Base Class)

```python
from abc import ABC, abstractmethod

class Form(ABC):  # inherits from ABC
    @abstractmethod
    def area(self):
        pass  # no need to raise; the decorator handles it

class Circle(Form):
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return 3.1416 * self.radius ** 2
```

```python
f = Form()
# ❌ TypeError: Can't instantiate abstract class Form with abstract method area
```

The error fires **immediately when you try to create the object**, not when you use it.

### If a subclass forgets to implement the abstract method

```python
class Triangle(Form):
    def __init__(self, base, height):
        self.base = base
        self.height = height
    # forgets to implement area()

t = Triangle(3, 8)
# ❌ TypeError: Can't instantiate abstract class Triangle with abstract method area
```

### You can have several abstract methods

```python
class Form(ABC):
    @abstractmethod
    def area(self): pass

    @abstractmethod
    def perimeter(self): pass
```

If the subclass does not implement **all** of them, it cannot be instantiated either.

### Abstract classes can also have normal methods

```python
class Form(ABC):
    @abstractmethod
    def area(self):
        pass

    def describe(self):  # normal method, shared as-is by all subclasses
        print(f"{type(self).__name__} Area: {self.area():.2f}")
```

`describe()` does not need to be abstract because its implementation is identical for every subclass — only `area()` varies.

---

## 7.3 `ABC` vs normal inheritance

| | Normal class | Abstract class (`ABC`) |
|---|---|---|
| Can it be instantiated directly? | Yes | No, if it has an unimplemented `@abstractmethod` |
| Does it force subclasses to implement something? | No, only by convention | Yes, Python enforces it at runtime |
| When to use it? | The base class is usable / makes sense on its own | The base class is only a contract; it should never be used alone |

---

## 7.4 How to decide which to use — the key question

> Can I write a real, complete, useful implementation of the behavior in the base class, **without inventing data or simulating something that does not exist**?

- **Yes** → normal inheritance.
- **No** → `ABC` + `abstractmethod`.

It is not only "would it make sense to instantiate the parent class?" — sometimes a base class with a simple but **real** implementation (not a stub) does make sense on its own.

### Examples of normal inheritance (the base is usable by itself)

```python
class Notification:
    def __init__(self, message):
        self.message = message

    def send(self):
        print(f"Sending generic notification: {self.message}")  # REAL behavior, not a stub

class EmailNotification(Notification):
    def send(self):
        print(f"Sending email: {self.message}")
```

```python
class Employee:
    def __init__(self, name, base_salary):
        self.name = name
        self.base_salary = base_salary

    def calculate_salary(self):
        return self.base_salary  # an employee with no commission is perfectly valid

class Salesperson(Employee):
    def __init__(self, name, base_salary, commission):
        super().__init__(name, base_salary)
        self.commission = commission

    def calculate_salary(self):
        return self.base_salary + self.commission
```

### Examples of `ABC` (the base represents nothing usable on its own)

```python
from abc import ABC, abstractmethod

class PaymentProcessor(ABC):
    @abstractmethod
    def process(self, amount):
        pass  # "charge" without specifying a payment method does not exist in reality

class CardProcessor(PaymentProcessor):
    def process(self, amount):
        print(f"Charging {amount}€ by card")
```

```python
class Repository(ABC):  # "Repository" pattern, widely used in industry
    @abstractmethod
    def save(self, data): pass

    @abstractmethod
    def get(self, id): pass

class MySQLRepository(Repository):
    def save(self, data):
        print(f"Saving to MySQL: {data}")
    def get(self, id):
        print(f"Querying MySQL, id={id}")
```

The rest of the application programs against `Repository` (the contract), without caring whether underneath it is MySQL, MongoDB, etc. — you can change the database without touching the rest of the code.

### Warning sign that you need `ABC`

> If while writing the method in the base class you feel like adding a comment such as `# TODO: this should never be called like this`, that class probably needs to be an `ABC`, not normal inheritance.

---

## 7.5 Extra benefit: `ABC` communicates intent to the team

Using `ABC` documents **in the code itself** that the class is a contract/interface, not a usable object. Any programmer who reads it immediately understands "this defines mandatory behavior to implement," without relying on comments — the language itself enforces it.

---

## Remember

> `NotImplementedError` warns late (when you use the object). `ABC` + `@abstractmethod` warns early (when you try to create it). Use `ABC` when the base class would be an empty stub with no real meaning on its own; use normal inheritance when the base already does something genuine and complete.
