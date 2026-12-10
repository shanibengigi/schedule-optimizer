from engine.model import Option


def days_used(schedule: list[Option]) -> int:
    """Return how many different days the schedule uses."""
    days = set()
    for option in schedule:
        for slot in option.slots:
            days.add(slot.day)
    return len(days)


def gap_minutes(schedule: list[Option]) -> int:
    """Return total free minutes between classes on the same day."""
    by_day = dict()
    for i in range(5):
        by_day[i] = []
    for option in schedule:
        for slot in option.slots:
            by_day[slot.day].append(slot)
    for slots in by_day.values():
        slots.sort(key=lambda s: s.start)
    free_time = 0
    for slots in by_day.values():
        for i in range (len(slots)-1):
            free_time = free_time + (slots[i+1].start- slots[i].end)
    return free_time


def minutes_before(schedule: list[Option], earliest: int) -> int:
    total = 0
    for option in schedule:
        for slot in option.slots:
            before = min(slot.end, earliest) - slot.start
            if before > 0 :
                total += before
    return total


def minutes_after(schedule: list[Option], latest: int) -> int:
    total = 0
    for option in schedule:
        for slot in option.slots:
            after = slot.end - max(slot.start, latest) 
            if after > 0 :
                total += after
    return total