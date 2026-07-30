from unittest.mock import Mock

books_prefix = "/books"


def test_get_all_books(test_client, fake_book_service, fake_session):
    # Configure mock: session.exec() returns a plain Mock (not AsyncMock)
    # so that result.all() returns [] instead of a coroutine
    fake_session.exec.return_value = Mock()
    fake_session.exec.return_value.all.return_value = []

    response = test_client.get(url=f"{books_prefix}")

    assert response.status_code == 200
    assert fake_book_service.get_all_books_called_once()
    assert fake_book_service.get_all_books_called_once_with(
        fake_session
    )
