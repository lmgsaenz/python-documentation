from abc import ABC, abstractmethod


class Notification(ABC):
    @abstractmethod
    def send(self, message: str):
        pass


class NotificationSlack(Notification):
    def send(self, message: str):
        print(f"[Slack] {message}")


class NotificationPagerDuty(Notification):
    def send(self, message: str):
        print(f"[PagerDuty] {message}")


class MultiNotification(Notification):
    def __init__(self, notifications: list[Notification]):
        self.notifications = notifications

    def send(self, message: str):
        for notification in self.notifications:
            notification.send(message)


class Incident:
    LEVELS = {"low": 0, "medium": 1, "high": 2, "critical": 3}
    INCIDENT_TOTAL = 0

    def __init__(self, id: str, severity: str, notification: Notification):
        self.id = id
        self.severity = severity
        self.notification = notification
        Incident.INCIDENT_TOTAL += 1

    def __repr__(self):
        return f"Incident(id='{self.id}', severity='{self.severity}')"

    def __eq__(self, other: "Incident"):
        return self.id == other.id if isinstance(other, Incident) else False

    def __lt__(self, other: "Incident"):
        return self.LEVELS[self.severity] < self.LEVELS[other.severity]

    def scale(self):
        message = f"Incident {self.id} severity: {self.severity}"
        self.notification.send(message)


inc3 = Incident(
    id="INC-003",
    severity="critical",
    notification=MultiNotification(
        notifications=[NotificationSlack(), NotificationPagerDuty()]
    ),
)

inc3.scale()
