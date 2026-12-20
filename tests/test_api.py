from fastapi.testclient import TestClient
from api import app, option_to_dict
from engine.model import Option, TimeSlot

client = TestClient(app)

def test_hello():
    response = client.get("/hello")
    assert response.status_code == 200
    assert "message" in response.json()

def test_option_to_dict():
    option = Option(id="67109/1-01",
                    slots=(TimeSlot(day=1, start=720, end=825),),
                    tags=frozenset({"Noam Shenwald"}))
    assert option_to_dict(option) == {
        "id": "67109/1-01",
        "tags": ["Noam Shenwald"],
        "slots": [{"day": 1, "start": 720, "end": 825,"place": ""}],
        "kind": "",
    }

def test_schedule_requires_courses():
    response = client.get("/schedule?semester=2")
    assert response.status_code == 422
    
def test_updated():
    response = client.get("/updated")
    assert response.status_code == 200
    assert "updated" in response.json()