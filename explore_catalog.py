import json
from urllib.request import urlopen

with open("catalog/faculty_012.json", encoding="utf-8") as f:
    courses = json.load(f)

ids = [str(c["id"]) for c in courses[:3]]
url = ("https://shnaton.huji.ac.il/api/courses/groups-with-sessions?year=2027&courseIds="
       + ",".join(ids))
data = json.loads(urlopen(url).read())
print("asked:", ids)
print("got:", list(data.keys()))
for course_id, groups in data.items():
    sessions = sum(len(g["studySessions"]) for g in groups)
    print(course_id, "groups:", len(groups), "sessions:", sessions)