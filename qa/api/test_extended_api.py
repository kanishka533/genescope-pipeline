import pytest

from test_api import app


@pytest.fixture
def client():
    return app.test_client()


PROTECTED_ENDPOINTS = [
    "/profile",
    "/history",
]

INVALID_TOKENS = [
    "invalid",
    "abc123",
    "expired-token",
    "null",
    "undefined",
    "123456",
    "a.b.c",
    "fake.jwt.token",
    "invalid.signature.token",
    "test-token",
]


@pytest.mark.parametrize("endpoint", PROTECTED_ENDPOINTS)
@pytest.mark.parametrize("token", INVALID_TOKENS)
def test_invalid_token_rejected(client, endpoint, token):
    response = client.get(
        endpoint,
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code in (401, 422)


INVALID_EMAILS = [
    "",
    "invalid",
    "@example.com",
    "user@",
    "user@@example.com",
    "user name@example.com",
    "user",
    "example.com",
    "missing-domain@",
    "@",
]


@pytest.mark.parametrize("email", INVALID_EMAILS)
def test_registration_invalid_email(client, email):
    response = client.post(
        "/register",
        json={
            "name": "QA User",
            "email": email,
            "password": "SecurePass123"
        }
    )
    assert response.status_code == 400


@pytest.mark.parametrize("password", [
    "",
    "a",
    "ab",
    "abc",
    "abcd",
    "abcde",
    "abcdef",
    "abcdefg",
    "a" * 129,
    "a" * 200,
])
def test_registration_invalid_password(client, password):
    response = client.post(
        "/register",
        json={
            "name": "QA User",
            "email": "qa@example.com",
            "password": password
        }
    )
    assert response.status_code == 400


@pytest.mark.parametrize("endpoint", PROTECTED_ENDPOINTS)
@pytest.mark.parametrize("authorization", [
    "Basic abc123",
    "Token abc123",
    "Bearer",
    "Invalid abc123",
    "",
])
def test_invalid_authorization_header(
    client, endpoint, authorization
):
    response = client.get(
        endpoint,
        headers={"Authorization": authorization}
    )
    assert response.status_code in (401, 422)