# 3. `__init__` and `self`

## Key idea

- `__init__` is a special method ("dunder") that Python runs **automatically** when creating an object. It is used to initialize its attributes.
- `self` is a reference to the **concrete object**. Python passes it automatically as the first argument of any instance method.

## `__init__` in action

```python
class Dog:
    def __init__(self, name, age):
        print("A dog is being created!")
        self.name = name
        self.age = age

dog1 = Dog("Toby", 3)
# A dog is being created!   <- runs on its own, without calling it explicitly
```

## What `self` does "under the hood"

```python
dog1.bark()
# Python internally converts it to:
Dog.bark(dog1)
```

That is why every instance method needs `self` as its first parameter: that is where Python stores the reference to the object that called the method.

```python
class Dog:
    def __init__(self, name):
        self.name = name

    def bark(self):
        print(f"{self.name} says: Woof!")

dog1 = Dog("Toby")
dog1.bark()              # normal form
Dog.bark(dog1)           # exactly the same "under the hood"
```

## `self` is only a naming convention

It is not a reserved word, but **never change it** — it breaks the convention every Python programmer expects.

## `self.attribute` vs local variable

Only what is assigned with `self.something = ...` persists after the method finishes:

```python
class Dog:
    def __init__(self, name):
        temporary_name = name   # local variable, lost
        self.name = name        # persists on the object

dog1 = Dog("Toby")
print(dog1.name)            # Toby
print(dog1.temporary_name)  # ❌ AttributeError
```

## Default values in `__init__`

```python
class Dog:
    def __init__(self, name, breed="Mixed"):
        self.name = name
        self.breed = breed

dog1 = Dog("Toby")
print(dog1.breed)  # Mixed
```

## Summary table

| Concept | What it does |
|---|---|
| `__init__` | Runs automatically when creating an object; initializes attributes |
| `self` | Reference to the concrete object; Python passes it automatically |
| `self.attribute` | Stored on the object, persists |
| normal variable in a method | Local, disappears when the method ends |
