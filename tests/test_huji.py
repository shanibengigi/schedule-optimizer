from domains.huji import ms_to_minutes,session_to_slot
from engine.model import TimeSlot, Option, Choice


def test_ms_to_minutes_1():
    result = ms_to_minutes(43200000)
    assert result == 720

def test_ms_to_minutes_2():
    result = ms_to_minutes(50400000)
    assert result == 840

def test_session_to_slot():
    session = {"dayOfWeek": 2, "startTime": 43200000, "endTime": 49500000}
    result = session_to_slot(session)
    assert result == TimeSlot(day=2, start=720, end=825)