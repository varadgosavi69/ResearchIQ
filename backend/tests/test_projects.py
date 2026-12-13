"""
Tests for research project endpoints.
"""
import pytest


@pytest.fixture
def authenticated_user(client):
    """Create and authenticate a user for testing."""
    # Register user
    client.post(
        "/api/auth/register",
        json={
            "full_name": "Test User",
            "email": "test@example.com",
            "password": "Password123"
        }
    )
    
    # Login
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "Password123"
        }
    )
    
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def second_authenticated_user(client):
    """Create a second authenticated user for access control tests."""
    # Register second user
    client.post(
        "/api/auth/register",
        json={
            "full_name": "Second User",
            "email": "second@example.com",
            "password": "Password456"
        }
    )
    
    # Login
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "second@example.com",
            "password": "Password456"
        }
    )
    
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


class TestProjectCRUD:
    """Test project CRUD operations."""
    
    def test_create_project(self, client, authenticated_user):
        """Test creating a project."""
        response = client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={
                "project_name": "My Research Project",
                "description": "A test project"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["project_name"] == "My Research Project"
        assert data["description"] == "A test project"
        assert "id" in data
        assert "created_at" in data
    
    def test_create_project_without_auth(self, client):
        """Test creating project without authentication fails."""
        response = client.post(
            "/api/projects/",
            json={
                "project_name": "My Research Project",
                "description": "A test project"
            }
        )
        
        assert response.status_code == 401
    
    def test_list_projects(self, client, authenticated_user):
        """Test listing projects."""
        # Create two projects
        client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={"project_name": "Project 1", "description": "First"}
        )
        client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={"project_name": "Project 2", "description": "Second"}
        )
        
        # List projects
        response = client.get("/api/projects/", headers=authenticated_user)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert any(p["project_name"] == "Project 1" for p in data)
        assert any(p["project_name"] == "Project 2" for p in data)
    
    def test_get_project_detail(self, client, authenticated_user):
        """Test getting project details."""
        # Create project
        create_response = client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={"project_name": "Test Project", "description": "Test"}
        )
        project_id = create_response.json()["id"]
        
        # Get project
        response = client.get(
            f"/api/projects/{project_id}",
            headers=authenticated_user
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["project_name"] == "Test Project"
        assert "paper_count" in data
        assert "conversation_count" in data
    
    def test_update_project(self, client, authenticated_user):
        """Test updating a project."""
        # Create project
        create_response = client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={"project_name": "Original Name", "description": "Original"}
        )
        project_id = create_response.json()["id"]
        
        # Update project
        response = client.put(
            f"/api/projects/{project_id}",
            headers=authenticated_user,
            json={"project_name": "Updated Name", "description": "Updated"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["project_name"] == "Updated Name"
        assert data["description"] == "Updated"
    
    def test_delete_project(self, client, authenticated_user):
        """Test deleting a project."""
        # Create project
        create_response = client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={"project_name": "To Delete", "description": "Delete me"}
        )
        project_id = create_response.json()["id"]
        
        # Delete project
        response = client.delete(
            f"/api/projects/{project_id}",
            headers=authenticated_user
        )
        
        assert response.status_code == 204
        
        # Verify it's gone
        get_response = client.get(
            f"/api/projects/{project_id}",
            headers=authenticated_user
        )
        assert get_response.status_code == 404


class TestProjectAccessControl:
    """Test project access control between users."""
    
    def test_user_cannot_access_other_users_project(
        self,
        client,
        authenticated_user,
        second_authenticated_user
    ):
        """Test that users cannot access projects they don't own."""
        # User 1 creates project
        create_response = client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={"project_name": "User 1 Project", "description": "Private"}
        )
        project_id = create_response.json()["id"]
        
        # User 2 tries to access it
        response = client.get(
            f"/api/projects/{project_id}",
            headers=second_authenticated_user
        )
        
        assert response.status_code == 404
    
    def test_user_cannot_update_other_users_project(
        self,
        client,
        authenticated_user,
        second_authenticated_user
    ):
        """Test that users cannot update projects they don't own."""
        # User 1 creates project
        create_response = client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={"project_name": "User 1 Project", "description": "Private"}
        )
        project_id = create_response.json()["id"]
        
        # User 2 tries to update it
        response = client.put(
            f"/api/projects/{project_id}",
            headers=second_authenticated_user,
            json={"project_name": "Hacked", "description": "Should fail"}
        )
        
        assert response.status_code == 404
    
    def test_user_cannot_delete_other_users_project(
        self,
        client,
        authenticated_user,
        second_authenticated_user
    ):
        """Test that users cannot delete projects they don't own."""
        # User 1 creates project
        create_response = client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={"project_name": "User 1 Project", "description": "Private"}
        )
        project_id = create_response.json()["id"]
        
        # User 2 tries to delete it
        response = client.delete(
            f"/api/projects/{project_id}",
            headers=second_authenticated_user
        )
        
        assert response.status_code == 404
        
        # Verify project still exists for user 1
        get_response = client.get(
            f"/api/projects/{project_id}",
            headers=authenticated_user
        )
        assert get_response.status_code == 200
    
    def test_users_see_only_own_projects_in_list(
        self,
        client,
        authenticated_user,
        second_authenticated_user
    ):
        """Test that project list shows only user's own projects."""
        # User 1 creates project
        client.post(
            "/api/projects/",
            headers=authenticated_user,
            json={"project_name": "User 1 Project", "description": "Private"}
        )
        
        # User 2 creates project
        client.post(
            "/api/projects/",
            headers=second_authenticated_user,
            json={"project_name": "User 2 Project", "description": "Private"}
        )
        
        # User 1 lists projects
        response1 = client.get("/api/projects/", headers=authenticated_user)
        projects1 = response1.json()
        assert len(projects1) == 1
        assert projects1[0]["project_name"] == "User 1 Project"
        
        # User 2 lists projects
        response2 = client.get("/api/projects/", headers=second_authenticated_user)
        projects2 = response2.json()
        assert len(projects2) == 1
        assert projects2[0]["project_name"] == "User 2 Project"
