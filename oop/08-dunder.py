class Incident:
    LEVELS = {"low": 0, "medium": 1, "high": 2, "critical": 3}
    INCIDENT_TOTAL = 0
    def __init__(self, id: str, severity: str):
        self.id = id
        self.severity = severity
        Incident.INCIDENT_TOTAL += 1
    
    def __repr__(self):
        return f"Incident(id='{self.id}', severity='{self.severity}')"
    
    def __eq__(self, other: "Incident"):
        return self.id == other.id if isinstance(other, Incident) else False
    
    def __lt__(self, other: "Incident"):
        return self.LEVELS[self.severity] < self.LEVELS[other.severity]



    
incidents = [
    Incident("INC-001", "medium"),
    Incident("INC-002", "critical"),
    Incident("INC-003", "low"),
    Incident("INC-004", "high"),
    Incident("INC-005", "critical"),
]
incidents.sort()
print(incidents)
# print(Incident.INCIDENT_TOTAL)

# inc_a = Incident("INC-001", "media")
# inc_b = Incident("INC-001", "critical")
# print(inc_a == inc_b)