from dataclasses import dataclass


@dataclass(frozen=True)
class TimeSlot:
    """A block of time on a specific day."""
    day: int     # 0 = Sunday ... 4 = Thursday
    start: int   # minutes from midnight, e.g. 10:00 -> 600
    end: int
    place: str = ""

    def overlaps(self, other: "TimeSlot") -> bool:
        return (self.day == other.day
                and self.start < other.end
                and other.start < self.end)


@dataclass(frozen=True)
class Option:
    """One possible choice, e.g. a specific tutorial group."""
    id: str
    slots: tuple[TimeSlot, ...]
    tags: frozenset[str] = frozenset()
    kind: str = ""


@dataclass(frozen=True)
class Choice:
    """Something we must pick exactly one option for, e.g. a course's tutorial."""
    id: str
    options: tuple[Option, ...]



