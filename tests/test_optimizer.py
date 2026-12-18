from engine.model import TimeSlot, Option, Choice
from engine.scoring import Preferences, Weights
from engine.optimizer import best_schedule, top_schedules

def test_best_schedule_prefers_fewer_days():
    a = Option(id="infi-A", slots=(TimeSlot(day=0, start=600, end=720),))
    b = Option(id="infi-B", slots=(TimeSlot(day=1, start=600, end=720),))
    c = Option(id="linear-C", slots=(TimeSlot(day=0, start=720, end=840),))
    infi = Choice(id="infi", options=(b, a))
    linear = Choice(id="linear", options=(c,))
    result = best_schedule([infi, linear], Preferences(), Weights())
    assert result == [a, c]

def test_top_schedules_sorted_by_score():
    a = Option(id="infi-A", slots=(TimeSlot(day=0, start=600, end=720),))
    b = Option(id="infi-B", slots=(TimeSlot(day=1, start=600, end=720),))
    c = Option(id="linear-C", slots=(TimeSlot(day=0, start=720, end=840),))
    infi = Choice(id="infi", options=(b, a))
    linear = Choice(id="linear", options=(c,))
    result = top_schedules([infi, linear], Preferences(), Weights(), k=2)
    assert result == [[a, c], [b, c]]