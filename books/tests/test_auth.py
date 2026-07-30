from ..auth.schemas import UserCreateModel


auth_prefix = f"/auth"

def test_user_creation(fake_session, fake_user_service, test_client):
    signup_data = {
        "username": "test_1",
        "email": "test_1@gmail.com",
        "password": "password",
        "first_name": "first_name",
        "last_name": "last_name"
    }
    response = test_client.post(
        url=f"{auth_prefix}/signup",
        json=signup_data
    )

    user_data = UserCreateModel(**signup_data)

    assert fake_user_service.user_exists_called_once()
    assert fake_user_service.user_exists_called_once_with(signup_data["email"], fake_session)

    assert fake_user_service.create_user_called_once()
    assert fake_user_service.create_user_called_once_with(user_data, fake_session)


    