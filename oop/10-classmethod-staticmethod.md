# 10. `@classmethod` and `@staticmethod`

## Key idea

Two variants of methods that break the "every method receives `self`" rule:

- **`@classmethod`**: receives the **class** (`cls`) instead of an instance. Mainly used for alternative constructors.
- **`@staticmethod`**: receives neither `self` nor `cls`. Just a utility function that lives inside the class for organizational reasons.

---

## 10.1 The problem `@classmethod` solves: alternative constructors

So far, there's only one way to build an object: `__init__`. In practice, data often arrives in a different shape than the constructor expects — typically **JSON** from an API.

```python
class Incident:
    def __init__(self, id: str, severity: str):
        self.id = id
        self.severity = severity
```

If this comes from a FastAPI endpoint:

```python
payload = {"incident_id": "INC-001", "level": "critical", "extra_field": "something"}
```

The dict needs to be transformed before calling `Incident(...)`. Doing this by hand everywhere scatters parsing logic across the codebase. The clean solution: an alternative constructor with `@classmethod`.

```python
class Incident:
    def __init__(self, id: str, severity: str):
        self.id = id
        self.severity = severity

    @classmethod
    def from_json(cls, data: dict):
        return cls(
            id=data["incident_id"],
            severity=data["level"]
        )

payload = {"incident_id": "INC-001", "level": "critical", "extra_field": "something"}
inc1 = Incident.from_json(payload)  # called on the CLASS, not on an instance

print(inc1.id)        # INC-001
print(inc1.severity)  # critical
```

### What exactly is `cls`?

The equivalent of `self`, but pointing to the **class**, not an instance. Just as Python automatically passes `self` in normal methods, it automatically passes `cls` in `@classmethod`-decorated ones:

```python
Incident.from_json(payload)
# under the hood, roughly:
# Incident.from_json.__func__(Incident, payload)
```

`cls` is the `Incident` class itself. So `cls(id=..., severity=...)` inside the method is exactly the same as writing `Incident(id=..., severity=...)` — but using `cls` instead of the literal name gives an important advantage, shown next.

---

## 10.2 The big advantage: it works automatically with subclasses

```python
class CriticalIncident(Incident):
    def __init__(self, id, severity, paged_oncall: bool = True):
        super().__init__(id, severity)
        self.paged_oncall = paged_oncall
```

`CriticalIncident` doesn't define its own `from_json` — it **inherits** the one from `Incident`. What does `CriticalIncident.from_json(...)` build then?

### Correct version, using `cls`

```python
class Incident:
    @classmethod
    def from_json(cls, data):
        return cls(data["id"], data["severity"])  # uses cls, NOT the literal name
```

```python
result = CriticalIncident.from_json({"id": "INC-001", "severity": "critical"})
print(type(result))  # <class '__main__.CriticalIncident'>   ✔️
```

When `CriticalIncident.from_json(...)` is called, Python automatically passes `CriticalIncident` as the value of `cls`. So inside the method, `cls(...)` literally becomes `CriticalIncident(...)`. The method is inherited but **adapts** to whoever called it.

### Incorrect version, with the name hardcoded

```python
class Incident:
    @classmethod
    def from_json(cls, data):
        return Incident(data["id"], data["severity"])  # ❌ name "burned in"
```

```python
result = CriticalIncident.from_json({"id": "INC-001", "severity": "critical"})
print(type(result))  # <class '__main__.Incident'>   ❌ lost the fact it was a CriticalIncident!
```

No matter which class calls `from_json`, this **always** builds a plain `Incident` — the `paged_oncall` attribute and the real type are lost.

### Mental model

Think of `cls` as the word **"me"** instead of stating your own name. If `Incident` says "build **me**" (`cls`), when `CriticalIncident` inherits and runs that method, "**me**" refers to `CriticalIncident`. But if `Incident` said literally "build an **Incident**" (hardcoded name), it would always build an `Incident`, no matter who's using it — like insisting on referring to yourself by name instead of saying "me", even when someone else repeats your sentence.

### The same idea already exists with `self`

```python
class Vehicle:
    def __init__(self, brand):
        self.brand = brand

    def describe(self):
        print(f"I'm a {type(self).__name__} of brand {self.brand}")
        # type(self) also "adapts": Vehicle or Car, depending on who calls it

class Car(Vehicle):
    pass

Car("Toyota").describe()  # I'm a Car of brand Toyota
```

`type(self)` in a normal method adapts the same way `cls` does in a classmethod — both reflect the **real** class of the object/call, not the class where the code was written.

---

## 10.3 `@staticmethod` — receives neither `self` nor `cls`

A plain function that lives inside the class for organization — it belongs there thematically, but doesn't need to touch the instance or the class.

```python
class Incident:
    LEVELS = {"low": 0, "medium": 1, "high": 2, "critical": 3}

    def __init__(self, id: str, severity: str):
        if not self.is_valid_severity(severity):
            raise ValueError(f"Invalid severity: {severity}")
        self.id = id
        self.severity = severity

    @staticmethod
    def is_valid_severity(severity: str) -> bool:
        return severity in Incident.LEVELS  # uses neither self NOR cls, just the class name directly

print(Incident.is_valid_severity("critical"))     # True
print(Incident.is_valid_severity("catastrophic")) # False
```

Can be called **without creating any object**:

```python
Incident.is_valid_severity("high")  # works fine without instantiating anything
```

---

## 10.4 Side-by-side comparison of the three method types

```python
class Incident:
    LEVELS = {"low": 0, "medium": 1, "high": 2, "critical": 3}

    def __init__(self, id, severity):
        self.id = id
        self.severity = severity

    def describe(self):                       # normal method -> needs self, operates on ONE instance
        return f"{self.id}: {self.severity}"

    @classmethod
    def from_json(cls, data):                 # classmethod -> needs cls, creates/operates on the CLASS
        return cls(data["id"], data["level"])

    @staticmethod
    def is_valid_severity(severity):           # staticmethod -> needs neither
        return severity in Incident.LEVELS
```

| | Receives | Used for | Typically called as |
|---|---|---|---|
| Normal method | `self` | Operating on data of **one specific** instance | `object.method()` |
| `@classmethod` | `cls` | Alternative constructors, or logic that needs to know the class (not a particular instance) | `Class.method()` |
| `@staticmethod` | nothing | Utility function thematically related to the class, but not depending on instance or class | `Class.method()` |

### Practical rule of thumb

1. Need data from **one specific instance** (`self.something`)? → normal method.
2. Need to build an instance an alternative way, or need to know **which class/subclass** is calling? → `@classmethod`.
3. Just a helper function that touches neither `self` nor the class, but fits thematically here? → `@staticmethod`.

---

## 10.5 More real-world use cases for `@classmethod`

### 1. Multiple constructors with descriptive names

```python
class Incident:
    def __init__(self, id, severity):
        self.id = id
        self.severity = severity

    @classmethod
    def from_json(cls, data):
        return cls(data["id"], data["severity"])

    @classmethod
    def from_csv_row(cls, row):
        id, severity = row.split(",")
        return cls(id, severity)

    @classmethod
    def critical(cls, id):  # constructor with sensible defaults
        return cls(id, severity="critical")

inc1 = Incident.critical("INC-099")  # more readable than Incident("INC-099", "critical")
```

### 2. Singleton pattern (a single shared instance)

```python
class ConfigManager:
    _instance = None

    def __init__(self):
        self.settings = {}

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()  # created only the first time
        return cls._instance

config1 = ConfigManager.get_instance()
config2 = ConfigManager.get_instance()
print(config1 is config2)  # True -> literally the same object
```

Very common in app configuration: you want **one** shared instance across the whole program (e.g. config loaded from environment variables), not a new one every time it's requested.

### 3. Tracking created instances (relates to the class-attribute counter topic)

```python
class Incident:
    _registry = []  # shared class attribute

    def __init__(self, id, severity):
        self.id = id
        self.severity = severity

    @classmethod
    def create(cls, id, severity):
        instance = cls(id, severity)
        cls._registry.append(instance)  # registers the instance on the class
        return instance

    @classmethod
    def all_critical(cls):  # query using the class's shared state
        return [i for i in cls._registry if i.severity == "critical"]

Incident.create("INC-001", "critical")
Incident.create("INC-002", "low")
Incident.create("INC-003", "critical")

print(Incident.all_critical())  # [Incident INC-001, Incident INC-003]
```

`@classmethod` makes sense here because the logic operates on **shared class data** (`_registry`), not on one specific instance.

### 4. Building objects from configuration/environment

```python
import os

class DatabaseConnection:
    def __init__(self, host, port, user):
        self.host = host
        self.port = port
        self.user = user

    @classmethod
    def from_env(cls):
        return cls(
            host=os.environ.get("DB_HOST", "localhost"),
            port=int(os.environ.get("DB_PORT", 5432)),
            user=os.environ.get("DB_USER", "admin")
        )

db = DatabaseConnection.from_env()  # very common in real apps, including the Platform Ops API project
```

Especially relevant in a DevOps/SRE context: reading configuration from environment variables through a single `@classmethod` entry point is a pattern you'll see constantly.

---

## Summary table

| | With `cls` | With hardcoded name (`Incident(...)`) |
|---|---|---|
| Called from `Incident.from_json(...)` | Builds `Incident` | Builds `Incident` |
| Called from `CriticalIncident.from_json(...)` | Builds `CriticalIncident` ✔️ | Builds `Incident` ❌ (wrong type) |
| Reusable by future subclasses without touching the method | Yes | No |

## To remember

> `cls` says "me" — it adapts to whichever class actually called the method, including subclasses. A hardcoded class name never adapts. Use `@classmethod` for alternative constructors or logic tied to the class itself; use `@staticmethod` for helper functions that don't need `self` or `cls` at all.
