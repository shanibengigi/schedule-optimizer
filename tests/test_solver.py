from engine.model import TimeSlot, Option
from engine.solver import options_conflict

def test_overlap():
    infi1 = Option(id="infi-tirgul-1", slots=(
    TimeSlot(day=0, start=600, end=720),   # Sun 10:00-12:00
    TimeSlot(day=3, start=600, end=660),   # Wed 10:00-11:00
    ))
    linear1 = Option(id="linear-tirgul-1", slots=(
    TimeSlot(day=0, start=660, end=780),   # Sun 11:00-13:00
    ))
    assert options_conflict(infi1, linear1)

def test_no_overlap():
    infi2 = Option(id="infi-tirgul-2", slots=(
    TimeSlot(day=2, start=840, end=960),   # Tue 14:00-16:00
    ))
    linear1 = Option(id="linear-tirgul-1", slots=(
    TimeSlot(day=0, start=660, end=780),   # Sun 11:00-13:00
    ))
    assert not options_conflict(infi2, linear1)


