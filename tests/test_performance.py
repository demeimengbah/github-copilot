"""
Performance and load tests for the FastAPI application.
"""

import pytest
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


class TestPerformance:
    """Test performance characteristics of the API."""
    
    def test_activities_endpoint_response_time(self, client, reset_activities):
        """Test that activities endpoint responds quickly."""
        start_time = time.time()
        response = client.get("/activities")
        end_time = time.time()
        
        assert response.status_code == 200
        response_time = end_time - start_time
        # Should respond within 1 second (generous for in-memory operations)
        assert response_time < 1.0
    
    def test_signup_endpoint_response_time(self, client, reset_activities):
        """Test that signup endpoint responds quickly."""
        activity_name = "Chess Club"
        email = "perf@mergington.edu"
        
        start_time = time.time()
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        end_time = time.time()
        
        assert response.status_code == 200
        response_time = end_time - start_time
        # Should respond within 1 second
        assert response_time < 1.0
    
    def test_multiple_sequential_requests(self, client, reset_activities):
        """Test performance with multiple sequential requests."""
        start_time = time.time()
        
        # Make 20 sequential requests
        for i in range(20):
            response = client.get("/activities")
            assert response.status_code == 200
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Should complete 20 requests within 5 seconds
        assert total_time < 5.0
        
        # Average response time should be reasonable
        avg_response_time = total_time / 20
        assert avg_response_time < 0.25  # 250ms average
    
    @pytest.mark.slow
    def test_mixed_operations_load(self, client, reset_activities):
        """Test performance with mixed operations."""
        operations = []
        
        # Create a mix of operations
        for i in range(10):
            operations.append(("GET", "/activities", None))
            operations.append(("POST", f"/activities/Chess Club/signup", f"load{i}@mergington.edu"))
            if i > 0:  # Skip first iteration to have someone to unregister
                operations.append(("DELETE", f"/activities/Chess Club/unregister", f"load{i-1}@mergington.edu"))
        
        start_time = time.time()
        
        for op_type, endpoint, email in operations:
            if op_type == "GET":
                response = client.get(endpoint)
            elif op_type == "POST":
                response = client.post(f"{endpoint}?email={email}")
            elif op_type == "DELETE":
                response = client.delete(f"{endpoint}?email={email}")
            
            # Most operations should succeed (some DELETE might fail if user not found)
            assert response.status_code in [200, 400, 404]
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Should complete all operations within reasonable time
        assert total_time < 10.0


class TestScalability:
    """Test scalability aspects of the application."""
    
    def test_large_participant_list_performance(self, client, reset_activities):
        """Test performance with large number of participants."""
        activity_name = "Programming Class"
        
        # Add many participants
        start_time = time.time()
        for i in range(50):
            email = f"scale{i}@mergington.edu"
            response = client.post(f"/activities/{activity_name}/signup?email={email}")
            assert response.status_code == 200
        
        signup_time = time.time() - start_time
        
        # Test retrieval performance with large participant list
        start_time = time.time()
        response = client.get("/activities")
        retrieval_time = time.time() - start_time
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify all participants were added
        participants = data[activity_name]["participants"]
        assert len(participants) >= 52  # 2 initial + 50 added
        
        # Performance should still be reasonable
        assert signup_time < 15.0  # 50 signups in 15 seconds
        assert retrieval_time < 1.0  # Retrieval should be fast
    
    def test_activity_capacity_stress(self, client, reset_activities):
        """Test behavior when activities approach capacity."""
        activity_name = "Math Olympiad"  # max_participants: 10
        
        # Get current participant count
        response = client.get("/activities")
        current_count = len(response.json()[activity_name]["participants"])
        max_participants = response.json()[activity_name]["max_participants"]
        
        # Add participants up to capacity
        for i in range(max_participants - current_count):
            email = f"capacity{i}@mergington.edu"
            response = client.post(f"/activities/{activity_name}/signup?email={email}")
            assert response.status_code == 200
        
        # Verify we're at capacity
        response = client.get("/activities")
        final_count = len(response.json()[activity_name]["participants"])
        assert final_count == max_participants
        
        # Try to add one more (this should still work as there's no capacity enforcement)
        response = client.post(f"/activities/{activity_name}/signup?email=overflow@mergington.edu")
        assert response.status_code == 200  # API doesn't enforce capacity limits
    
    def test_email_uniqueness_across_activities(self, client, reset_activities):
        """Test that same email can be in multiple activities."""
        email = "multi@mergington.edu"
        activities = ["Chess Club", "Programming Class", "Art Club", "Science Club"]
        
        # Sign up for multiple activities
        for activity in activities:
            response = client.post(f"/activities/{activity}/signup?email={email}")
            assert response.status_code == 200
        
        # Verify email appears in all activities
        response = client.get("/activities")
        data = response.json()
        
        for activity in activities:
            assert email in data[activity]["participants"]
        
        # Test unregistering from one activity doesn't affect others
        response = client.delete(f"/activities/Chess Club/unregister?email={email}")
        assert response.status_code == 200
        
        # Verify email is still in other activities
        response = client.get("/activities")
        data = response.json()
        
        assert email not in data["Chess Club"]["participants"]
        for activity in ["Programming Class", "Art Club", "Science Club"]:
            assert email in data[activity]["participants"]


class TestMemoryUsage:
    """Test memory usage patterns."""
    
    def test_no_memory_leaks_in_repeated_operations(self, client, reset_activities):
        """Test that repeated operations don't cause memory issues."""
        # This is a basic test - in a real scenario you'd use memory profiling tools
        
        initial_activity_count = len(client.get("/activities").json())
        
        # Perform many add/remove cycles
        for cycle in range(20):
            email = f"cycle{cycle}@mergington.edu"
            
            # Add to multiple activities
            for activity in ["Chess Club", "Programming Class"]:
                client.post(f"/activities/{activity}/signup?email={email}")
            
            # Remove from activities
            for activity in ["Chess Club", "Programming Class"]:
                client.delete(f"/activities/{activity}/unregister?email={email}")
        
        # Verify we're back to a clean state
        final_activities = client.get("/activities").json()
        assert len(final_activities) == initial_activity_count
        
        # Activities should not have accumulated any test emails
        for activity_data in final_activities.values():
            participants = activity_data["participants"]
            for participant in participants:
                assert not participant.startswith("cycle")
    
    def test_data_structure_integrity_after_operations(self, client, reset_activities):
        """Test that data structures remain intact after many operations."""
        # Get initial state
        initial_response = client.get("/activities")
        initial_data = initial_response.json()
        
        # Perform various operations
        operations = [
            ("POST", "/activities/Chess Club/signup", "integrity1@mergington.edu"),
            ("POST", "/activities/Programming Class/signup", "integrity2@mergington.edu"),
            ("DELETE", "/activities/Chess Club/unregister", "michael@mergington.edu"),
            ("POST", "/activities/Art Club/signup", "integrity3@mergington.edu"),
            ("DELETE", "/activities/Art Club/unregister", "integrity3@mergington.edu"),
        ]
        
        for method, endpoint, email in operations:
            if method == "POST":
                client.post(f"{endpoint}?email={email}")
            elif method == "DELETE":
                client.delete(f"{endpoint}?email={email}")
        
        # Verify data structure integrity
        final_response = client.get("/activities")
        final_data = final_response.json()
        
        # Same activities should exist
        assert set(initial_data.keys()) == set(final_data.keys())
        
        # Each activity should have the same structure
        for activity_name in initial_data:
            initial_activity = initial_data[activity_name]
            final_activity = final_data[activity_name]
            
            # Metadata should be unchanged
            assert initial_activity["description"] == final_activity["description"]
            assert initial_activity["schedule"] == final_activity["schedule"]
            assert initial_activity["max_participants"] == final_activity["max_participants"]
            
            # Participants should be a list
            assert isinstance(final_activity["participants"], list)