
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from app.main import app, oauth_states, registered_providers, jobs

client = TestClient(app)


def setup_function():
    oauth_states.clear()
    registered_providers.clear()
    jobs.clear()


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Integration Aggregator API is running"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


@patch("app.main.register_provider", new_callable=AsyncMock)
def test_create_provider(mock_register):
    response = client.post(
        "/providers",
        json={
            "name": "github",
            "provider": "github",
            "client_id": "test-client-id",
            "client_secret": "test-client-secret"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Provider registered successfully"
    mock_register.assert_awaited_once()


def test_list_providers():
    registered_providers["github"] = "github"

    response = client.get("/providers")

    assert response.status_code == 200
    assert "github" in response.json()["providers"]


@patch("app.main.get_provider", new_callable=AsyncMock)
@patch("app.main.get_github_login_url", new_callable=AsyncMock)
def test_connect_provider(mock_login, mock_provider):
    mock_provider.return_value = {"provider": "github"}
    mock_login.return_value = {"url": "https://github.com/login/oauth/authorize"}

    response = client.post(
        "/providers/github/users/user123/connect"
    )

    assert response.status_code == 200
    assert "url" in response.json()

    state = next(iter(oauth_states))
    assert oauth_states[state]["provider"] == "github"
    assert oauth_states[state]["user_id"] == "user123"


def test_invalid_oauth_state():
    response = client.get(
        "/auth/github/callback",
        params={"code": "test-code", "state": "invalid-state"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or expired OAuth state"


@patch("app.main.get_github_login_url", new_callable=AsyncMock)
def test_github_login(mock_login):
    mock_login.return_value = {"url": "https://github.com/login/oauth/authorize"}

    response = client.get(
        "/auth/github/login",
        params={"user_id": "user123"}
    )

    assert response.status_code == 200
    assert "url" in response.json()

    state = next(iter(oauth_states))
    assert oauth_states[state]["provider"] == "github"
    assert oauth_states[state]["user_id"] == "user123"


@patch("app.main.get_github_profile", new_callable=AsyncMock)
def test_github_profile(mock_profile):
    mock_profile.return_value = {
        "application_user_id": "user123",
        "github_user_id": 12345,
        "github_username": "testuser"
    }

    response = client.get(
        "/integrations/github/users/user123/profile"
    )

    assert response.status_code == 200
    assert response.json()["github_username"] == "testuser"


def test_request_token():
    response = client.post(
        "/providers/github/users/user123/token"
    )

    assert response.status_code == 202
    assert "job_id" in response.json()
    assert response.json()["status"] == "pending"


def test_unsupported_token_provider():
    response = client.post(
        "/providers/google/users/user123/token"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported provider"


def test_job_not_found():
    response = client.get("/jobs/invalid-job-id")

    assert response.status_code == 404
    assert response.json()["detail"] == "Job not found"
