from domains.huji import (ms_to_minutes,session_to_slot,group_to_option, 
                          course_to_choices, load_course,session_place)
from engine.model import TimeSlot, Option, Choice
import json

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

def test_group_to_option():
    group = {
        "code": "2-01",
        "studySessions": [
            {"dayOfWeek": 2, "startTime": 43200000, "endTime": 49500000,
             "teachers": [{"name": {"en": "Neriah Ben David", "he": "נריה בן דוד"}}]}        ],
        "studySessionTypeName": {"he": "תרגיל"}
    }
    result = group_to_option("67109", group)
    assert result == Option(id="67109/2-01",
                        slots=(TimeSlot(day=2, start=720, end=825),),
                        tags=frozenset({"נריה בן דוד"}),
                        kind="תרגיל")

def test_course_to_choices():
    session = {"dayOfWeek": 4, "startTime": 50400000, "endTime": 56700000, "teachers": []}
    lesson = {"code": "1-03", "period": 1,
              "studySessionTypeName": {"en": "Lesson", "he": "הרצאה"}, "studySessions": [session]}
    ex_a = {"code": "2-01", "period": 2,
            "studySessionTypeName": {"en": "Exercise", "he": "תרגיל"}, "studySessions": [session]}
    ex_b = {"code": "2-14", "period": 1,
            "studySessionTypeName": {"en": "Exercise", "he": "תרגיל"}, "studySessions": [session]}
    ex_c = {"code": "2-15", "period": 1,
            "studySessionTypeName": {"en": "Exercise", "he": "תרגיל"}, "studySessions": [session]}
    result = course_to_choices("67109", [lesson, ex_a, ex_b, ex_c], 1)
    assert len(result) == 2
    assert result[0].id == "67109-Lesson"
    assert result[1].id == "67109-Exercise"
    assert len(result[1].options) == 2

def test_load_course(tmp_path):
    session = {"dayOfWeek": 4, "startTime": 50400000, "endTime": 56700000, "teachers": []}
    lesson = {"code": "1-03", "period": 1,
              "studySessionTypeName": {"en": "Lesson", "he": "הרצאה"}, "studySessions": [session]}
    data = {"353874": [lesson]}
    path = tmp_path / "course.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    result = load_course(str(path), "67109", 1)
    assert len(result) == 1
    assert result[0].id == "67109-Lesson"
    assert result[0].options[0].id == "67109/1-03"
    
def test_session_place():
    session = {"room": {"name": {"he": "C220"}, "building": {"name": {"he": "הנדסה"}}}}
    assert session_place(session) == "הנדסה, C220"


def test_session_place_no_room():
    assert session_place({"room": None}) == ""