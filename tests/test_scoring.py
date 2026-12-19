from engine.model import TimeSlot, Option
from engine.scoring import (days_used, gap_minutes, minutes_before,
                            minutes_after,overlap_minutes, days_off_violated,preferred_matches,
                            Preferences, score ,Weights,conflict_minutes)

def test_three_days():
    x = Option(id="infi", slots=(TimeSlot(day=0, start=600, end=720),))    # Sun 10-12
    y = Option(id="linear", slots=(TimeSlot(day=1, start=600, end=720),))  # Mon 10-12
    z = Option(id="logic", slots=(TimeSlot(day=2, start=600, end=720),))   # Tue 10-12
    assert days_used([x, y, z]) == 3

def test_two_days():
    x = Option(id="infi", slots=(TimeSlot(day=0, start=600, end=720),))    # Sun 10-12
    y = Option(id="linear", slots=(TimeSlot(day=0, start=720, end=840),))  # Sun 12-14
    z = Option(id="logic", slots=(TimeSlot(day=1, start=600, end=720),))   # Mon 10-12
    assert days_used([x, y, z]) == 2

def test_gap_between_classes():
    x = Option(id="infi", slots=(TimeSlot(day=0, start=600, end=720),))    # Sun 10-12
    y = Option(id="linear", slots=(TimeSlot(day=0, start=840, end=960),))  # Sun 14-16
    assert gap_minutes([x, y]) == 120


def test_no_gap_back_to_back():
    x = Option(id="infi", slots=(TimeSlot(day=0, start=600, end=720),))    # Sun 10-12
    y = Option(id="linear", slots=(TimeSlot(day=0, start=720, end=840),))  # Sun 12-14
    assert gap_minutes([x, y]) == 0

def test_overlap_minutes():
    x = Option(id="infi", slots=(TimeSlot(day=0, start=660, end=780),))    # Sun 11-13
    y = Option(id="linear", slots=(TimeSlot(day=1, start=750, end=840),))  # Mon 12:30-14
    z = Option(id="logic", slots=(TimeSlot(day=2, start=840, end=960),))   # Tue 14-16
    schedule = [x,y,z]
    result = overlap_minutes(schedule,720,780)
    assert result == 90

def test_minutes_before():
    x = Option(id="infi", slots=(TimeSlot(day=0, start=510, end=600),))    # Sun 8:30-10
    y = Option(id="linear", slots=(TimeSlot(day=0, start=540, end=660),))  # Sun 9-11
    z = Option(id="logic", slots=(TimeSlot(day=1, start=720, end=840),))   # Mon 12-14
    schedule = [x,y,z]
    result = minutes_before(schedule, 600)
    assert result == 150

def test_minutes_after():
    x = Option(id="infi", slots=(TimeSlot(day=0, start=1020, end=1140),))    # Sun 17-19
    y = Option(id="linear", slots=(TimeSlot(day=0, start=1140, end=1200),))  # Sun 19-20
    z = Option(id="logic", slots=(TimeSlot(day=1, start=600, end=720),))   # Mon 10-12
    schedule = [x,y,z]
    result = minutes_after(schedule, 1080)
    assert result == 120

def test_gap_fully_inside_break():
    a = Option(id="a", slots=(TimeSlot(day=0, start=600, end=720),))  # 10-12
    b = Option(id="b", slots=(TimeSlot(day=0, start=780, end=900),))  # 13-15
    assert gap_minutes([a, b], [(720, 780)]) == 0

def test_gap_partly_inside_break():
    a = Option(id="a", slots=(TimeSlot(day=0, start=600, end=720),))  # 10-12
    b = Option(id="b", slots=(TimeSlot(day=0, start=840, end=960),))  # 14-16
    assert gap_minutes([a, b], [(720, 780)]) == 60

def test_gap_without_breaks_unchanged():
    a = Option(id="a", slots=(TimeSlot(day=0, start=600, end=720),))
    b = Option(id="b", slots=(TimeSlot(day=0, start=840, end=960),))
    assert gap_minutes([a, b]) == 120

def test_days_off_violated():
    x = Option(id="infi", slots=(TimeSlot(day=0, start=600, end=720),))    # Sun 10-12
    y = Option(id="linear", slots=(TimeSlot(day=1, start=840, end=960),))  # Mon 14-16
    z = Option(id="logic", slots=(TimeSlot(day=0, start=960, end=1080),))  # Sun 16-18
    schedule = [x, y, z]
    result = days_off_violated(schedule, (0, 4))  # prefer Sun and Thu off
    assert result == 1

def test_preferred_matches():
    x = Option(id="linear-A", slots=(TimeSlot(day=0, start=600, end=720),),
               tags=frozenset({"prof-cohen"}))
    y = Option(id="infi-B", slots=(TimeSlot(day=1, start=600, end=720),),
               tags=frozenset({"prof-levi"}))
    z = Option(id="logic-A", slots=(TimeSlot(day=2, start=600, end=720),),
               tags=frozenset({"prof-cohen", "prof-levi"}))
    schedule = [x, y, z]
    assert preferred_matches(schedule, ["prof-cohen"]) == 2
    assert preferred_matches(schedule, ["prof-cohen", "prof-levi"]) == 3

    def test_score_combines_everything():
        infi = Option(id="infi", slots=(TimeSlot(day=0, start=540, end=660),),
                    tags=frozenset({"prof-cohen"}))                          # Sun 9-11
        linear = Option(id="linear", slots=(TimeSlot(day=0, start=720, end=840),))  # Sun 12-14
        logic = Option(id="logic", slots=(TimeSlot(day=1, start=600, end=720),))    # Mon 10-12
        algebra = Option(id="algebra", slots=(TimeSlot(day=2, start=600, end=720),))  # Tue 10-12
        schedule = [infi, linear, logic, algebra]
        prefs = Preferences(earliest=600, preferred_tags=("prof-cohen",))
        assert score(schedule, prefs, Weights()) == 270

def test_conflict_minutes():
    a = Option("a", (TimeSlot(1, 600, 720),))
    b = Option("b", (TimeSlot(1, 660, 780),))
    assert conflict_minutes([a, b]) == 60