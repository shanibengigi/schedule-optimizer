from engine.model import Option


def options_conflict(a: Option, b: Option) -> bool:
    """Return True if any slot of a overlaps any slot of b."""
    for slot_a in a.slots:
        for slot_b in b.slots:
             if slot_a.overlaps(slot_b):
                 return True
    return False



