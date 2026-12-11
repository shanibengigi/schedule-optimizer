from domains.huji import ms_to_minutes,session_to_slot, group_to_option, course_to_choices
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

def test_group_to_option():
    group = {
        "code": "2-01",
        "studySessions": [
            {"dayOfWeek": 2, "startTime": 43200000, "endTime": 49500000,
             "teachers": [{"name": {"en": "Neriah Ben David"}}]}
        ]
    }
    result = group_to_option(group)
    assert result == Option(id="2-01",
                            slots=(TimeSlot(day=2, start=720, end=825),),
                            tags=frozenset({"Neriah Ben David"}))

def test_course_to_choices():
    session = {"dayOfWeek": 4, "startTime": 50400000, "endTime": 56700000, "teachers": []}
    lesson = {"code": "1-03", "period": 1,
              "studySessionTypeName": {"en": "Lesson"}, "studySessions": [session]}
    ex_a = {"code": "2-01", "period": 2,
            "studySessionTypeName": {"en": "Exercise"}, "studySessions": [session]}
    ex_b = {"code": "2-14", "period": 1,
            "studySessionTypeName": {"en": "Exercise"}, "studySessions": [session]}
    ex_c = {"code": "2-15", "period": 1,
            "studySessionTypeName": {"en": "Exercise"}, "studySessions": [session]}
    result = course_to_choices("67109", [lesson, ex_a, ex_b, ex_c], 1)
    assert len(result) == 2
    assert result[0].id == "67109-Lesson"
    assert result[1].id == "67109-Exercise"
    assert len(result[1].options) == 2