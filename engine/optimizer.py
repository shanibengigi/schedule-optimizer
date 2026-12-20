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

def top_schedules(choices, prefs, weights, blocked=(), k=3, max_allowed=3):
    all_schedules = []
    for allowed in range(max_allowed + 1):
        all_schedules = solve_all(choices, [], 0, blocked, [], max_conflicts=allowed)
        if all_schedules != []:
            break
    ranked = sorted(all_schedules, key=lambda schedule: score(schedule, prefs, weights))
    return ranked[:k]