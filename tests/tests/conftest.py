import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


import pytest
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token

from api.models import Worker


User = get_user_model()


@pytest.fixture
def regular_user():
    """Фикстура для создания обычного пользователя: HR-сотрудника"""
    return User.objects.create_user(
        username='regular_user',
        password='testpass1234',
        email='tegular_user@example.com'
    )


@pytest.fixture
def admin_user():
    """Фикстура для создания администратора"""
    return User.objects.create_superuser(
        username='adminuser',
        password='adminpass',
        email='admin@example.com'
    )


@pytest.fixture
def worker(regular_user):
    """Фикстура для создания работника"""
    return Worker.objects.create(
        first_name='Иван',
        last_name='Иванов',
        middle_name='Иванович',
        email='ivan@example.com',
        position='Разработчик',
        created_by=regular_user
    )


@pytest.fixture
def admin_token(admin_user):
    """Токен для администратора"""
    token, _ = Token.objects.get_or_create(user=admin_user)
    return token


@pytest.fixture
def regular_token(regular_user):
    """Токен для обычного пользователя"""
    token, _ = Token.objects.get_or_create(user=regular_user)
    return token
