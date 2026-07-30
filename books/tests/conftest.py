from ..auth.dependencies import RoleChecker, AccessTokenBearer, RefreshTokenBearer
import pytest
from .. import app
from ..db.main import get_session
from unittest.mock import AsyncMock, Mock
from fastapi.testclient import TestClient

# Import the EXACT instances used in routes — override must match by object identity
from ..main_folder.routes import access_token_bearer, role_checker as books_role_checker

mock_session = AsyncMock()
mock_user_service = Mock()
mock_book_service = Mock()

def get_mock_session():
    yield mock_session

refresh_token_bearer = RefreshTokenBearer()

app.dependency_overrides[get_session] = get_mock_session
app.dependency_overrides[access_token_bearer] = lambda: {"user": {"email": "test@test.com", "user_uid": "12345"}, "refresh": False}
app.dependency_overrides[books_role_checker.dependency] = lambda: True
app.dependency_overrides[refresh_token_bearer] = Mock()


@pytest.fixture
def fake_session():
    return mock_session

@pytest.fixture
def fake_user_service():
    return mock_user_service
    
@pytest.fixture
def fake_book_service():
    return mock_book_service


@pytest.fixture
def test_client():
    return TestClient(app)


