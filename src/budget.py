from datetime import date, datetime, timezone
from threading import Lock

class DailyBudget:
    """In-process cap, resets after process restart. Not a billing guarantee."""
    def __init__(self, limit: int = 20):
        self.limit = limit
        self.day: date | None = None
        self.used = 0
        self.lock = Lock()
    def reserve(self):
        with self.lock:
            today = datetime.now(timezone.utc).date()
            if self.day != today:
                self.day, self.used = today, 0
            if self.used >= self.limit:
                return False
            self.used += 1
            return True
