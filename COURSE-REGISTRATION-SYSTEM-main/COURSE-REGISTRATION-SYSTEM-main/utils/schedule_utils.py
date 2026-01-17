from typing import List

from models.class_section import ClassSection
from models.schedule import ScheduleSlot
from utils.json_storage import JSONStorage
from utils.validator import ValidationError


class ScheduleUtils:
    def __init__(self, schedules_path: str):
        self.schedules_path = schedules_path

    def _load_schedules(self) -> List[ScheduleSlot]:
        data = JSONStorage.load_list(self.schedules_path)
        return [ScheduleSlot.from_dict(d) for d in data]

    def get_class_schedule(self, class_section: ClassSection) -> List[ScheduleSlot]:
        schedules = self._load_schedules()
        return [s for s in schedules if s.class_id == class_section.class_id]

    @staticmethod
    def _is_overlap(slot1: ScheduleSlot, slot2: ScheduleSlot) -> bool:
        if slot1.dayOfWeek != slot2.dayOfWeek:
            return False
        # khoảng [start, end)
        return not (
            slot1.endPeriod <= slot2.startPeriod or slot2.endPeriod <= slot1.startPeriod
        )

    def check_conflict(
        self,
        new_class: ClassSection,
        existed_classes: List[ClassSection],
    ) -> None:
        schedules = self._load_schedules()
        new_slots = [s for s in schedules if s.class_id == new_class.class_id]

        for existed in existed_classes:
            existed_slots = [s for s in schedules if s.class_id == existed.class_id]
            for s1 in new_slots:
                for s2 in existed_slots:
                    if self._is_overlap(s1, s2):
                        raise ValidationError(
                            f"Lớp {new_class.class_id} trùng lịch với course_id: {existed.class_id}.",
                            code="SCHEDULE_CONFLICT",
                        )
