import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import get_db, Base
from models import User, Movie, Rating

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="function")
def setup_database():
    """Set up test database for each test"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def test_user_data():
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123"
    }

@pytest.fixture
def test_movie_data():
    return {
        "title": "Test Movie",
        "genre": "Action",
        "release_year": 2023,
        "description": "A test movie"
    }

def test_user_registration(setup_database, test_user_data):
    """Test user registration endpoint"""
    response = client.post("/api/auth/register", json=test_user_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["username"] == test_user_data["username"]
    assert data["email"] == test_user_data["email"]
    assert "id" in data
    assert "password" not in data

def test_user_registration_duplicate_email(setup_database, test_user_data):
    """Test user registration with duplicate email"""
    # Register first user
    client.post("/api/auth/register", json=test_user_data)
    
    # Try to register with same email
    duplicate_data = test_user_data.copy()
    duplicate_data["username"] = "differentuser"
    response = client.post("/api/auth/register", json=duplicate_data)
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]

def test_user_login(setup_database, test_user_data):
    """Test user login endpoint"""
    # Register user first
    client.post("/api/auth/register", json=test_user_data)
    
    # Login
    login_data = {
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    }
    response = client.post("/api/auth/login", json=login_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_user_login_invalid_credentials(setup_database, test_user_data):
    """Test user login with invalid credentials"""
    # Register user first
    client.post("/api/auth/register", json=test_user_data)
    
    # Login with wrong password
    login_data = {
        "email": test_user_data["email"],
        "password": "wrongpassword"
    }
    response = client.post("/api/auth/login", json=login_data)
    assert response.status_code == 401

def test_create_movie(setup_database, test_user_data, test_movie_data):
    """Test creating a movie"""
    # Register and login user
    client.post("/api/auth/register", json=test_user_data)
    login_response = client.post("/api/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]
    
    # Create movie
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post("/api/movies", json=test_movie_data, headers=headers)
    assert response.status_code == 201
    
    data = response.json()
    assert data["title"] == test_movie_data["title"]
    assert data["genre"] == test_movie_data["genre"]
    assert data["release_year"] == test_movie_data["release_year"]
    assert data["ratings_count"] == 0
    assert data["ratings_avg"] == 0.0

def test_create_movie_unauthorized(setup_database, test_movie_data):
    """Test creating a movie without authentication"""
    response = client.post("/api/movies", json=test_movie_data)
    assert response.status_code == 401

def test_list_movies(setup_database, test_user_data, test_movie_data):
    """Test listing movies"""
    # Register and login user
    client.post("/api/auth/register", json=test_user_data)
    login_response = client.post("/api/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]
    
    # Create a movie
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/api/movies", json=test_movie_data, headers=headers)
    
    # List movies
    response = client.get("/api/movies")
    assert response.status_code == 200
    
    data = response.json()
    assert "items" in data
    assert "page" in data
    assert "limit" in data
    assert "total" in data
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == test_movie_data["title"]

def test_create_rating(setup_database, test_user_data, test_movie_data):
    """Test creating a rating"""
    # Register and login user
    client.post("/api/auth/register", json=test_user_data)
    login_response = client.post("/api/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]
    
    # Create a movie
    headers = {"Authorization": f"Bearer {token}"}
    movie_response = client.post("/api/movies", json=test_movie_data, headers=headers)
    movie_id = movie_response.json()["id"]
    
    # Create rating
    rating_data = {"rating": 5, "review": "Great movie!"}
    response = client.post(f"/api/movies/{movie_id}/ratings", json=rating_data, headers=headers)
    assert response.status_code == 201
    
    data = response.json()
    assert data["rating"] == 5
    assert data["review"] == "Great movie!"
    assert data["movie_id"] == movie_id

def test_update_rating(setup_database, test_user_data, test_movie_data):
    """Test updating an existing rating"""
    # Register and login user
    client.post("/api/auth/register", json=test_user_data)
    login_response = client.post("/api/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]
    
    # Create a movie
    headers = {"Authorization": f"Bearer {token}"}
    movie_response = client.post("/api/movies", json=test_movie_data, headers=headers)
    movie_id = movie_response.json()["id"]
    
    # Create initial rating
    rating_data = {"rating": 3, "review": "Okay movie"}
    client.post(f"/api/movies/{movie_id}/ratings", json=rating_data, headers=headers)
    
    # Update rating
    updated_rating_data = {"rating": 5, "review": "Actually great!"}
    response = client.post(f"/api/movies/{movie_id}/ratings", json=updated_rating_data, headers=headers)
    assert response.status_code == 201
    
    data = response.json()
    assert data["rating"] == 5
    assert data["review"] == "Actually great!"

def test_rating_validation(setup_database, test_user_data, test_movie_data):
    """Test rating validation (must be 1-5)"""
    # Register and login user
    client.post("/api/auth/register", json=test_user_data)
    login_response = client.post("/api/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]
    
    # Create a movie
    headers = {"Authorization": f"Bearer {token}"}
    movie_response = client.post("/api/movies", json=test_movie_data, headers=headers)
    movie_id = movie_response.json()["id"]
    
    # Try invalid rating
    rating_data = {"rating": 6, "review": "Invalid rating"}
    response = client.post(f"/api/movies/{movie_id}/ratings", json=rating_data, headers=headers)
    assert response.status_code == 400
    assert "Rating must be between 1 and 5" in response.json()["detail"]
