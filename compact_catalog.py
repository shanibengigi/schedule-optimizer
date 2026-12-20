import json
import os
from datetime import date


def compact_room(room):
    if room is None:
        return None
    building = room.get("building")
    return {
        "name": {"he": room["name"]["he"]},
        "building": {"name": {"he": building["name"]["he"]}} if building else None,
    }


def compact_session(session):
    return {
        "dayOfWeek": session["dayOfWeek"],
        "startTime": session["startTime"],
        "endTime": session["endTime"],
        "room": compact_room(session.get("room")),
        "teachers": [{"name": {"he": t["name"]["he"]}} for t in session["teachers"]],
    }


def compact_group(group):
    return {
        "code": group["code"],
        "period": group["period"],
        "studySessionTypeName": group["studySessionTypeName"],
        "studySessions": [compact_session(s) for s in group["studySessions"]],
    }


def main():
    result = {}
    for name in os.listdir("data"):
        if not name.endswith(".json"):
            continue
        code = name[:-5]
        with open(f"data/{name}", encoding="utf-8") as f:
            data = json.load(f)
        groups = list(data.values())[0]
        result[code] = [compact_group(g) for g in groups]
    with open("catalog/sessions.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, separators=(",", ":"))
    with open("catalog/updated.json", "w", encoding="utf-8") as f:
        json.dump({"updated": date.today().isoformat()}, f)
    print("courses:", len(result))


if __name__ == "__main__":
    main()