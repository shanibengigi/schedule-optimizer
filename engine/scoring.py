from engine.model import Option


def days_used(schedule: list[Option]) -> int:
    """Return how many different days the schedule uses."""
    days = set()
    for option in schedule:
        for slot in option.slots:
            days.add(slot.day)
    return len(days)


def gap_minutes(schedule: list[Option], breaks=()) -> int:
    """Return total free minutes between classes on the same day,
    not counting time inside preferred breaks."""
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
        latest_end = None
        for slot in slots:
            if latest_end is not None and slot.start > latest_end:
                gap_start = latest_end
                gap_end = slot.start
                gap = gap_end - gap_start
                for (b_start, b_end) in breaks:
                    overlap = min(gap_end, b_end) - max(gap_start, b_start)
                    if overlap > 0:
                        gap -= overlap
                free_time += gap
            if latest_end is None or slot.end > latest_end:
                latest_end = slot.end
    return free_time


def minutes_before(schedule: list[Option], earliest: int) -> int:
    return overlap_minutes(schedule, 0, earliest)


def minutes_after(schedule: list[Option], latest: int) -> int:
    return overlap_minutes(schedule, latest, 24*60)

def overlap_minutes(schedule: list[Option], window_start: int, window_end: int) -> int:
    total = 0
    for option in schedule:
        for slot in option.slots:
            overlap = min(slot.end, window_end) - max(slot.start, window_start)
            if overlap > 0 :
                total += overlap
    return total

def days_off_violated(schedule: list[Option], days_off=()) -> int:
    days = set()
    for option in schedule:
        for slot in option.slots:
            days.add(slot.day)
    count = 0
    for day in days_off:
        if day in days:
            count += 1
    return count

def preferred_matches(schedule: list[Option], preferred=()) -> int:
    count = 0
    for option in schedule:
            for tag in option.tags:
                if tag in preferred:
                    count += 1
                    break
    return count
def conflict_minutes(schedule: list[Option]) -> int:
    total = 0
    for i in range(len(schedule)):
        for j in range(i + 1, len(schedule)):
            for a in schedule[i].slots:
                for b in schedule[j].slots:
                    if a.day == b.day:
                        overlap = min(a.end, b.end) - max(a.start, b.start)
                        if overlap > 0:
                            total += overlap
    return total

from dataclasses import dataclass

@dataclass(frozen=True)
class Preferences:
    earliest: int = 0
    latest: int = 24 * 60
    breaks: tuple = ()
    days_off: tuple = ()
    preferred_tags: tuple = ()

@dataclass(frozen=True)
class Weights:
    day: int = 60
    gap_minute: int = 1
    early_minute: int = 1
    late_minute: int = 1
    day_off_violated: int = 120
    preferred_match: int = -30
    conflict_minute: int = 10

def score(schedule, prefs: Preferences, weights: Weights) -> int:
    days_cost = days_used(schedule) * weights.day
    violates_days_cost = days_off_violated(schedule,prefs.days_off) * weights.day_off_violated
    gap_minute_cost = gap_minutes(schedule,prefs.breaks) * weights.gap_minute
    early_minute_cost = minutes_before(schedule,prefs.earliest) * weights.early_minute
    late_minute_cost = minutes_after(schedule,prefs.latest) * weights.late_minute
    preferred_match_cost = preferred_matches(schedule,prefs.preferred_tags) * weights.preferred_match
    conflict_cost = conflict_minutes(schedule) * weights.conflict_minute
    result = (days_cost + violates_days_cost + gap_minute_cost
            + early_minute_cost + late_minute_cost + preferred_match_cost
            + conflict_cost)
    return result
