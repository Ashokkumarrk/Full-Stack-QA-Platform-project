import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models import User
from app.auth import get_password_hash

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def test_user(client):
    """Create a test user"""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }
    )
    return response.json()

def test_root(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_register_user(client):
    """Test user registration"""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "newuser@example.com"
    assert "id" in data

def test_login(client, test_user):
    """Test user login"""
    response = client.post(
        "/api/auth/login",
        data={
            "username": "testuser",
            "password": "password123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_create_question(client, test_user):
    """Test creating a question"""
    # Login first
    login_response = client.post(
        "/api/auth/login",
        data={
            "username": "testuser",
            "password": "password123"
        }
    )
    token = login_response.json()["access_token"]
    
    # Create question
    response = client.post(
        "/api/questions",
        json={
            "title": "How to test FastAPI?",
            "content": "I need help testing my FastAPI application.",
            "tag_names": ["python", "fastapi", "testing"]
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "How to test FastAPI?"
    assert len(data["tags"]) == 3

def test_get_questions(client, test_user):
    """Test getting all questions"""
    response = client.get("/api/questions")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_vote_question(client, test_user):
    """Test voting on a question"""
    # Login
    login_response = client.post(
        "/api/auth/login",
        data={
            "username": "testuser",
            "password": "password123"
        }
    )
    token = login_response.json()["access_token"]
    
    # Create question
    question_response = client.post(
        "/api/questions",
        json={
            "title": "Test Question",
            "content": "This is a test question for voting.",
            "tag_names": ["test"]
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    question_id = question_response.json()["id"]
    
    # Upvote
    vote_response = client.post(
        f"/api/questions/{question_id}/vote",
        json={"vote_type": 1},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert vote_response.status_code == 200
    assert vote_response.json()["vote_count"] == 1

def test_analytics_overview(client):
    """Test analytics overview endpoint"""
    response = client.get("/api/analytics/overview")
    assert response.status_code == 200
    data = response.json()
    assert "total_users" in data
    assert "total_questions" in data
    assert "total_answers" in data

# Run tests with: pytest
