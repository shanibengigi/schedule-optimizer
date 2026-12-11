from domains.huji import load_course
from engine.optimizer import best_schedule
from engine.scoring import Preferences, Weights

choices = (load_course("data/67109.json", "67109", 2)
           + load_course("data/67504.json", "67504", 2))
for choice in choices:
    print(choice.id, [option.id for option in choice.options])

best = best_schedule(choices, Preferences(days_off=(2,)), Weights())
print("Best:", [option.id for option in best])
