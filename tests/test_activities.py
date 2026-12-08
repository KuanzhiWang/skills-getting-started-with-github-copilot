import pytest
from fastapi.testclient import TestClient

from src.app import app, activities


@pytest.fixture(autouse=True)
def reset_activities():
    original = {
        name: {
            "description": data["description"],
            "schedule": data["schedule"],
            "max_participants": data["max_participants"],
            "participants": list(data["participants"]),
        }
        for name, data in activities.items()
    }
    yield
    activities.clear()
    activities.update(original)


client = TestClient(app)


def test_list_activities_includes_new_clubs():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Soccer Team" in data
    assert "Drama Club" in data
    assert "Debate Team" in data
    assert len(data) >= 4


def test_signup_rejects_duplicate_student():
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "michael@mergington.edu"},
    )
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"]


def test_signup_and_unregister():
    email = "newstudent@mergington.edu"
    signup = client.post("/activities/Art Studio/signup", params={"email": email})
    assert signup.status_code == 200
    assert email in activities["Art Studio"]["participants"]

    unregister = client.delete(
        "/activities/Art Studio/unregister",
        params={"email": email},
    )
    assert unregister.status_code == 200
    assert email not in activities["Art Studio"]["participants"]
