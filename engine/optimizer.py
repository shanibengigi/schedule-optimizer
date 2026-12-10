from engine.solver import solve_all
from engine.scoring import score, Preferences, Weights

def best_schedule(choices, prefs, weights, blocked=()):
    all_schedules = solve_all(choices,[],0,blocked, [])
    if all_schedules == [] :
        return None
    minimum = float("inf")
    best = []
    for schedule in all_schedules:
        grade = score(schedule,prefs,weights)
        if grade < minimum:
            minimum = grade
            best = schedule
    return best

