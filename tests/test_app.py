"""
Tests for the main application endpoints.
"""

import pytest
from fastapi import status


class TestRootEndpoint:
    """Test the root endpoint."""
    
    def test_root_redirects_to_static_index(self, client):
        """Test that root endpoint redirects to static/index.html."""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == status.HTTP_307_TEMPORARY_REDIRECT
        assert response.headers["location"] == "/static/index.html"


class TestActivitiesEndpoint:
    """Test the activities endpoint."""
    
    def test_get_activities_returns_all_activities(self, client, reset_activities):
        """Test that /activities returns all activities."""
        response = client.get("/activities")
        assert response.status_code == status.HTTP_200_OK
        
        data = response.json()
        assert isinstance(data, dict)
        assert len(data) == 9  # Should have 9 activities
        
        # Check specific activities exist
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert "Gym Class" in data
    
    def test_activities_structure(self, client, reset_activities):
        """Test that activities have the correct structure."""
        response = client.get("/activities")
        data = response.json()
        
        # Check Chess Club structure
        chess_club = data["Chess Club"]
        assert "description" in chess_club
        assert "schedule" in chess_club
        assert "max_participants" in chess_club
        assert "participants" in chess_club
        
        assert chess_club["max_participants"] == 12
        assert isinstance(chess_club["participants"], list)
        assert "michael@mergington.edu" in chess_club["participants"]


class TestSignupEndpoint:
    """Test the signup endpoint."""
    
    def test_signup_for_valid_activity(self, client, reset_activities):
        """Test successful signup for a valid activity."""
        activity_name = "Chess Club"
        email = "newstudent@mergington.edu"
        
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert response.status_code == status.HTTP_200_OK
        
        data = response.json()
        assert data["message"] == f"Signed up {email} for {activity_name}"
        
        # Verify participant was added
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert email in activities_data[activity_name]["participants"]
    
    def test_signup_for_nonexistent_activity(self, client, reset_activities):
        """Test signup for activity that doesn't exist."""
        activity_name = "Nonexistent Club"
        email = "student@mergington.edu"
        
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        
        data = response.json()
        assert data["detail"] == "Activity not found"
    
    def test_signup_already_registered_student(self, client, reset_activities):
        """Test signup for student already registered."""
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already registered
        
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        
        data = response.json()
        assert data["detail"] == "Student is already signed up"
    
    def test_signup_with_special_characters_in_activity_name(self, client, reset_activities):
        """Test signup with URL encoding in activity name."""
        activity_name = "Chess Club"
        email = "newstudent@mergington.edu"
        
        # Use URL encoded activity name
        encoded_activity = "Chess%20Club"
        response = client.post(f"/activities/{encoded_activity}/signup?email={email}")
        assert response.status_code == status.HTTP_200_OK
    
    def test_signup_with_special_characters_in_email(self, client, reset_activities):
        """Test signup with special characters in email."""
        activity_name = "Chess Club"
        email = "test+student@mergington.edu"
        
        # URL encode the email properly for the request
        import urllib.parse
        encoded_email = urllib.parse.quote(email)
        
        response = client.post(f"/activities/{activity_name}/signup?email={encoded_email}")
        assert response.status_code == status.HTTP_200_OK
        
        # Verify participant was added (the email should be stored as originally provided)
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert email in activities_data[activity_name]["participants"]


class TestUnregisterEndpoint:
    """Test the unregister endpoint."""
    
    def test_unregister_existing_participant(self, client, reset_activities):
        """Test successful unregistration of existing participant."""
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Existing participant
        
        response = client.delete(f"/activities/{activity_name}/unregister?email={email}")
        assert response.status_code == status.HTTP_200_OK
        
        data = response.json()
        assert data["message"] == f"Unregistered {email} from {activity_name}"
        
        # Verify participant was removed
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert email not in activities_data[activity_name]["participants"]
    
    def test_unregister_from_nonexistent_activity(self, client, reset_activities):
        """Test unregister from activity that doesn't exist."""
        activity_name = "Nonexistent Club"
        email = "student@mergington.edu"
        
        response = client.delete(f"/activities/{activity_name}/unregister?email={email}")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        
        data = response.json()
        assert data["detail"] == "Activity not found"
    
    def test_unregister_non_participant(self, client, reset_activities):
        """Test unregister for student not registered in activity."""
        activity_name = "Chess Club"
        email = "notregistered@mergington.edu"
        
        response = client.delete(f"/activities/{activity_name}/unregister?email={email}")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        
        data = response.json()
        assert data["detail"] == "Student is not registered for this activity"
    
    def test_unregister_with_url_encoding(self, client, reset_activities):
        """Test unregister with URL encoded parameters."""
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        # Use URL encoded parameters
        encoded_activity = "Chess%20Club"
        encoded_email = "michael%40mergington.edu"
        
        response = client.delete(f"/activities/{encoded_activity}/unregister?email={encoded_email}")
        assert response.status_code == status.HTTP_200_OK


class TestIntegrationScenarios:
    """Test integrated scenarios combining multiple operations."""
    
    def test_signup_and_unregister_workflow(self, client, reset_activities):
        """Test complete signup and unregister workflow."""
        activity_name = "Programming Class"
        email = "workflow@mergington.edu"
        
        # Initial state - user not registered
        activities_response = client.get("/activities")
        initial_participants = activities_response.json()[activity_name]["participants"]
        assert email not in initial_participants
        initial_count = len(initial_participants)
        
        # Sign up
        signup_response = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert signup_response.status_code == status.HTTP_200_OK
        
        # Verify signup
        activities_response = client.get("/activities")
        after_signup_participants = activities_response.json()[activity_name]["participants"]
        assert email in after_signup_participants
        assert len(after_signup_participants) == initial_count + 1
        
        # Unregister
        unregister_response = client.delete(f"/activities/{activity_name}/unregister?email={email}")
        assert unregister_response.status_code == status.HTTP_200_OK
        
        # Verify unregistration
        activities_response = client.get("/activities")
        final_participants = activities_response.json()[activity_name]["participants"]
        assert email not in final_participants
        assert len(final_participants) == initial_count
    
    def test_multiple_activities_signup(self, client, reset_activities):
        """Test signing up for multiple activities with same email."""
        email = "multi@mergington.edu"
        activities = ["Chess Club", "Programming Class", "Art Club"]
        
        # Sign up for multiple activities
        for activity in activities:
            response = client.post(f"/activities/{activity}/signup?email={email}")
            assert response.status_code == status.HTTP_200_OK
        
        # Verify all signups
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        
        for activity in activities:
            assert email in activities_data[activity]["participants"]
    
    def test_activity_capacity_tracking(self, client, reset_activities):
        """Test that participant counts are tracked correctly."""
        activity_name = "Math Olympiad"  # Has max_participants: 10
        
        # Get initial state
        activities_response = client.get("/activities")
        activity_data = activities_response.json()[activity_name]
        initial_count = len(activity_data["participants"])
        max_participants = activity_data["max_participants"]
        
        # Add one participant
        new_email = "capacity@mergington.edu"
        response = client.post(f"/activities/{activity_name}/signup?email={new_email}")
        assert response.status_code == status.HTTP_200_OK
        
        # Verify count increased
        activities_response = client.get("/activities")
        updated_activity_data = activities_response.json()[activity_name]
        assert len(updated_activity_data["participants"]) == initial_count + 1
        
        # Calculate spots left
        spots_left = max_participants - len(updated_activity_data["participants"])
        assert spots_left >= 0