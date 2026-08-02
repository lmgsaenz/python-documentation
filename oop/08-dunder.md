# 8. Special methods (dunder methods)

## Key idea

"Dunder" = **d**ouble **under**score (`__name__`). They are special methods that Python calls **automatically** in specific situations: printing an object, comparing two objects, adding them, sorting them, measuring their length, and so on.

They teach your classes to behave like Python's built-in types (`int`, `str`, `list`), instead of forcing you to invent names like `.to_string()` or `.compare_to()`.

---

## 8.1 `__repr__` and `__str__` — readable representation

Without them:

```python
class Resource:
    def __init__(self, name, status):
        self.name = name
        self.status = status

r = Resource("web-01", "active")
print(r)  # <__main__.Resource object at 0x7f8b1c0a3d90>   <- useless
```

With them:

```python
class Resource:
    def __init__(self, name, status):
        self.name = name
        self.status = status

    def __repr__(self):
        return f"Resource(name='{self.name}', status='{self.status}')"

    def __str__(self):
        return f"[{self.name}] status: {self.status}"

r = Resource("web-01", "active")
print(r)        # [web-01] status: active               <- uses __str__
print(repr(r))  # Resource(name='web-01', status='active')  <- uses __repr__
```

### Difference between them

- **`__str__`**: meant for **humans**, used with `print()` and `str()`. Should be readable.
- **`__repr__`**: meant for **developers/debugging**, used in the interactive console, logs, and inside lists. Ideally, code that if copied and pasted would recreate the object.

```python
resources = [Resource("web-01", "active"), Resource("db-01", "down")]
print(resources)
# [Resource(name='web-01', status='active'), Resource(name='db-01', status='down')]
```

Inside a list, Python uses each element's `__repr__`, **not** `__str__`.

**Practical rule**: always define `__repr__` at minimum (the one most used for debugging/logs). `__str__` is optional, only if you want a different format for end users.

---

## 8.2 `__eq__` — compare by value, not by identity

By default `obj1 == obj2` compares identity (memory), not content:

```python
class Incident:
    def __init__(self, id, severity):
        self.id = id
        self.severity = severity

    def __eq__(self, other):
        if not isinstance(other, Incident):
            return False
        return self.id == other.id

inc1 = Incident("INC-001", "high")
inc2 = Incident("INC-001", "high")

print(inc1 == inc2)  # True   <- now compares by id
print(inc1 is inc2)  # False  <- they are still distinct objects in memory
```

### Who is `self` and who is `other`?

In `a == b`, Python calls `a.__eq__(b)`:
- **`self`** = the object on the **left** of `==` (the one that "owns" the method being executed).
- **`other`** = the object on the **right** (the argument).

```python
inc1 == inc2   # equivalent to: inc1.__eq__(inc2)  -> self=inc1, other=inc2
inc2 == inc1   # equivalent to: inc2.__eq__(inc1)  -> self=inc2, other=inc1 (swapped)
```

### Why `isinstance` protects against errors

```python
inc1 == 42
```

Without `isinstance`, `self.id == other.id` would try to access `42.id` and blow up with `AttributeError`. With `isinstance`, it safely returns `False` instead of crashing — because `other` (whatever comes from the right-hand side) is not guaranteed to be the right type, unlike `self`, which always is.

---

## 8.3 `__lt__` — sorting objects

```python
class Incident:
    LEVELS = {"low": 0, "medium": 1, "high": 2, "critical": 3}  # class attribute

    def __init__(self, id, severity):
        self.id = id
        self.severity = severity

    def __repr__(self):
        return f"Incident({self.id}, {self.severity})"

    def __lt__(self, other):
        return self.LEVELS[self.severity] < self.LEVELS[other.severity]
```

### Why not compare severity strings directly

```python
"high" < "medium"  # True  <- compares alphabetically, meaningless for real severity!
```

That's why each label is mapped to a **number** via the `LEVELS` dictionary, and the numbers are compared:

```python
inc1 = Incident("INC-001", "medium")     # self
inc2 = Incident("INC-002", "critical")   # other

inc1 < inc2
# self.LEVELS[self.severity]  -> LEVELS["medium"]   -> 1
# other.LEVELS[other.severity]  -> LEVELS["critical"] -> 3
# 1 < 3  -> True
```

`self.LEVELS` works the same as `Incident.LEVELS` because you're only **reading** the class attribute (reading through `self` always works; the class-attribute nuance only applied when **writing**).

### Why this makes `sorted()` / `.sort()` work on their own

```python
incidents = [
    Incident("INC-001", "medium"),
    Incident("INC-002", "critical"),
    Incident("INC-003", "low"),
]

incidents.sort()
print(incidents)
# [Incident(INC-003, low), Incident(INC-001, medium), Incident(INC-002, critical)]
```

`.sort()` is generic and knows nothing about "severity" — it simply compares pairs of elements with `<` (i.e. calling `__lt__`) to decide the order. It delegates to your method the definition of what "being less than" means.

---

## 8.4 `__len__` — make `len()` work with your class

```python
class ResourceCluster:
    def __init__(self):
        self.resources = []

    def add(self, resource):
        self.resources.append(resource)

    def __len__(self):
        return len(self.resources)

cluster = ResourceCluster()
cluster.add(Resource("web-01", "active"))
cluster.add(Resource("web-02", "active"))

print(len(cluster))  # 2
```

---

## 8.5 `__add__` — operator overloading

```python
class Metric:
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def __add__(self, other):
        return Metric(self.name, self.value + other.value)

    def __repr__(self):
        return f"Metric({self.name}={self.value})"

cpu_host1 = Metric("cpu_usage", 40)
cpu_host2 = Metric("cpu_usage", 55)

total = cpu_host1 + cpu_host2  # uses your own __add__
print(total)  # Metric(cpu_usage=95)
```

It's the same "ad-hoc polymorphism" phenomenon as `len()`: `+` behaves differently for `int`, `str`, `list`, and now also for `Metric`, because each type implements its own `__add__`.

---

## Summary table

| Method | Triggered by | Example use |
|---|---|---|
| `__init__` | `Class(...)` | Constructor |
| `__repr__` | `repr(obj)`, console, inside lists | Logs and debugging |
| `__str__` | `print(obj)`, `str(obj)` | Readable message for users |
| `__eq__` | `obj1 == obj2` | Compare by value (e.g. by `id`) |
| `__lt__` | `sorted()`, `.sort()`, `<` | Sort by some criterion (e.g. severity) |
| `__len__` | `len(obj)` | Count internal elements |
| `__add__` | `obj1 + obj2` | Combine/add objects |

## Takeaway

> Built-in operators and functions (`==`, `<`, `+`, `len()`, `print()`) are not magic: underneath they always call a dunder method on your class. If you don't define it, Python falls back to a default behavior (often not very useful, like comparing identity or showing a memory address).
