"""
Test suite for the Mergington High School Activities API.
Covers GET, POST, and DELETE endpoints plus success and error cases.
"""

from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)


class TestGetActivities:
    def test_get_activities_returns_200(self):
        response = client.get("/activities")
        assert response.status_code == 200

    def test_get_activities_returns_dict(self):
        response = client.get("/activities")
        assert isinstance(response.json(), dict)

    def test_get_activities_contains_expected_fields(self):
        response = client.get("/activities")
        activities = response.json()

        for activity_data in activities.values():
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)

    def test_get_activities_contains_all_activities(self):
        response = client.get("/activities")
        activities = response.json()

        expected_activities = [
            "Chess Club",
            "Programming Class",
            "Gym Class",
            "Basketball Team",
            "Tennis Club",
            "Art Studio",
            "Drama Club",
            "Debate Team",
            "Science Club",
        ]

        for activity in expected_activities:
            assert activity in activities


class TestSignupForActivity:
    def test_signup_for_activity_returns_200(self):
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "newstudent@mergington.edu"},
        )
        assert response.status_code == 200

    def test_signup_for_activity_returns_success_message(self):
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "student1@mergington.edu"},
        )

        data = response.json()
        assert "message" in data
        assert "Signed up" in data["message"]
        assert "student1@mergington.edu" in data["message"]

    def test_signup_for_nonexistent_activity_returns_404(self):
        response = client.post(
            "/activities/Nonexistent Activity/signup",
            params={"email": "student@mergington.edu"},
        )
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_signup_already_signed_up_returns_400(self):
        email = "testduplicate@mergington.edu"

        client.post(
            "/activities/Chess Club/signup",
            params={"email": email},
        )

        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": email},
        )

        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]

    def test_signup_adds_participant_to_activity(self):
        email = "verify@mergington.edu"

        response_before = client.get("/activities")
        initial_count = len(response_before.json()["Chess Club"]["participants"])

        client.post(
            "/activities/Chess Club/signup",
            params={"email": email},
        )

        response_after = client.get("/activities")
        final_count = len(response_after.json()["Chess Club"]["participants"])

        assert final_count == initial_count + 1

    def test_signup_preserves_existing_participants(self):
        response_before = client.get("/activities")
        initial_participants = response_before.json()["Chess Club"]["participants"].copy()

        client.post(
            "/activities/Chess Club/signup",
            params={"email": "preserve@mergington.edu"},
        )

        response_after = client.get("/activities")
        final_participants = response_after.json()["Chess Club"]["participants"]

        for participant in initial_participants:
            assert participant in final_participants


class TestUnregisterFromActivity:
    def test_unregister_from_activity_returns_200(self):
        email = "unregister@mergington.edu"

        client.post(
            "/activities/Art Studio/signup",
            params={"email": email},
        )

        response = client.delete(
            "/activities/Art Studio/signup",
            params={"email": email},
        )
        assert response.status_code == 200

    def test_unregister_returns_success_message(self):
        email = "unregtest@mergington.edu"

        client.post(
            "/activities/Drama Club/signup",
            params={"email": email},
        )

        response = client.delete(
            "/activities/Drama Club/signup",
            params={"email": email},
        )

        data = response.json()
        assert "message" in data
        assert "Unregistered" in data["message"]
        assert email in data["message"]

    def test_unregister_from_nonexistent_activity_returns_404(self):
        response = client.delete(
            "/activities/Nonexistent Activity/signup",
            params={"email": "student@mergington.edu"},
        )
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_unregister_not_signed_up_returns_400(self):
        response = client.delete(
            "/activities/Debate Team/signup",
            params={"email": "notsignedup@mergington.edu"},
        )
        assert response.status_code == 400
        assert "not signed up" in response.json()["detail"]

    def test_unregister_removes_participant(self):
        email = "removeme@mergington.edu"
        activity = "Tennis Club"

        client.post(
            f"/activities/{activity}/signup",
            params={"email": email},
        )

        response = client.get("/activities")
        assert email in response.json()[activity]["participants"]

        client.delete(
            f"/activities/{activity}/signup",
            params={"email": email},
        )

        response = client.get("/activities")
        assert email not in response.json()[activity]["participants"]

    def test_unregister_preserves_other_participants(self):
        email_to_remove = "remove@mergington.edu"
        activity = "Science Club"

        response_before = client.get("/activities")
        initial_participants = response_before.json()[activity]["participants"].copy()

        client.post(
            f"/activities/{activity}/signup",
            params={"email": email_to_remove},
        )

        client.delete(
            f"/activities/{activity}/signup",
            params={"email": email_to_remove},
        )

        response_after = client.get("/activities")
        final_participants = response_after.json()[activity]["participants"]

        for participant in initial_participants:
            assert participant in final_participants


class TestRootEndpoint:
    def test_root_returns_redirect(self):
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307

    def test_root_redirects_to_index_html(self):
        response = client.get("/", follow_redirects=False)
        assert "/static/index.html" in response.headers.get("location", "")


class TestIntegration:
    def test_full_signup_workflow(self):
        email = "workflow@mergington.edu"
        activity = "Gym Class"

        response_before = client.get("/activities")
        initial_count = len(response_before.json()[activity]["participants"])

        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email},
        )
        assert response.status_code == 200

        response_after = client.get("/activities")
        assert email in response_after.json()[activity]["participants"]
        assert len(response_after.json()[activity]["participants"]) == initial_count + 1

    def test_signup_unregister_signup_workflow(self):
        email = "cycle@mergington.edu"
        activity = "Debate Team"

        client.post(
            f"/activities/{activity}/signup",
            params={"email": email},
        )

        response = client.get("/activities")
        assert email in response.json()[activity]["participants"]

        client.delete(
            f"/activities/{activity}/signup",
            params={"email": email},
        )

        response = client.get("/activities")
        assert email not in response.json()[activity]["participants"]

        client.post(
            f"/activities/{activity}/signup",
            params={"email": email},
        )

        response = client.get("/activities")
        assert email in response.json()[activity]["participants"]

    def test_multiple_students_signup_same_activity(self):
        activity = "Basketball Team"
        emails = [
            "student1@mergington.edu",
            "student2@mergington.edu",
            "student3@mergington.edu",
        ]

        for email in emails:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email},
            )
            assert response.status_code == 200

        response = client.get("/activities")
        for email in emails:
            assert email in response.json()[activity]["participants"]

    def test_same_student_multiple_activities(self):
        email = "multiactivity@mergington.edu"
        activities = ["Chess Club", "Programming Class", "Art Studio"]

        for activity in activities:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email},
            )
            assert response.status_code == 200

        response = client.get("/activities")
        for activity in activities:
            assert email in response.json()[activity]["participants"]
