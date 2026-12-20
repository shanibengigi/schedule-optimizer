import os
from fastapi import FastAPI
from engine.model import Option, TimeSlot
from planner import build_top_schedules, load_choices
from engine.solver import always_conflicting, fully_blocked
from engine.scoring import Preferences, Weights, score, days_used, gap_minutes
from fastapi.middleware.cors import CORSMiddleware
from domains.huji import lookup_course,search_courses
from fastapi import FastAPI, HTTPException

def to_rating(score):
    return round(10 / (1 + score / 1000), 1)

import json

with open("catalog/courses.json", encoding="utf-8") as f:
    CATALOG = json.load(f)
NAMES = {course["code"]: course["name"] for course in CATALOG}
if os.path.exists("catalog/updated.json"):
    with open("catalog/updated.json", encoding="utf-8") as f:
        UPDATED = json.load(f)["updated"]
else:
    UPDATED = None
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("ALLOWED_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["GET"],
)
@app.get("/updated")
def updated():
    return {"updated": UPDATED}

@app.get("/hello")
def hello():
    return {"message": "this is shani!"}

def option_to_dict(option: Option) -> dict:
    teachers = []
    for tag in option.tags:
        teachers.append(tag)
    slots = []
    for slot in option.slots:
        slots.append({"day": slot.day, "start": slot.start, "end": slot.end, "place": slot.place})
    return {"id": option.id, "tags": teachers, "slots": slots, "kind": option.kind}
KINDS = {"Lesson": "הרצאה", "Exercise": "תרגול"}


def describe(choice_id):
    code, kind = choice_id.split("-", 1)
    return f"{NAMES.get(code, code)} ({KINDS.get(kind, kind)})"


def explain_failure(list_of_courses, semester, blocked):
    choices = load_choices(list_of_courses, semester, 2027)
    lines = []
    for first, second in always_conflicting(choices):
        lines.append(f"{describe(first)} מתנגש תמיד עם {describe(second)}")
    for choice_id in fully_blocked(choices, blocked):
        lines.append(f"כל הקבוצות של {describe(choice_id)} נופלות בשעות שחסמת")
    if not lines:
        return "אין מערכת אפשרית: יש יותר מדי חפיפות בין הקורסים."
    return "אין מערכת אפשרית. " + ". ".join(lines) + "."

@app.get("/schedule")
def schedule(courses: str, semester: int,
             days_off: str = "", earliest: int = 0,
             latest: int = 1440, preferred: str = "", blocked: str = ""):
    list_of_courses = courses.split(",")
    if days_off != "":
        days_list = []
        for day in days_off.split(","):
            days_list.append(int(day))
        days_off_final = tuple(days_list)
    else:
        days_off_final = tuple()
    if preferred != "":
        tags_final = tuple(preferred.split(","))
    else:
        tags_final = tuple()
    prefs = Preferences(earliest=earliest, latest=latest,
                    days_off=days_off_final, preferred_tags=tags_final)
    blocked_slots = []
    if blocked != "":
        for part in blocked.split(";"):
            day, start, end = part.split("-")
            blocked_slots.append(TimeSlot(int(day), int(start), int(end)))
    results = build_top_schedules(list_of_courses, semester, prefs=prefs, blocked=tuple(blocked_slots))
    if not results:
        return {"error": explain_failure(list_of_courses, semester, tuple(blocked_slots))}
    final = []
    for schedule in results:
        final.append({
            "score": to_rating(score(schedule, prefs, Weights())),
            "days": days_used(schedule),
            "gaps": gap_minutes(schedule, prefs.breaks),
            "options": [option_to_dict(option) for option in schedule],
        })
    return final

@app.get("/course/{course_number}")
def course(course_number: str, year: int = 2027):
    if course_number not in NAMES:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"code": course_number, "name": NAMES[course_number]}

@app.get("/search")
def search(q: str, year: int = 2027):
    results = []
    for course in CATALOG:
        if course["code"].startswith(q) or q in course["name"]:
            results.append(course)
        if len(results) == 10:
            break
    return results