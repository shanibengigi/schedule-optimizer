from fastapi import FastAPI
from engine.model import Option
from planner import build_schedule

app = FastAPI()

@app.get("/hello")
def hello():
    return {"message": "this is shani!"}

def option_to_dict(option: Option) -> dict:
    teachers = []
    for tag in option.tags:
        teachers.append(tag)
    slots = []
    for slot in option.slots:
        slots.append({"day": slot.day, "start": slot.start, "end": slot.end})
    return {"id": option.id, "tags": teachers, "slots": slots}

@app.get("/schedule")
def schedule(courses: str, semester: int):
    list_of_courses = courses.split(",")
    result = build_schedule(list_of_courses,semester)
    if result is None:
        return {"error": "No valid schedule"}
    final = []
    for option in result:
        final.append(option_to_dict(option))
    return final