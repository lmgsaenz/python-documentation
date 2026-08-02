# 2. Attributes: Instance vs Class

## Key idea

- **Instance attribute**: defined with `self.something` inside `__init__` (or another method). Each object has its own copy.
- **Class attribute**: defined directly on the class, outside any method. Shared by default among all objects.

## Instance attribute

```python
class Dog:
    def __init__(self, name, age):
        self.name = name  # instance attribute
        self.age = age
```

## Class attribute

```python
class Dog:
    species = "Canis familiaris"  # class attribute, shared

    def __init__(self, name):
        self.name = name

dog1 = Dog("Toby")
dog2 = Dog("Luna")

print(dog1.species)  # Canis familiaris
print(dog2.species)  # Canis familiaris
```

## ⚠️ Danger with mutables as class attributes

```python
class Dog:
    tricks = []  # ❌ list shared by all objects

    def __init__(self, name):
        self.name = name

    def learn_trick(self, trick):
        self.tricks.append(trick)  # modifies the SHARED list

dog1 = Dog("Toby")
dog2 = Dog("Luna")

dog1.learn_trick("sit")
print(dog2.tricks)  # ['sit']  ← surprise!
```

**Solution**: declare the mutable inside `__init__` as an instance attribute:

```python
class Dog:
    def __init__(self, name):
        self.name = name
        self.tricks = []  # now each dog has its own list
```

## ⚠️ Reading vs writing a class attribute through `self`

Reading always works. **Writing with `self.attribute = value` does NOT modify the class attribute**: it creates a new instance attribute that "shadows" the class one for that object.

```python
class Dog:
    counter = 0

    def __init__(self, name):
        self.name = name
        self.counter += 1  # ❌ creates an instance attribute, does not modify the class one

dog1 = Dog("Toby")
print(Dog.counter)   # 0  <- unchanged
print(dog1.counter)  # 1  <- object's own attribute
```

To actually modify the class attribute, use the **class name**:

```python
class Dog:
    counter = 0

    def __init__(self, name):
        self.name = name
        Dog.counter += 1  # ✅ correct

dog1 = Dog("Toby")
dog2 = Dog("Luna")
print(Dog.counter)  # 2
```

## Practical rule

| Type | When to use it |
|---|---|
| Class attribute | Data equal for all objects, constants, shared counters, immutable values |
| Instance attribute | Almost everything else, and always when involving lists/dicts/mutables |

## Remember

> Class attribute = shared shelf in the warehouse. Instance attribute = each object's own drawer.
