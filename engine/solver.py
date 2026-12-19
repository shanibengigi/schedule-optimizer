from engine.model import Option, TimeSlot


def options_conflict(a: Option, b: Option) -> bool:
    """Return True if any slot of a overlaps any slot of b."""
    for slot_a in a.slots:
        for slot_b in b.slots:
             if slot_a.overlaps(slot_b):
                 return True
    return False


def hits_blocked(option: Option, blocked: list[TimeSlot]) -> bool:
    for slot in option.slots:
        for block in blocked:
            if slot.overlaps(block):
                return True
    return False


def solve(list_of_choices, last_options, mone, blocked=()):
    if mone == len(list_of_choices):
        return list(last_options)
    current = list_of_choices[mone]
    for option in current.options:
        has_conflict = False
        if hits_blocked(option, blocked):
                continue
        for last_option in last_options:
            if options_conflict(last_option, option):
                has_conflict = True
        if has_conflict:
            continue
        last_options.append(option)
        result = solve(list_of_choices, last_options, mone + 1, blocked)
        if result is not None:
            return result   
        last_options.pop()  
    return None   

def solve_all(list_of_choices, last_options, mone, blocked=(), results=None,
              max_conflicts=0, conflicts=0):
    if results is None:
        results = []
    if mone == len(list_of_choices):
        results.append(list(last_options))
        return results
    current = list_of_choices[mone]
    for option in current.options:
        if hits_blocked(option, blocked):
            continue
        new_conflicts = 0
        for last_option in last_options:
            if options_conflict(last_option, option):
                new_conflicts += 1
        if conflicts + new_conflicts > max_conflicts:
            continue
        last_options.append(option)
        solve_all(list_of_choices, last_options, mone + 1, blocked, results,
                  max_conflicts, conflicts + new_conflicts)
        last_options.pop()
    return results