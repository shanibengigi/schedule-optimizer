from engine.model import TimeSlot, Option, Choice

def ms_to_minutes(ms: int) -> int:
    return (ms // 1000) // 60

def session_to_slot(session: dict) -> TimeSlot:
    day = session['dayOfWeek']
    start = ms_to_minutes(session['startTime'])
    end = ms_to_minutes(session['endTime'])
    return TimeSlot(day,start,end)