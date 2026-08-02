# 4. Encapsulation

## Key idea

Encapsulation = hiding an object's internal details and controlling how its information is accessed/modified, instead of letting anyone manipulate attributes freely.

Python **does not have real privacy** (unlike Java/C++). It relies on naming conventions + `property` to achieve real control.

---

## 4.1 Naming conventions

| Syntax | Convention | Meaning |
|---|---|---|
| `name` | public | Free access from anywhere |
| `_name` | protected | "Internal use", but accessible (not enforced by Python) |
| `__name` | private | Python applies *name mangling* to make external access harder |

### Public

```python
class BankAccount:
    def __init__(self, holder, balance):
        self.holder = holder
        self.balance = balance

account = BankAccount("Ana", 1000)
account.balance = -5000000  # nothing stops you... dangerous
```

### Protected `_`

```python
self._balance = balance  # convention: "do not touch from outside"
```

Python **does not block** access; it is only a signal for other programmers.

### Private `__` (name mangling)

```python
class BankAccount:
    def __init__(self, holder, balance):
        self.__balance = balance

account = BankAccount("Ana", 1000)
print(account.__balance)  # ❌ AttributeError
```

Python renames `__balance` to `_BankAccount__balance` internally:

```python
print(account._BankAccount__balance)  # 1000, "works" but nobody should do this
```

**Why does it exist?** Mainly to avoid name collisions in inheritance:

```python
class Base:
    def __init__(self):
        self.__data = "Base data"

class Child(Base):
    def __init__(self):
        super().__init__()
        self.__data = "Child data"  # does NOT overwrite Base's

# Under the hood they are distinct attributes:
# self._Base__data = "Base data"
# self._Child__data = "Child data"
```

### Practical rule
- **Public**: by default, for almost everything.
- **`_protected`**: internal detail that a subclass might need.
- **`__private`**: maximum protection against accidental access or collisions in inheritance hierarchies.

---

## 4.2 Real access control: validator methods

Underscores alone do not validate anything. Real control is achieved with methods:

```python
class BankAccount:
    def __init__(self, holder, balance):
        self.holder = holder
        self.__balance = balance

    def deposit(self, amount):
        if amount <= 0:
            print("Amount must be positive")
            return
        self.__balance += amount

    def withdraw(self, amount):
        if amount > self.__balance:
            print("Insufficient funds")
            return
        self.__balance -= amount

    def get_balance(self):
        return self.__balance
```

---

## 4.3 `property`: the "Pythonic" way

Allows a method to **behave like an attribute**: you write `object.something` (no parentheses) but a validation function runs under the hood.

```python
class Product:
    def __init__(self, price):
        self.price = price  # note: why it is written this way, see 4.4

    @property
    def price(self):          # GETTER — runs when READING product.price
        return self.__price

    @price.setter
    def price(self, value):   # SETTER — runs when WRITING product.price = value
        if value <= 0:
            raise ValueError("Must be positive")
        self.__price = value

    @price.deleter
    def price(self):          # DELETER — runs with del product.price
        print("Deleting price...")
        del self.__price
```

```python
p = Product(20)
print(p.price)   # 20     -> getter
p.price = 30     # -> setter
del p.price      # Deleting price...  -> deleter
```

All three methods have the **same name** (`price`) because `@property` wraps them into a single property object associated with that name.

### Without decorators (what happens "under the hood")

```python
price = property(fget=get_price, fset=set_price, fdel=del_price, doc="Product price")
```

`property(fget, fset, fdel, doc)` covers the only 3 possible operations on an attribute (read, write, delete) + documentation. `@property` is syntactic sugar for that line. With decorators you almost never need to set `doc` manually: it is taken from the getter's docstring.

### Getter only = read-only attribute (computed values)

```python
class Circle:
    def __init__(self, radius):
        self.radius = radius

    @property
    def area(self):
        return 3.1416 * self.radius ** 2

c = Circle(5)
print(c.area)   # 78.54 -> computed on the fly
c.area = 100    # ❌ AttributeError: can't set attribute
```

### Why not use `get_x()`/`set_x()` from the start (like in Java)?

Because you can **start simple** with a normal public attribute and convert it to a `property` later **without breaking external code** that already did `object.price = value` — the access syntax does not change, only what happens under the hood.

### Extra: `@cached_property`

From `functools`. Computes the value **once** and stores it (useful for expensive calculations), unlike `@property` which recalculates every time.

```python
from functools import cached_property

class Product:
    @cached_property
    def price_with_tax(self):
        print("Calculating...")
        return self.price * 1.21
```

---

## 4.4 Common mistake: `__init__` that bypasses the setter

If you have a setter with validation but in `__init__` you assign directly to the private attribute, **validation never runs**.

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.__price = price  # ❌ direct access, bypasses the setter
    # ... price property with validation

p = Product("T-shirt", -50)
print(p.price)  # -50  slipped through! Never validated
```

**Why it happens**: `self.__price = price` assigns directly to the internal attribute, without going through `@price.setter`. Validation only triggers when using the **public** name: `object.price = value`.

**Fix**:

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price  # ✅ public name -> goes through the setter
```

```python
p = Product("T-shirt", -50)
# ValueError: Must be positive   ✔️ now it validates
```

**Fixed rule**: if the setter validates, always use the **public** name in `__init__` too — never the internal attribute directly — unless you want to skip validation on purpose.

**Related best practice** — reuse the setter in other methods, not just in `__init__`:

```python
def apply_discount(self, discount):
    if 0 <= discount <= 100:
        self.price = self.price * (1 - discount / 100)  # ✅ goes through the setter again
    else:
        raise ValueError("Discount must be between 0 and 100")
```

---

## 4.5 Which parameters should become attributes?

Not every `__init__` parameter should become `self.something` — this is also part of designing well what an object exposes. Only store what **the object needs to remember** afterward.

> Key question: does this data describe something about the object itself, or was it only useful to compute/validate something during construction?

**Case 1 — parameter used only once, should not be an attribute:**

```python
class User:
    def __init__(self, name, email, blocked_email_list):
        if email in blocked_email_list:
            raise ValueError("This email is blocked")
        self.name = name
        self.email = email
        # blocked_email_list is NOT stored: external data used momentarily
```

**Case 2 — derived values: better as `@property` than fixed attribute**, so they never go stale:

```python
# ❌ risk of becoming outdated
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.area = width * height  # computed ONCE

r = Rectangle(4, 5)
r.width = 10
print(r.area)  # still 20 -> incorrect!
```

```python
# ✅ always correct
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    @property
    def area(self):
        return self.width * self.height

r = Rectangle(4, 5)
r.width = 10
print(r.area)  # 50 -> correct
```

### Summary table

| Situation | Store as `self.something`? |
|---|---|
| Describes a permanent characteristic of the object | ✅ Yes |
| Used only to validate/compute in `__init__` | ❌ No |
| Is a **derived** value from other attributes | ❌ Not fixed — use `@property` |
| Is mutable data the object needs to modify later | ✅ Yes (e.g. `self.tricks = []`) |

---

## 4.6 Are `_` and `__` antipatterns?

### Single underscore `_protected` — NOT an antipattern

It is the standard convention, even in [PEP 8](https://peps.python.org/pep-0008/) (Python's official style guide). It is used constantly in professional code. It is idiomatic.

### Double underscore `__private` — here there is real debate

Many experienced Python programmers (e.g. Raymond Hettinger, Python core developer, in well-known talks) consider that its use **is often an antipattern when misused**:

1. **It is almost always misused — as "privacy" instead of for what it really serves.** People coming from Java/C++ use it thinking "this makes it truly private", but in Python it does not provide real privacy (you can access it with `_Class__private`). Its real purpose is to avoid **name collisions in inheritance**, not "so nobody touches it".
2. **It unnecessarily complicates inheritance.** If a subclass needs to access or override something from the parent, `__private` makes it unnecessarily hard, because each class ends up with its own "hidden" version of the attribute. It breaks the extensibility inheritance should provide.
3. **It clashes with Python's philosophy**: "we're all consenting adults here" — Python prefers clear conventions (`_protected`) over forced technical barriers (`__private`). Overusing `__` goes somewhat against that philosophy.

### When DOES `__` make sense?

- When you build a class meant to be **inherited by many subclasses**, and you want to protect a specific internal attribute from accidental name collisions.
- More common in libraries/frameworks (code meant for others to extend) than in normal applications.

### Practical rule

> By default, **public** attributes. Use `_protected` to signal "internal detail". Reserve `__private` only to avoid collisions in inheritance — not as a substitute for "privacy" out of habit from other languages.

**In summary**: `_` is not an antipattern, it is idiomatic. `__` is not an antipattern *in itself*, but **misusing it** (thinking it provides real privacy, or using it out of habit) is a sign that its purpose was not understood — hence its bad reputation.

---

## Remember

> `_protected` = "do not touch" sign. `__private` = lock with the key hidden. `property` = method disguised as an attribute. Every attribute you store is a promise to keep it consistent — store only what is necessary.
