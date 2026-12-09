from engine.model import TimeSlot, Option
from engine.scoring import days_used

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