

from planner import build_schedule

best = build_schedule(["67109", "67504"], 2)
print([option.id for option in best])