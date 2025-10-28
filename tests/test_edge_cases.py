"""
Tests for edge cases and error handling.
"""

import pytest
from fastapi import status


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_empty_email_signup(self, client, reset_activities):
        """Test signup with empty email."""
        activity_name = "Chess Club"
        email = ""
        
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        # FastAPI will still process this, but we can verify the behavior
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_422_UNPROCESSABLE_ENTITY]
    
    def test_very_long_email_signup(self, client, reset_activities):
        """Test signup with very long email."""
        activity_name = "Chess Club"
        email = "a" * 200 + "@mergington.edu"
        
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        # Should still work as there's no length validation
        assert response.status_code == status.HTTP_200_OK
    
    def test_activity_name_with_special_characters(self, client, reset_activities):
        """Test operations with activity names containing special characters."""
        # Test with URL-encoded special characters that don't match any activity
        activity_name = "Chess%20Club%26More"
        email = "test@mergington.edu"
        
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_case_sensitive_activity_names(self, client, reset_activities):
        """Test that activity names are case-sensitive."""
        # Try with different case
        activity_name = "chess club"  # lowercase
        email = "test@mergington.edu"
        
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_missing_email_parameter(self, client, reset_activities):
        """Test signup without email parameter."""
        activity_name = "Chess Club"
        
        response = client.post(f"/activities/{activity_name}/signup")
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_signup_preserves_existing_participants(self, client, reset_activities):
        """Test that signup doesn't affect existing participants."""
        activity_name = "Chess Club"
        
        # Get existing participants
        activities_response = client.get("/activities")
        existing_participants = activities_response.json()[activity_name]["participants"].copy()
        
        # Add new participant
        new_email = "preserve@mergington.edu"
        response = client.post(f"/activities/{activity_name}/signup?email={new_email}")
        assert response.status_code == status.HTTP_200_OK
        
        # Verify existing participants are still there
        activities_response = client.get("/activities")
        current_participants = activities_response.json()[activity_name]["participants"]
        
        for existing_participant in existing_participants:
            assert existing_participant in current_participants
        
        assert new_email in current_participants
        assert len(current_participants) == len(existing_participants) + 1


class TestConcurrencyScenarios:
    """Test scenarios that might occur with concurrent requests."""
    
    def test_duplicate_signup_attempts(self, client, reset_activities):
        """Test multiple signup attempts for same user and activity."""
        activity_name = "Programming Class"
        email = "duplicate@mergington.edu"
        
        # First signup should succeed
        response1 = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert response1.status_code == status.HTTP_200_OK
        
        # Second signup should fail
        response2 = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert response2.status_code == status.HTTP_400_BAD_REQUEST
        assert response2.json()["detail"] == "Student is already signed up"
        
        # Verify participant appears only once
        activities_response = client.get("/activities")
        participants = activities_response.json()[activity_name]["participants"]
        assert participants.count(email) == 1
    
    def test_unregister_then_signup_same_user(self, client, reset_activities):
        """Test unregistering and then signing up again."""
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Existing participant
        
        # Verify user is initially registered
        activities_response = client.get("/activities")
        initial_participants = activities_response.json()[activity_name]["participants"]
        assert email in initial_participants
        
        # Unregister
        unregister_response = client.delete(f"/activities/{activity_name}/unregister?email={email}")
        assert unregister_response.status_code == status.HTTP_200_OK
        
        # Verify unregistration
        activities_response = client.get("/activities")
        after_unregister_participants = activities_response.json()[activity_name]["participants"]
        assert email not in after_unregister_participants
        
        # Sign up again
        signup_response = client.post(f"/activities/{activity_name}/signup?email={email}")
        assert signup_response.status_code == status.HTTP_200_OK
        
        # Verify re-registration
        activities_response = client.get("/activities")
        final_participants = activities_response.json()[activity_name]["participants"]
        assert email in final_participants


class TestDataConsistency:
    """Test data consistency and integrity."""
    
    def test_activities_data_immutability_across_requests(self, client, reset_activities):
        """Test that activity metadata doesn't change across requests."""
        # Get initial activity data
        response1 = client.get("/activities")
        data1 = response1.json()
        
        # Make some operations
        client.post("/activities/Chess Club/signup?email=test1@mergington.edu")
        client.post("/activities/Programming Class/signup?email=test2@mergington.edu")
        
        # Get activity data again
        response2 = client.get("/activities")
        data2 = response2.json()
        
        # Verify metadata is unchanged (only participants should change)
        for activity_name in data1:
            assert data1[activity_name]["description"] == data2[activity_name]["description"]
            assert data1[activity_name]["schedule"] == data2[activity_name]["schedule"]
            assert data1[activity_name]["max_participants"] == data2[activity_name]["max_participants"]
    
    def test_participant_order_preservation(self, client, reset_activities):
        """Test that participant order is preserved when adding/removing."""
        activity_name = "Art Club"
        
        # Get initial participants order
        activities_response = client.get("/activities")
        initial_participants = activities_response.json()[activity_name]["participants"].copy()
        
        # Add a participant
        new_email = "order@mergington.edu"
        client.post(f"/activities/{activity_name}/signup?email={new_email}")
        
        # Check participants order
        activities_response = client.get("/activities")
        after_add_participants = activities_response.json()[activity_name]["participants"]
        
        # Initial participants should maintain their order
        for i, participant in enumerate(initial_participants):
            assert after_add_participants[i] == participant
        
        # New participant should be at the end
        assert after_add_participants[-1] == new_email
    
    def test_all_activities_remain_accessible(self, client, reset_activities):
        """Test that all activities remain accessible after operations."""
        # Get all activity names
        activities_response = client.get("/activities")
        all_activities = list(activities_response.json().keys())
        
        # Perform operations on some activities
        client.post("/activities/Chess Club/signup?email=access1@mergington.edu")
        client.delete("/activities/Programming Class/unregister?email=emma@mergington.edu")
        
        # Verify all activities are still accessible
        activities_response = client.get("/activities")
        current_activities = list(activities_response.json().keys())
        
        assert set(all_activities) == set(current_activities)
        assert len(all_activities) == len(current_activities) == 9