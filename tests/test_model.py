from engine.model import TimeSlot


def test_partial_overlap_same_day():
    a = TimeSlot(day=0, start=600, end=720)   # Sun 10:00-12:00
    b = TimeSlot(day=0, start=660, end=780)   # Sun 11:00-13:00
    assert a.overlaps(b)

def test_back_to_back_no_overlap():
    a = TimeSlot(day=1, start=540, end=600)   # Mon 09:00-10:00
    b = TimeSlot(day=1, start=600, end=660)   # Mon 10:00-11:00
    assert not a.overlaps(b)

def test_same_hours_different_days_no_overlap():
    a = TimeSlot(day=0, start=600, end=720)   # Sun 10:00-12:00
    b = TimeSlot(day=1, start=600, end=720)   # Mon 10:00-12:00
    assert not a.overlaps(b)

def test_one_contains_other():
    a = TimeSlot(day=0, start=600, end=840)   # Sun 10:00-14:00
    b = TimeSlot(day=0, start=660, end=780)   # Sun 11:00-13:00
    assert a.overlaps(b)
    

    


