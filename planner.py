import json
import os
from domains.huji import fetch_course, load_course, course_to_choices

with open("catalog/sessions.json", encoding="utf-8") as f:
    SESSIONS = json.load(f)
from engine.optimizer import best_schedule, top_schedules
from engine.scoring import Preferences, Weights


def load_choices(course_numbers, semester, year):
    choices = []
    for code in course_numbers:
        if code in SESSIONS:
            choices += course_to_choices(code, SESSIONS[code], semester)
            continue
        path = f"data/{code}.json"
        if not os.path.exists(path):
            fetch_course(code, year, path)
        choices += load_course(path, code, semester)
    return choices


def build_schedule(course_numbers: list[str], semester: int, year: int = 2027,
                   prefs: Preferences = Preferences(), weights: Weights = Weights(), blocked=()):
    choices = load_choices(course_numbers, semester, year)
    return best_schedule(choices, prefs, weights, blocked)


def build_top_schedules(course_numbers, semester, year=2027,
                        prefs=Preferences(), weights=Weights(), blocked=(), k=3):
    choices = load_choices(course_numbers, semester, year)
    return top_schedules(choices, prefs, weights, blocked, k)