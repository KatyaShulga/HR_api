from http import HTTPStatus
import pytest


@pytest.mark.django_db
class TestTokenAuth:
    URL_TOKEN = '/api/token-auth/'

    def test_valid_credentials_return_token(self, client, regular_user):
        """Тест: верные логин и пароль → получаем токен."""
        data = {
            'username': regular_user.username,
            'password': 'testpass1234'
        }
        response = client.post(self.URL_TOKEN, data=data)

        assert response.status_code == HTTPStatus.OK, (
            'При верных учётных данных должен возвращаться статус 200.'
        )
        assert 'token' in response.json(), (
            'В ответе должен быть ключ "token".'
        )
        assert len(response.json()['token']) > 0, (
            'Токен не должен быть пустым.'
        )

    def test_invalid_username_returns_error(self, client):
        """Тест: неверный username → ошибка."""
        data = {
            'username': 'nonexistent',
            'password': 'testpass1234'
        }
        response = client.post(self.URL_TOKEN, data=data)

        assert response.status_code == HTTPStatus.BAD_REQUEST, (
            'При неверном username должен возвращаться статус 400.'
        )
        response_json = response.json()
        assert ('non_field_errors' in response_json or
                'error' in response_json), (
            'В ответе должно быть сообщение об ошибке.'
        )

    def test_invalid_password_returns_error(self, client, regular_user):
        """Тест: неверный password → ошибка."""
        data = {
            'username': regular_user.username,
            'password': 'wrongpass'
        }
        response = client.post(self.URL_TOKEN, data=data)

        assert response.status_code == HTTPStatus.BAD_REQUEST, (
            'При неверном password должен возвращаться статус 400.'
        )

    def test_empty_username_returns_error(self, client):
        """Тест: пустой username → ошибка."""
        data = {
            'username': '',
            'password': 'testpass1234'
        }
        response = client.post(self.URL_TOKEN, data=data)
        assert response.status_code == HTTPStatus.BAD_REQUEST, (
            'При пустом username должен возвращаться статус 400.'
        )

    def test_empty_password_returns_error(self, client, regular_user):
        """Тест: пустой password → ошибка."""
        data = {
            'username': regular_user.username,
            'password': ''
        }
        response = client.post(self.URL_TOKEN, data=data)
        assert response.status_code == HTTPStatus.BAD_REQUEST, (
            'При пустом password должен возвращаться статус 400.'
        )

    def test_missing_username_field_returns_error(self, client):
        """Тест: нет поля username → ошибка."""
        data = {
            'password': 'testpass1234'
        }
        response = client.post(self.URL_TOKEN, data=data)
        assert response.status_code == HTTPStatus.BAD_REQUEST, (
            'При отсутствии поля username должен возвращаться статус 400.'
        )

    def test_missing_password_field_returns_error(self, client, regular_user):
        """Тест: нет поля password → ошибка."""
        data = {
            'username': regular_user.username
        }
        response = client.post(self.URL_TOKEN, data=data)
        assert response.status_code == HTTPStatus.BAD_REQUEST, (
            'При отсутствии поля password должен возвращаться статус 400.'
        )
