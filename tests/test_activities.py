"""
Test suite for the Mergington High School Activities API.
Covers GET, POST, and DELETE endpoints plus success and error cases.
"""


class TestGetActivities:
    def test_get_activities_returns_200(self, client):
        # Arrange
        url = "/activities"

        # Act
        response = client.get(url)

        # Assert
        assert response.status_code == 200

    def test_get_activities_returns_dict(self, client):
        # Arrange
        url = "/activities"

        # Act
        response = client.get(url)

        # Assert
        assert isinstance(response.json(), dict)

    def test_get_activities_contains_expected_fields(self, client):
        # Arrange
        url = "/activities"

        # Act
        response = client.get(url)
        activities = response.json()

        # Assert
        for activity_data in activities.values():
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)

    def test_get_activities_contains_all_activities(self, client):
        # Arrange
        url = "/activities"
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

        # Act
        response = client.get(url)
        activities = response.json()

        # Assert
        for activity in expected_activities:
            assert activity in activities


class TestSignupForActivity:
    def test_signup_for_activity_returns_200(self, client):
        # Arrange
        url = "/activities/Chess Club/signup"
        email = "newstudent@mergington.edu"

        # Act
        response = client.post(url, params={"email": email})

        # Assert
        assert response.status_code == 200

    def test_signup_for_activity_returns_success_message(self, client):
        # Arrange
        url = "/activities/Chess Club/signup"
        email = "student1@mergington.edu"

        # Act
        response = client.post(url, params={"email": email})
        data = response.json()

        # Assert
        assert "message" in data
        assert "Signed up" in data["message"]
        assert email in data["message"]

    def test_signup_for_nonexistent_activity_returns_404(self, client):
        # Arrange
        url = "/activities/Nonexistent Activity/signup"
        email = "student@mergington.edu"

        # Act
        response = client.post(url, params={"email": email})

        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_signup_already_signed_up_returns_400(self, client):
        # Arrange
        url = "/activities/Chess Club/signup"
        email = "testduplicate@mergington.edu"
        client.post(url, params={"email": email})

        # Act
        response = client.post(url, params={"email": email})

        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]

    def test_signup_adds_participant_to_activity(self, client):
        # Arrange
        url = "/activities/Chess Club/signup"
        email = "verify@mergington.edu"
        response_before = client.get("/activities")
        initial_count = len(response_before.json()["Chess Club"]["participants"])

        # Act
        client.post(url, params={"email": email})
        response_after = client.get("/activities")
        final_count = len(response_after.json()["Chess Club"]["participants"])

        # Assert
        assert final_count == initial_count + 1

    def test_signup_preserves_existing_participants(self, client):
        # Arrange
        url = "/activities/Chess Club/signup"
        response_before = client.get("/activities")
        initial_participants = response_before.json()["Chess Club"]["participants"].copy()

        # Act
        client.post(url, params={"email": "preserve@mergington.edu"})
        response_after = client.get("/activities")
        final_participants = response_after.json()["Chess Club"]["participants"]

        # Assert
        for participant in initial_participants:
            assert participant in final_participants


class TestUnregisterFromActivity:
    def test_unregister_from_activity_returns_200(self, client):
        # Arrange
        signup_url = "/activities/Art Studio/signup"
        email = "unregister@mergington.edu"
        client.post(signup_url, params={"email": email})

        # Act
        response = client.delete(signup_url, params={"email": email})

        # Assert
        assert response.status_code == 200

    def test_unregister_returns_success_message(self, client):
        # Arrange
        signup_url = "/activities/Drama Club/signup"
        email = "unregtest@mergington.edu"
        client.post(signup_url, params={"email": email})

        # Act
        response = client.delete(signup_url, params={"email": email})
        data = response.json()

        # Assert
        assert "message" in data
        assert "Unregistered" in data["message"]
        assert email in data["message"]

    def test_unregister_from_nonexistent_activity_returns_404(self, client):
        # Arrange
        url = "/activities/Nonexistent Activity/signup"
        email = "student@mergington.edu"

        # Act
        response = client.delete(url, params={"email": email})

        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_unregister_not_signed_up_returns_400(self, client):
        # Arrange
        url = "/activities/Debate Team/signup"
        email = "notsignedup@mergington.edu"

        # Act
        response = client.delete(url, params={"email": email})

        # Assert
        assert response.status_code == 400
        assert "not signed up" in response.json()["detail"]

    def test_unregister_removes_participant(self, client):
        # Arrange
        activity = "Tennis Club"
        email = "removeme@mergington.edu"
        signup_url = f"/activities/{activity}/signup"
        client.post(signup_url, params={"email": email})
        response_before = client.get("/activities")
        assert email in response_before.json()[activity]["participants"]

        # Act
        client.delete(signup_url, params={"email": email})
        response_after = client.get("/activities")

        # Assert
        assert email not in response_after.json()[activity]["participants"]

    def test_unregister_preserves_other_participants(self, client):
        # Arrange
        activity = "Science Club"
        email_to_remove = "remove@mergington.edu"
        response_before = client.get("/activities")
        initial_participants = response_before.json()[activity]["participants"].copy()
        signup_url = f"/activities/{activity}/signup"
        client.post(signup_url, params={"email": email_to_remove})

        # Act
        client.delete(signup_url, params={"email": email_to_remove})
        response_after = client.get("/activities")
        final_participants = response_after.json()[activity]["participants"]

        # Assert
        for participant in initial_participants:
            assert participant in final_participants


class TestRootEndpoint:
    def test_root_returns_redirect(self, client):
        # Arrange
        url = "/"

        # Act
        response = client.get(url, follow_redirects=False)

        # Assert
        assert response.status_code == 307

    def test_root_redirects_to_index_html(self, client):
        # Arrange
        url = "/"

        # Act
        response = client.get(url, follow_redirects=False)

        # Assert
        assert "/static/index.html" in response.headers.get("location", "")


class TestIntegration:
    def test_full_signup_workflow(self, client):
        # Arrange
        activity = "Gym Class"
        email = "workflow@mergington.edu"
        signup_url = f"/activities/{activity}/signup"
        response_before = client.get("/activities")
        initial_count = len(response_before.json()[activity]["participants"])

        # Act
        response = client.post(signup_url, params={"email": email})
        response_after = client.get("/activities")

        # Assert
        assert response.status_code == 200
        assert email in response_after.json()[activity]["participants"]
        assert len(response_after.json()[activity]["participants"]) == initial_count + 1

    def test_signup_unregister_signup_workflow(self, client):
        # Arrange
        activity = "Debate Team"
        email = "cycle@mergington.edu"
        signup_url = f"/activities/{activity}/signup"

        # Act
        client.post(signup_url, params={"email": email})
        response_after_signup = client.get("/activities")
        client.delete(signup_url, params={"email": email})
        response_after_delete = client.get("/activities")
        client.post(signup_url, params={"email": email})
        response_final = client.get("/activities")

        # Assert
        assert email in response_after_signup.json()[activity]["participants"]
        assert email not in response_after_delete.json()[activity]["participants"]
        assert email in response_final.json()[activity]["participants"]

    def test_multiple_students_signup_same_activity(self, client):
        # Arrange
        activity = "Basketball Team"
        emails = [
            "student1@mergington.edu",
            "student2@mergington.edu",
            "student3@mergington.edu",
        ]
        signup_url = f"/activities/{activity}/signup"

        # Act
        for email in emails:
            response = client.post(signup_url, params={"email": email})
            assert response.status_code == 200

        response = client.get("/activities")

        # Assert
        for email in emails:
            assert email in response.json()[activity]["participants"]

    def test_same_student_multiple_activities(self, client):
        # Arrange
        email = "multiactivity@mergington.edu"
        activities = ["Chess Club", "Programming Class", "Art Studio"]

        # Act
        for activity in activities:
            signup_url = f"/activities/{activity}/signup"
            response = client.post(signup_url, params={"email": email})
            assert response.status_code == 200

        response = client.get("/activities")

        # Assert
        for activity in activities:
            assert email in response.json()[activity]["participants"]
