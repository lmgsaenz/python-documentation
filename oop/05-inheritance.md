# 5. Inheritance

## Key idea

Inheritance lets you create a new class (**subclass** / **child class**) from an existing one (**superclass** / **parent class**), reusing its attributes and methods while adding or modifying behavior of its own.

It exists to **reuse code** instead of duplicating it when several classes share structure and behavior.

---

## 5.1 Basic example

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        print(f"{self.name} is eating")

    def make_sound(self):
        print(f"{self.name} makes a generic sound")


class Dog(Animal):  # Dog inherits from Animal
    def bark(self):
        print(f"{self.name} says: Woof!")


dog1 = Dog("Toby")
dog1.eat()          # Toby is eating            <- inherited from Animal
dog1.make_sound()   # Toby makes a generic sound <- inherited
dog1.bark()         # Toby says: Woof!           <- specific to Dog
```

`Dog(Animal)` is the syntax: `Animal` goes in parentheses to indicate `Dog` inherits from it. `Dog` gets everything `Animal` has (`__init__`, `eat`, `make_sound`) **for free**, without rewriting it.

---

## 5.2 Method overriding

A subclass can **redefine** a parent method to give it different behavior:

```python
class Dog(Animal):
    def make_sound(self):  # overrides the parent's method
        print(f"{self.name} says: Woof!")

dog1 = Dog("Toby")
dog1.make_sound()  # Toby says: Woof!   <- uses Dog's version, not Animal's
```

Python looks up the method starting from the object's own class (`Dog`) first; if it finds it there, it uses that version and doesn't keep looking up in `Animal`. This is the same "attribute lookup" mechanism seen with class attributes, now applied to methods, walking up the inheritance chain.

---

## 5.3 `super()` — calling the parent's method

Sometimes you want to **extend** the parent's behavior, not fully replace it. That's what `super()` is for:

```python
class Animal:
    def __init__(self, name, age):
        self.name = name
        self.age = age

class Dog(Animal):
    def __init__(self, name, age, breed):
        super().__init__(name, age)  # calls Animal's __init__
        self.breed = breed           # adds what's specific to Dog

dog1 = Dog("Toby", 3, "Labrador")
print(dog1.name)   # Toby       <- initialized by Animal.__init__
print(dog1.age)    # 3          <- initialized by Animal.__init__
print(dog1.breed)  # Labrador   <- initialized by Dog.__init__
```

Without `super().__init__(...)`, you'd have to manually repeat `self.name = name` and `self.age = age` inside `Dog`, duplicating code that already exists in `Animal`.

### Without `super()` — you'd duplicate logic

```python
class Dog(Animal):
    def __init__(self, name, age, breed):
        self.name = name   # ❌ duplicated, already existed in Animal
        self.age = age     # ❌ duplicated, already existed in Animal
        self.breed = breed # this one is genuinely new to Dog
```

This works, but if `Animal.__init__` ever changes (say, it adds validation so `age` can't be negative), you'd have to remember to replicate that change in **every** subclass that copied the code by hand. Classic source of bugs from duplication.

### With `super()` — centralized, always up to date

```python
class Animal:
    def __init__(self, name, age):
        if age < 0:
            raise ValueError("Age cannot be negative")
        self.name = name
        self.age = age

class Dog(Animal):
    def __init__(self, name, age, breed):
        super().__init__(name, age)  # the age validation applies automatically
        self.breed = breed

dog1 = Dog("Toby", -5, "Labrador")
# ValueError: Age cannot be negative   <- validated without Dog knowing the details
```

`Dog` doesn't even need to know that validation exists — it just delegates that part of construction to `Animal` and trusts it's done correctly. This is exactly the reuse benefit inheritance gives you: **initialization logic lives in one place**, and every subclass benefits automatically when it changes.

### `super()` also works with other methods, not just `__init__`

```python
class Animal:
    def make_sound(self):
        print(f"{self.name} makes a sound")

class Dog(Animal):
    def make_sound(self):
        super().make_sound()             # run the parent's version first
        print(f"{self.name} says: Woof!") # then add something extra

dog1 = Dog("Toby")
dog1.make_sound()
# Toby makes a sound
# Toby says: Woof!
```

---

## 5.4 `isinstance()` and the "is-a" relationship

Inheritance models an "**is-a**" relationship: a `Dog` **is an** `Animal`.

```python
print(isinstance(dog1, Dog))     # True
print(isinstance(dog1, Animal))  # True  <- also an Animal
print(isinstance(dog1, str))     # False
```

**Practical rule of thumb**: if you can't naturally say "X is a Y" (e.g. "a Dog is an Animal"), inheritance is probably not the right tool — composition might be a better fit (a topic for later, after polymorphism).

---

## 5.5 Multiple inheritance (Python allows it, unlike some languages)

```python
class Swimmer:
    def swim(self):
        print("Swimming...")

class Flyer:
    def fly(self):
        print("Flying...")

class Duck(Swimmer, Flyer):  # inherits from BOTH
    pass

duck = Duck()
duck.swim()  # Swimming...
duck.fly()   # Flying...
```

Powerful, but can create ambiguity if two parents define a method with the same name. Python resolves this with the **MRO** (Method Resolution Order) — a slightly more advanced topic worth revisiting in more depth later if it becomes relevant.

---

## Summary

| Concept | What it does |
|---|---|
| `class Child(Parent):` | Child inherits attributes and methods from Parent |
| Overriding | The subclass redefines a method to change its behavior |
| `super().__init__(...)` | Reuses the parent's constructor instead of duplicating code |
| `super().method()` | Reuses any parent method, extending it |
| `isinstance(obj, Class)` | Checks whether an object belongs to that class or any of its parent classes |
| Multiple inheritance | A class can inherit from several parent classes at once |

## To remember

> `super().__init__(...)` means: "build me like your parent would, then add what's new for me." Inheritance centralizes shared logic in one place — the parent — so every subclass benefits automatically when that logic changes.
