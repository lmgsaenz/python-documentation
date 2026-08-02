# 6. Polymorphism

## Key idea

"Polymorphism" = "many forms". The **same method (same name)** behaves differently depending on which object calls it. It is not a technique by itself — it is the **concept/result**. There are several ways (mechanisms) to achieve it.

---

## 6.1 Polymorphism through inheritance (subtype polymorphism)

Achieved via **method overriding**, already covered in the inheritance file.

```python
class Vehicle:
    def accelerate(self, increment):
        self.current_speed += increment
        print(f"The vehicle accelerates to {self.current_speed} km/h")

class Motorcycle(Vehicle):
    def accelerate(self, increment):
        super().accelerate(increment * 2)  # same name, different behavior
```

The real value shows up when you **treat different objects uniformly**, without the calling code knowing (or caring about) the concrete type:

```python
vehicles = [Car("Toyota", 180, 4), Motorcycle("Yamaha", 200, False)]

for v in vehicles:
    v.accelerate(30)  # each responds in its own way; the loop does not distinguish types
```

---

## 6.2 Duck typing (ad-hoc polymorphism)

Python's philosophy: *"if it walks like a duck and quacks like a duck, then it is a duck"*. **No shared inheritance is required** — only that the objects have the same method.

```python
class Duck:
    def make_sound(self):
        print("Quack!")

class Car:
    def make_sound(self):
        print("Beep beep!")

# No inheritance relationship between them, and it still works:
for thing in [Duck(), Car()]:
    thing.make_sound()
```

A function can be completely **type-agnostic**:

```python
def make_noise(obj):
    obj.make_sound()  # class does not matter, only that it has the method

make_noise(Duck())  # Quack!
make_noise(Car())   # Beep beep!
```

This keeps the code extensible: you can add a new type without changing `make_noise`, as long as it has `make_sound()`.

---

## 6.3 Polymorphism in Python built-in functions

You already use it constantly without noticing, for example with `len()`:

```python
len("hello")           # 5  -> counts characters
len([1, 2, 3])         # 3  -> counts elements
len({"a": 1, "b": 2})  # 2  -> counts keys
```

Same function, different behavior by type — under the hood, each type implements its own special method `__len__` (pending topic: special/dunder methods).

---

## 6.4 Terminology: are override and duck typing polymorphism, or something else?

**Both are polymorphism.** They are two **different mechanisms** for the same general concept — not alternative or mutually exclusive terms.

```
Polymorphism (general concept)
├── Subtype polymorphism -> achieved with: inheritance + override
└── Ad-hoc polymorphism  -> achieved with: duck typing (no inheritance)
```

- Saying **"override"** emphasizes the *technique* ("how do I make this method behave differently in the subclass?").
- Saying **"polymorphism"** emphasizes the *result/benefit* ("I can treat different objects uniformly").

Same idea from two angles (implementation vs design), not two separate concepts.

### The 3 "academic" types of polymorphism (formal vocabulary)

| Type | Example in Python |
|---|---|
| **Subtype** (subtype polymorphism) | Inheritance + override |
| **Ad-hoc** | Duck typing, operator overloading (`+` on `int` vs `str`) |
| **Parametric** | Generics / type hints (`list[int]`, `list[str]`) — pending topic, more advanced typing |

Day to day almost nobody uses these 3 formal names; people say "polymorphism" in general and "duck typing" when they want to make clear that inheritance is not involved.

---

## Remember

> Polymorphism = the concept ("same method, different behavior"). Override = one way to achieve it (with inheritance). Duck typing = another way to achieve it (without inheritance, just by having the same method). Neither "is more polymorphism" than the other.
