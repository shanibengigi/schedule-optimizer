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


def main():
    os.makedirs("catalog", exist_ok=True)
    total = 0
    for faculty in get_faculties():
        code = faculty["code"]
        courses = get_faculty_courses(code)
        with open(f"catalog/faculty_{code}.json", "w", encoding="utf-8") as f:
            json.dump(courses, f, ensure_ascii=False)
        print(code, faculty["name"]["he"], len(courses))
        total += len(courses)
        time.sleep(1)
    print("total:", total)


if __name__ == "__main__":
    main()