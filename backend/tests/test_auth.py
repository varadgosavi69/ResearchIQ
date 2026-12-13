"""
Tests for authentication endpoints.
"""
import pytest


class TestUserRegistration:
    """Test user registration endpoint."""
    
    def test_register_success(self, client):
        """Test successful user registration."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User",
                "email": "test@example.com",
                "password": "Password123"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"
        assert "id" in data
        assert "password" not in data
        assert "password_hash" not in data
    
    def test_register_duplicate_email(self, client):
        """Test registration with duplicate email fails."""
        # Register first user
        client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User",
                "email": "test@example.com",
                "password": "Password123"
            }
        )
        
        # Try to register with same email
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User 2",
                "email": "test@example.com",
                "password": "Password456"
            }
        )
        
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()
    
    def test_register_invalid_email(self, client):
        """Test registration with invalid email fails."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User",
                "email": "invalid-email",
                "password": "Password123"
            }
        )
        
        assert response.status_code == 422
    
    def test_register_weak_password(self, client):
        """Test registration with weak password fails."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User",
                "email": "test@example.com",
                "password": "weak"
            }
        )
        
        assert response.status_code == 422
    
    def test_register_short_name(self, client):
        """Test registration with short name fails."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "A",
                "email": "test@example.com",
                "password": "Password123"
            }
        )
        
        assert response.status_code == 422


class TestUserLogin:
    """Test user login endpoint."""
    
    def test_login_success(self, client):
        """Test successful login."""
        # Register user first
        client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User",
                "email": "test@example.com",
                "password": "Password123"
            }
        )
        
        # Login
        response = client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "Password123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_wrong_password(self, client):
        """Test login with wrong password fails."""
        # Register user
        client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User",
                "email": "test@example.com",
                "password": "Password123"
            }
        )
        
        # Try wrong password
        response = client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "WrongPassword123"
            }
        )
        
        assert response.status_code == 401
    
    def test_login_nonexistent_user(self, client):
        """Test login with nonexistent user fails."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "Password123"
            }
        )
        
        assert response.status_code == 401


class TestAuthenticatedEndpoints:
    """Test endpoints requiring authentication."""
    
    def test_get_current_user_success(self, client):
        """Test getting current user with valid token."""
        # Register and login
        client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User",
                "email": "test@example.com",
                "password": "Password123"
            }
        )
        
        login_response = client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "Password123"
            }
        )
        
        token = login_response.json()["access_token"]
        
        # Get current user
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"
    
    def test_get_current_user_no_token(self, client):
        """Test getting current user without token fails."""
        response = client.get("/api/auth/me")
        
        assert response.status_code == 401
    
    def test_get_current_user_invalid_token(self, client):
        """Test getting current user with invalid token fails."""
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalid-token"}
        )
        
        assert response.status_code == 401
