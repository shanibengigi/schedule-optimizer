from fastapi import FastAPI
from engine.model import Option
from planner import build_schedule
from engine.scoring import Preferences
from fastapi.middleware.cors import CORSMiddleware
from domains.huji import lookup_course,search_courses
from fastapi import FastAPI, HTTPException

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET"],
)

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

@app.get("/schedule")
def schedule(courses: str, semester: int,
             days_off: str = "", earliest: int = 0,
             latest: int = 1440, preferred: str = ""):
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
    result = build_schedule(list_of_courses,semester,prefs=prefs)
    if result is None:
        return {"error": "No valid schedule"}
    final = []
    for option in result:
        final.append(option_to_dict(option))
    return final

@app.get("/course/{course_number}")
def course(course_number: str, year: int = 2027):
    info = lookup_course(course_number, year)
    if info is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"code": info["code"], "name": info["name"]["he"]}

@app.get("/search")
def search(q: str, year: int = 2027):
    return search_courses(q, year)