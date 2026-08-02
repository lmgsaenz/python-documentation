# 1. Classes and Objects

## Key idea

- **Class** = mold/template that defines what data (attributes) and actions (methods) something will have.
- **Object** = concrete instance created from that class, with its own data.
- Analogy: class = recipe, object = the dish prepared following that recipe.

## Basic example

```python
class Dog:
    def __init__(self, name, breed):
        self.name = name   # attribute
        self.breed = breed # attribute

    def bark(self):        # method
        print(f"{self.name} says: Woof!")

my_dog = Dog("Toby", "Labrador")
my_dog.bark()  # Toby says: Woof!
```

## Multiple objects, same class, independent data

```python
dog1 = Dog("Toby", "Labrador")
dog2 = Dog("Luna", "Beagle")

dog1.name = "Toby II"
print(dog1.name)  # Toby II
print(dog2.name)  # Luna (unaffected)
```

## Identity vs equality

By default, Python compares **identity** (whether they are the same object in memory), not whether they have the same values:

```python
dog3 = Dog("Toby", "Labrador")

print(dog1 == dog3)  # False
print(dog1 is dog3)  # False (different objects in memory)
```

To change this behavior, use the special method `__eq__` (pending topic: special methods).

## Remember

> Class = architect's blueprint. Object = real house built from that blueprint. You can build many houses from the same blueprint, and each one is independent.
