import os
import django
from django.test import Client
from django.core.exceptions import ImproperlyConfigured
import logging

logging.basicConfig(level=logging.DEBUG)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_api.settings")
django.setup()


def get_token():
    """Функция для получения token"""
    try:
        client = Client(HTTP_HOST='localhost')
        response = client.post(
            '/api/token-auth/',
            {
                'username': 'user_1',
                'password': '123##$20!!!'
            },
            format='json'
        )

        logging.debug(f"Статус ответа: {response.status_code}")
        logging.debug(f"Ответ сервера: {response.content}")

        if response.status_code != 200:
            raise ImproperlyConfigured(
                f"Ошибка получения токена: {response.status_code}"
            )

        response_data = response.json()
        logging.debug(f"Данные ответа: {response_data}")

        if 'access' in response_data:
            token = response_data['access']
        elif 'token' in response_data:
            token = response_data['token']
        else:
            raise ImproperlyConfigured("Токен не найден в ответе")

        return token

    except Exception as e:
        logging.error(f"Произошла ошибка: {str(e)}")
        return None


if __name__ == '__main__':
    token = get_token()
    if token:
        print(f'Получен токен: {token}')
    else:
        print('Не удалось получить токен')
