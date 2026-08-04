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
        if not Incident.is_valid_level(severity):
            raise ValueError(f"Invalid severity: {severity}")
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

    @classmethod
    def from_json(cls, json_data: dict):
        if not cls.is_valid_level(json_data["level"]):
            raise ValueError(f"Invalid severity: {json_data['level']}")

        notifications = [
            cls._notification_from_type(notification["type"])
            for notification in json_data["notifications"]
        ]
        return cls(
            id=json_data["incident_id"],
            severity=json_data["level"],
            notification=MultiNotification(notifications=notifications),
        )

    @staticmethod
    def _notification_from_type(type_name: str):
        if type_name == "slack":
            return NotificationSlack()
        elif type_name == "pagerduty":
            return NotificationPagerDuty()
        else:
            raise ValueError(f"Invalid notification type: {type_name}")

    @staticmethod
    def is_valid_level(level: str):
        return level in Incident.LEVELS.keys()

    def scale(self):
        message = f"Incident {self.id} severity: {self.severity}"
        self.notification.send(message)


payload = {
    "incident_id": "INC-010",
    "level": "high",
    "notifications": [{"type": "slack"}, {"type": "pagerduty"}],
}
inc = Incident.from_json(payload)
inc.scale()
bad_payload = {
    "incident_id": "INC-011",
    "level": "catastrophic",
    "notifications": [{"type": "slack"}, {"type": "pagerduty"}],
}
bad_inc = Incident.from_json(bad_payload)  # should raise ValueError
print(bad_inc)
