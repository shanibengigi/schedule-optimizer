import json
import os
import time
from urllib.request import Request, urlopen

BASE = "https://shnaton.huji.ac.il/api"
YEAR = 2027


def get_faculties():
    return json.loads(urlopen(f"{BASE}/faculties").read())


def get_faculty_courses(faculty_code):
    body = json.dumps({"year": YEAR, "facultyCodes": [faculty_code]}).encode()
    req = Request(f"{BASE}/courses/search-advanced?include=1",
                  data=body, headers={"Content-Type": "application/json"})
    return json.loads(urlopen(req).read())


def get_sessions(course_ids):
    url = (f"{BASE}/courses/groups-with-sessions?year={YEAR}&courseIds="
           + ",".join(str(i) for i in course_ids))
    for attempt in range(3):
        try:
            return json.loads(urlopen(url, timeout=60).read())
        except Exception as e:
            print("  retry", attempt + 1, "after error:", e)
            time.sleep(5)
    raise RuntimeError("failed 3 times")


def main():
    os.makedirs("catalog", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    all_courses = {}
    for faculty in get_faculties():
        for course in get_faculty_courses(faculty["code"]):
            all_courses[course["id"]] = course
        print("faculty", faculty["code"], "done")
        time.sleep(1)

    index = [{"code": c["code"], "name": c["name"]["he"]} for c in all_courses.values()]
    with open("catalog/courses.json", "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)
    print("courses:", len(index))

    ids = list(all_courses.keys())
    for start in range(0, len(ids), 10):
        batch = ids[start:start + 10]
        batch = [i for i in batch
                 if not os.path.exists(f"data/{all_courses[i]['code']}.json")]
        if not batch:
            continue
        data = get_sessions(batch)
        for course_id, groups in data.items():
            code = all_courses[int(course_id)]["code"]
            with open(f"data/{code}.json", "w", encoding="utf-8") as f:
                json.dump({course_id: groups}, f, ensure_ascii=False)
        print("sessions", start + len(batch), "/", len(ids))
        time.sleep(1)

if __name__ == "__main__":
    main()