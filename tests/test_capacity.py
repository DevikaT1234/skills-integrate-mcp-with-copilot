import copy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture(autouse=True)
def restore_activities():
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


@pytest.fixture
def client():
    return TestClient(app)


def test_signup_below_capacity_succeeds(client):
    activity = activities["Math Club"]
    activity["participants"] = ["student1@mergington.edu"] * 9

    response = client.post(
        "/activities/Math Club/signup",
        params={"email": "newstudent@mergington.edu"},
    )

    assert response.status_code == 200
    assert "newstudent@mergington.edu" in activity["participants"]


def test_signup_at_capacity_succeeds_when_one_spot_remains(client):
    activity = activities["Math Club"]
    activity["participants"] = [
        f"student{i}@mergington.edu" for i in range(9)
    ]

    response = client.post(
        "/activities/Math Club/signup",
        params={"email": "newstudent@mergington.edu"},
    )

    assert response.status_code == 200
    assert len(activity["participants"]) == activity["max_participants"]


def test_duplicate_signup_is_reported_before_capacity(client):
    activity = activities["Math Club"]
    activity["participants"] = [
        f"student{i}@mergington.edu" for i in range(activity["max_participants"])
    ]
    duplicate_email = activity["participants"][0]

    response = client.post(
        "/activities/Math Club/signup",
        params={"email": duplicate_email},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up"


def test_signup_to_full_activity_is_rejected(client):
    activity = activities["Math Club"]
    activity["participants"] = [
        f"student{i}@mergington.edu" for i in range(activity["max_participants"])
    ]

    response = client.post(
        "/activities/Math Club/signup",
        params={"email": "newstudent@mergington.edu"},
    )

    assert response.status_code == 409
    assert "full" in response.json()["detail"].lower()
