from engine.model import TimeSlot, Option, Choice
import json
from urllib.request import urlopen
from urllib.request import urlopen, Request

def ms_to_minutes(ms: int) -> int:
    return (ms // 1000) // 60

def session_place(session):
    room = session.get("room")
    if room is None:
        return ""
    building = room.get("building")
    if building is None:
        return room["name"]["he"]
    building_name = building["name"]["he"]
    room_name = room["name"]["he"]
    if building_name in room_name:
        return room_name
    return f"{building_name}, {room_name}"

def session_to_slot(session: dict) -> TimeSlot:
    day = session['dayOfWeek']
    start = ms_to_minutes(session['startTime'])
    end = ms_to_minutes(session['endTime'])
    return TimeSlot(day,start,end,place=session_place(session))

def group_to_option(course_number: str, group: dict) -> Option:
    code = f"{course_number}/{group['code']}"
    tags = set()
    slots = []
    for session in group["studySessions"]:
        if session["startTime"] is not None:
            slots.append(session_to_slot(session))
        for teacher in session["teachers"]:
            tags.add(teacher["name"]["he"])
    kind = group["studySessionTypeName"]["he"]
    return Option(code, tuple(slots), frozenset(tags), kind)

def course_to_choices(course_number: str, groups: list, semester: int) -> list[Choice]:
    result = dict()
    for group in groups:
        if group['period'] == semester:
            kind = group["studySessionTypeName"]["en"]
            if kind not in result:
                result[kind] = []
            result[kind].append(group_to_option(course_number,group))
    choices = []
    for kind, options in result.items():
        choices.append(Choice(id=f"{course_number}-{kind}", options=tuple(options)))
    return choices 

def load_course(path: str, course_number: str, semester: int) -> list[Choice]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    groups = list(data.values())[0]
    return course_to_choices(course_number, groups, semester)

def fetch_course(course_number: str, year: int, path: str) -> None:
    course_id = lookup_course_id(course_number, year)
    url = f"https://shnaton.huji.ac.il/api/courses/groups-with-sessions?year={year}&courseIds={course_id}"
    with urlopen(url) as response:
        text = response.read().decode("utf-8")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

def lookup_course(course_number, year):
    url = f"https://shnaton.huji.ac.il/api/courses/code/{course_number}?year={year}"
    with urlopen(url) as response:
        courses = json.load(response)
    if not courses:
        return None
    return courses[0]
    
def lookup_course_id(course_number: str, year: int) -> int:
    return lookup_course(course_number, year)["id"]

def search_courses(query, year):
    body = json.dumps({"year": year, "q": query}).encode("utf-8")
    request = Request(
        "https://shnaton.huji.ac.il/api/courses/search-advanced?include=1",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request) as response:
        courses = json.load(response)
    return [{"code": c["code"], "name": c["name"]["he"]} for c in courses[:10]]