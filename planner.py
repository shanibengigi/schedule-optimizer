import os
from domains.huji import fetch_course, load_course
from engine.optimizer import best_schedule
from engine.scoring import Preferences, Weights

def build_schedule(course_numbers: list[str], semester: int, year: int = 2027,
                   prefs: Preferences = Preferences(), weights: Weights = Weights(), blocked=()):
    choices = []
    for code in course_numbers:
        path = f"data/{code}.json"
        if not os.path.exists(path):
            fetch_course(code, year, path)
        choices += load_course(path, code, semester)
    return best_schedule(choices, prefs, weights, blocked)