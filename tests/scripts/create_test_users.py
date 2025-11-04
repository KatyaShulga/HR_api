import os
import django
from django.contrib.auth import get_user_model


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_api.settings")
django.setup()

User = get_user_model()


def create_test_users():
    """
    Функуция создает тестовых пользователей, от имени которых созданы
    записи в тестовом эксель-файле
    """
    if not User.objects.filter(username='user_1').exists():
        User.objects.create_user(
            username='user_1',
            password='123##$20!!!',
            last_name='Николаева',
            first_name='Наталья',
        )

    if not User.objects.filter(username='user_2').exists():
        User.objects.create_user(
            username='user_2',
            password='456$#!!30$$$',
            last_name='Логинов',
            first_name='Виктор',
        )


if __name__ == '__main__':
    try:
        create_test_users()
        print("Тестовые пользователи успешно созданы")
    except Exception as e:
        print(f"Ошибка при создании тестовых пользователей: {str(e)}")
