from engine.model import TimeSlot, Option, Choice
from engine.solver import options_conflict, solve, hits_blocked, solve_all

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

def test_solve_finds_schedule_with_backtracking():
    a = Option(id="infi-A", slots=(TimeSlot(day=0, start=600, end=720),))   # Sun 10-12
    b = Option(id="infi-B", slots=(TimeSlot(day=2, start=840, end=960),))   # Tue 14-16
    c = Option(id="linear-C", slots=(TimeSlot(day=0, start=660, end=780),)) # Sun 11-13
    d = Option(id="logic-D", slots=(TimeSlot(day=2, start=900, end=1020),)) # Tue 15-17
    e = Option(id="logic-E", slots=(TimeSlot(day=1, start=540, end=660),))  # Mon 9-11

    infi = Choice(id="infi", options=(a, b))
    linear = Choice(id="linear", options=(c,))
    logic = Choice(id="logic", options=(d, e))

    result = solve([infi, linear, logic], [], 0)
    assert result == [b, c, e]

def test_solve_returns_none_when_impossible():
    x = Option(id="infi-A", slots=(TimeSlot(day=0, start=600, end=720),))
    y = Option(id="linear-A", slots=(TimeSlot(day=0, start=600, end=720),))

    infi = Choice(id="infi", options=(x,))
    linear = Choice(id="linear", options=(y,))

    result = solve([infi, linear], [], 0)
    assert result is None

def test_hits_blocked_scholarship_vs_linear_overlaps():
        scholarship = [TimeSlot(day=1, start=900, end=1020)]
        linear_A = Option(id="linear-A", slots=(TimeSlot(day=1, start=840, end=960),))
        result = hits_blocked (linear_A, scholarship)
        assert result

def test_hits_blocked_scholarship_vs_linear_not_overlaps():
        scholarship = [TimeSlot(day=2, start=900, end=1020)]
        linear_A = Option(id="linear-A", slots=(TimeSlot(day=1, start=840, end=960),))
        result = hits_blocked (linear_A, scholarship)
        assert not result      

def test_solve_skips_blocked_option():
    scholarship = TimeSlot(day=1, start=900, end=1020)
    linear_A = Option(id="linear-A", slots=(TimeSlot(day=1, start=840, end=960),))
    linear_B = Option(id="linear-B", slots=(TimeSlot(day=3, start=600, end=720),))
    linear = Choice(id="linear", options=(linear_A, linear_B))
    result = solve([linear], [], 0, [scholarship])
    assert result == [linear_B]

def test_solve_all_finds_every_schedule():
    a = Option(id="infi-A", slots=(TimeSlot(day=0, start=600, end=720),))
    b = Option(id="infi-B", slots=(TimeSlot(day=1, start=600, end=720),))
    c = Option(id="linear-C", slots=(TimeSlot(day=2, start=600, end=720),))
    infi = Choice(id="infi", options=(a, b))
    linear = Choice(id="linear", options=(c,))
    result = solve_all([infi, linear], [], 0)
    assert result == [[a, c], [b, c]]

def test_solve_all_allows_one_conflict():
    a = Option("a", (TimeSlot(1, 600, 720),))
    b = Option("b", (TimeSlot(1, 660, 780),))
    choices = [Choice("x", (a,)), Choice("y", (b,))]
    assert solve_all(choices, [], 0) == []
    assert solve_all(choices, [], 0, max_conflicts=1) == [[a, b]]