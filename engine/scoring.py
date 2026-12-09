from engine.model import Option


def days_used(schedule: list[Option]) -> int:
    """Return how many different days the schedule uses."""
    days = set()
    for option in schedule:
        for slot in option.slots:
            days.add(slot.day)
    return len(days)
