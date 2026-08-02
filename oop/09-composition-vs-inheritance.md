# 9. Composition vs inheritance

## Key idea

- **Inheritance** models "**is a**" relationships (`Motorcycle` **is a** `Vehicle`).
- **Composition** models "**has a**" / "**uses a**" relationships (`Incident` **has a** `Notifier`).

Instead of inheriting behavior, an object **contains** another object and delegates tasks to it.

---

## 9.1 Basic example

```python
class Notifier:
    def send(self, message):
        print(f"Generic notification: {message}")

class Incident:
    def __init__(self, id, severity, notifier):
        self.id = id
        self.severity = severity
        self.notifier = notifier  # composition: Incident "has a" Notifier

    def escalate(self):
        self.notifier.send(f"Incident {self.id} escalated, severity {self.severity}")
```

`Incident` does not inherit from `Notifier` — it holds a **reference** to one and delegates notification to it.

### Why NOT to use inheritance here

```python
class IncidentWithSlack(Notifier):  # ❌ bad design
    ...
```

Is an `Incident` **a** `Notifier`? No — an incident is not a notification mechanism, it **uses** one. Forcing inheritance violates the "is a" relationship (checkable with `isinstance`; see the inheritance file).

---

## 9.2 The key advantage: swapping behavior at runtime

```python
from abc import ABC, abstractmethod

class Notifier(ABC):
    @abstractmethod
    def send(self, message):
        pass

class SlackNotifier(Notifier):
    def send(self, message):
        print(f"[Slack] {message}")

class EmailNotifier(Notifier):
    def send(self, message):
        print(f"[Email] {message}")

class PagerDutyNotifier(Notifier):
    def send(self, message):
        print(f"[PagerDuty - URGENT] {message}")


class Incident:
    def __init__(self, id, severity, notifier: Notifier):
        self.id = id
        self.severity = severity
        self.notifier = notifier

    def escalate(self):
        self.notifier.send(f"Incident {self.id} escalated, severity {self.severity}")


inc1 = Incident("INC-001", "medium", SlackNotifier())
inc1.escalate()  # [Slack] Incident INC-001 escalated, severity medium

inc2 = Incident("INC-002", "critical", PagerDutyNotifier())
inc2.escalate()  # [PagerDuty - URGENT] Incident INC-002 escalated, severity critical
```

`Incident` neither knows nor cares which concrete notifier it uses — it only relies on the contract (`Notifier.send()`). This pattern is called **dependency injection**: the collaborator the class needs is "injected" from the outside, instead of the class deciding internally which one to use.

### You can swap it on the fly, without recreating the object

```python
inc1.notifier = PagerDutyNotifier()  # dynamic swap
inc1.escalate()  # [PagerDuty - URGENT] ...
```

### What would happen if you tried this with inheritance

```python
class IncidentWithSlack(Incident, SlackNotifier):  # ❌ rigid design
    ...
class IncidentWithEmail(Incident, EmailNotifier):  # ❌ one class for EVERY combination
    ...
```

With inheritance, the notification type would be fixed at design time (combinatorial explosion if you have several severities × channels × resource types), with no way to change it dynamically.

---

## 9.3 Practical industry rule

> **"Favor composition over inheritance"** — one of the most cited design guidelines in software engineering. It does not mean "never use inheritance": it means that before inheriting, you should ask whether an object really needs to **use** another, not **be** another.

## 9.4 When inheritance is still the right choice

- The "is a" relationship is genuine and stable (`Motorcycle` **is a** `Vehicle` — that does not change).
- You want to reuse a **complete implementation**, not just a specific, interchangeable behavior.

---

## Comparison table

| | Inheritance | Composition |
|---|---|---|
| Relationship | "is a" | "has a" / "uses a" |
| Coupling | Strong (fixed at design time) | Weak (can change at runtime) |
| Flexibility | Low — in practice, one class, one "natural" parent | High — pieces can be combined/swapped freely |
| When to use | The relationship is real and stable | Behavior can vary, combine, or change |

## To remember

> Before writing `class A(B):`, ask yourself: does "A is a B" truly make sense, or do I really want "A has/uses a B"? If you're unsure, composition is usually the more flexible and safer default.
