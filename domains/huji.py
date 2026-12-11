from engine.model import TimeSlot, Option, Choice

def ms_to_minutes(ms: int) -> int:
    return (ms // 1000) // 60

def session_to_slot(session: dict) -> TimeSlot:
    day = session['dayOfWeek']
    start = ms_to_minutes(session['startTime'])
    end = ms_to_minutes(session['endTime'])
    return TimeSlot(day,start,end)

def group_to_option(group: dict) -> Option:
    code = group["code"]
    tags = set()
    slots = []
    for session in group["studySessions"]:
        slots.append (session_to_slot(session)) 
        for teacher in session["teachers"]:
            tags.add(teacher["name"]["en"])
    return Option(code, tuple(slots), frozenset(tags))
    
