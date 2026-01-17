from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class ScheduleSlot:
    schedule_id: int
    class_id: int
    dayOfWeek: int
    startPeriod: int
    endPeriod: int

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "ScheduleSlot":
        return ScheduleSlot(
            schedule_id=int(data["schedule_id"]),
            class_id=int(data["class_id"]),
            dayOfWeek=int(data["dayOfWeek"]),
            startPeriod=int(data["startPeriod"]),
            endPeriod=int(data["endPeriod"]),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schedule_id": self.schedule_id,
            "class_id": self.class_id,
            "dayOfWeek": self.dayOfWeek,
            "startPeriod": self.startPeriod,
            "endPeriod": self.endPeriod,
        }
