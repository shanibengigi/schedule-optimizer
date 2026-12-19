import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

def search(q):
    body = json.dumps({"year": 2027, "q": q}).encode()
    req = Request("https://shnaton.huji.ac.il/api/courses/search-advanced?include=1",
                  data=body, headers={"Content-Type": "application/json"})
    try:
        data = json.loads(urlopen(req).read())
        print(repr(q), "->", len(data), "courses")
    except HTTPError as e:
        print(repr(q), "-> error:", e.read().decode())

def search_body(body):
    req = Request("https://shnaton.huji.ac.il/api/courses/search-advanced?include=1",
                  data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        data = json.loads(urlopen(req).read())
        print(body, "->", len(data), "courses")
    except HTTPError as e:
        print(body, "-> error:", e.read().decode())

faculties = json.loads(urlopen("https://shnaton.huji.ac.il/api/faculties").read())
print(len(faculties), "faculties")
print(faculties[0])