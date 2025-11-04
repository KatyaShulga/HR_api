import os
import django
from pathlib import Path
import logging

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_api.settings")
django.setup()

from rest_framework.test import APIClient
from get_token import get_token

logging.basicConfig(level=logging.DEBUG)


def run_import(token):
    """Функция для запуска импорта из excel-файла"""
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f'Token {token}')
    client.defaults['HTTP_HOST'] = 'localhost'

    tests_dir = Path(__file__).resolve().parent.parent
    file_path = tests_dir / 'data' / 'test_import.xlsx'

    try:
        with open(file_path, 'rb') as excel_file:
            response = client.post(
                '/api/workers/import/',
                {'excel_file': excel_file},
                format='multipart'
            )

            logging.debug(f"Статус ответа: {response.status_code}")
            logging.debug(
                f"Заголовки запроса: {response.request.get('headers')}"
            )

            if response.status_code not in [200, 201]:
                print(f"Ошибка при импорте: {response.status_code}")
                return

            print('Результат импорта:')
            print(response.json())

    except FileNotFoundError:
        print(f"Файл не найден: {file_path}")
    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")


if __name__ == '__main__':
    token = get_token()
    if token:
        print(f"Полученный токен: {token}")
        run_import(token)
    else:
        print("Не удалось получить токен")
