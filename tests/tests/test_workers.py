import json
import pytest
from http import HTTPStatus
from django.utils import timezone

from api.models import Worker


@pytest.mark.django_db
class TestWorkerAPI:
    URL_WORKERS = '/api/workers/'

    VALID_WORKER_DATA = {
        'first_name': 'Иван',
        'last_name': 'Иванов',
        'email': 'ivan.ivanov@example.com',
        'position': 'Инженер',
    }

    def test_admin_can_create_worker(self, client, admin_user, admin_token):
        """
        Тест: администратор может создать работника.
        """
        token = admin_token
        client.force_login(admin_user)

        response = client.post(
            self.URL_WORKERS,
            data=self.VALID_WORKER_DATA,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Token {token.key}'
        )

        assert response.status_code == HTTPStatus.CREATED, (
            'Администратор должен иметь право'
            'создавать работника (статус 201).'
        )

        worker = Worker.objects.get(email=self.VALID_WORKER_DATA['email'])
        assert worker.first_name == self.VALID_WORKER_DATA['first_name']
        assert worker.last_name == self.VALID_WORKER_DATA['last_name']
        assert worker.email == self.VALID_WORKER_DATA['email']
        assert worker.position == self.VALID_WORKER_DATA['position']
        assert worker.created_by == admin_user

        assert worker.is_active is True
        assert worker.hired_date == timezone.now().date()

    def test_regular_user_cannot_create_worker(
            self, client, regular_user, regular_token
    ):
        """
        Тест: обычный пользователь не может создать работника.
        """
        token = regular_token
        client.force_login(regular_user)

        response = client.post(
            self.URL_WORKERS,
            data=self.VALID_WORKER_DATA,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Token {token.key}'
        )

        assert response.status_code in [
            HTTPStatus.FORBIDDEN, HTTPStatus.UNAUTHORIZED
        ], (
            'Обычный пользователь не должен иметь права создавать работника.'
        )

        assert not Worker.objects.filter(
            email=self.VALID_WORKER_DATA['email']
        ).exists()

    def test_unauthenticated_user_cannot_create_worker(self, client):
        """
        Тест: неавторизованный пользователь не может создать работника.
        """
        response = client.post(
            self.URL_WORKERS,
            data=self.VALID_WORKER_DATA,
            content_type='application/json'
        )

        assert response.status_code in [
            HTTPStatus.FORBIDDEN, HTTPStatus.UNAUTHORIZED
        ], (
            'Неавторизованный пользователь не имеет права создавать работника.'
        )

        assert not Worker.objects.filter(
            email=self.VALID_WORKER_DATA['email']
        ).exists()

    def test_required_fields_validation(self, client, admin_user, admin_token):
        """
        Тест: проверка обязательных полей
        (без email создание должно провалиться).
        """

        token = admin_token
        client.force_login(admin_user)

        required_fields = ['first_name', 'last_name', 'email', 'position']

        for field in required_fields:
            invalid_data = self.VALID_WORKER_DATA.copy()
            invalid_data.pop(field)

            response = client.post(
                self.URL_WORKERS,
                data=invalid_data,
                content_type='application/json',
                HTTP_AUTHORIZATION=f'Token {token.key}'
            )

            assert response.status_code == HTTPStatus.BAD_REQUEST, (
                f'При отсутствии обязательного поля {field} '
                f'должен возвращаться статус 400.'
            )

            response_json = response.json()
            assert field in response_json, (
                f'В ответе должна быть ошибка по полю {field}.'
            )
            assert 'Обязательное поле.' in str(response_json[field]), (
                f'Сообщение об ошибке должно указывать, '
                f'что поле {field} обязательное.'
            )

    def test_unique_email_validation(self, client, admin_user, admin_token):
        """
        Тест: запрет на создание работника с уже существующим email.
        """
        Worker.objects.create(
            first_name='Другой',
            last_name='Работник',
            email=self.VALID_WORKER_DATA['email'],
            position='Менеджер',
            created_by=admin_user
        )

        token = admin_token

        client.force_login(admin_user)
        response = client.post(
            self.URL_WORKERS,
            data=self.VALID_WORKER_DATA,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Token {token.key}'
        )

        assert response.status_code == HTTPStatus.BAD_REQUEST, (
            'Если работник с таким email уже существует '
            'должен возвращаться статус 400.'
        )

        response_json = response.json()
        assert 'email' in response_json, (
            'В ответе должна быть ошибка по полю email'
            'если работник с таким email уже существует '
        )
        assert 'уже существует' in str(response_json['email']).lower(), (
            'Сообщение должно указывать что такой email уже существует.'
        )

    @pytest.mark.parametrize(
        'user_fixture,token_fixture,method,'
        'updated_data,can_update,expected_status',
        [
            ('admin_user', 'admin_token', 'patch',
             {'position': 'Ведущий инженер'}, True, HTTPStatus.OK),
            ('regular_user', 'regular_token', 'patch',
             {'position': 'Ведущий инженер'}, False, HTTPStatus.FORBIDDEN),
            (None, None, 'patch',
             {'position': 'Ведущий инженер'}, False, HTTPStatus.UNAUTHORIZED),
            (
                'admin_user',
                'admin_token',
                'put',
                {
                    'first_name': 'Иван',
                    'last_name': 'Иванов',
                    'email': 'ivan@example.com',
                    'position': 'Ведущий инженер'
                },
                True,
                HTTPStatus.OK
            ),
            (
                'regular_user',
                'regular_token',
                'put',
                {
                    'first_name': 'Иван',
                    'last_name': 'Иванов',
                    'email': 'ivan@example.com',
                    'position': 'Ведущий инженер'
                },
                False,
                HTTPStatus.FORBIDDEN
            ),
            (
                None,
                None,
                'put',
                {
                    'first_name': 'Иван',
                    'last_name': 'Иванов',
                    'email': 'ivan@example.com',
                    'position': 'Ведущий инженер'
                },
                False,
                HTTPStatus.UNAUTHORIZED
            ),
        ],
    )
    def test_partial_update_worker_permissions(
        self, client, request, user_fixture, token_fixture,
        method, updated_data, can_update, expected_status, worker
    ):
        """
        Тест: обновление данных о работнике доступно только администратору.
        Проверяет:
        - частичное обновление через PATCH;
        - полное обновление через PUT;
        - права доступа для разных ролей.
        """
        url = f'{self.URL_WORKERS}{worker.id}/'
        original_created_by = worker.created_by

        if user_fixture and token_fixture:
            user = request.getfixturevalue(user_fixture)
            token = request.getfixturevalue(token_fixture)
            client.force_login(user)
            auth_header = f'Token {token.key}'
        else:
            auth_header = None

        response = getattr(client, method)(
            url,
            data=json.dumps(updated_data),
            content_type='application/json',
            **({'HTTP_AUTHORIZATION': auth_header} if auth_header else {})
        )

        assert response.status_code == expected_status, \
            f'Response: {response.data}'

        worker.refresh_from_db()
        assert worker.created_by == original_created_by, \
            "Поле created_by изменять нельзя"

        if can_update:
            worker.refresh_from_db()
            assert worker.position == 'Ведущий инженер'
        else:
            assert Worker.objects.get(
                id=worker.id
            ).position != 'Ведущий инженер'

    @pytest.mark.parametrize(
        'user_fixture,token_fixture,can_delete,expected_status',
        [
            ('admin_user', 'admin_token', True, HTTPStatus.NO_CONTENT),
            ('regular_user', 'regular_token', False, HTTPStatus.FORBIDDEN),
            (None, None, False, HTTPStatus.UNAUTHORIZED),
        ]
    )
    def test_delete_worker_permissions(
        self, client, request, user_fixture, token_fixture,
        can_delete, expected_status, worker
    ):
        """
        Тест: удаление работника доступно только администратору.
        Проверяет:
        - успешное удаление администратором (204 No Content);
        - запрет для обычного пользователя (403 Forbidden);
        - запрет для анонимного пользователя (401 Unauthorized).
        """
        url = f'{self.URL_WORKERS}{worker.id}/'

        if user_fixture and token_fixture:
            user = request.getfixturevalue(user_fixture)
            token = request.getfixturevalue(token_fixture)
            client.force_login(user)
            auth_header = f'Token {token.key}'
        else:
            auth_header = None

        response = client.delete(
            url,
            **({'HTTP_AUTHORIZATION': auth_header} if auth_header else {})
        )

        assert response.status_code == expected_status, \
            f'Response: {response.data}, Expected: {expected_status}'

        try:
            worker.refresh_from_db()
            assert not can_delete, 'Работник был удалён, хотя не должен был'
        except Worker.DoesNotExist:
            assert can_delete, 'Работник не должен был быть удалён'

    @pytest.mark.parametrize(
        'user_fixture,token_fixture,expected_status',
        [
            ('admin_user', 'admin_token', HTTPStatus.OK),
            ('regular_user', 'regular_token', HTTPStatus.OK),
            (None, None, HTTPStatus.UNAUTHORIZED),  # Аноним — запрещён
        ]
    )
    def test_get_workers_list_permissions(
        self, client, request, user_fixture, token_fixture, expected_status
    ):
        """
        Тест: доступ к списку работников (GET /api/workers/) 
        - доступен для админа и авторизованного пользователя;
        - запрещён для анонима.
        """
        url = self.URL_WORKERS

        if user_fixture and token_fixture:
            user = request.getfixturevalue(user_fixture)
            token = request.getfixturevalue(token_fixture)
            client.force_login(user)
            auth_header = f'Token {token.key}'
        else:
            auth_header = None

        response = client.get(
            url,
            **({'HTTP_AUTHORIZATION': auth_header} if auth_header else {})
        )

        assert response.status_code == expected_status, \
            f'Response: {response.data}, Expected: {expected_status}'

        if expected_status == HTTPStatus.OK:
            assert 'results' in response.json(), \
                'Ответ должен содержать пагинацию (поле "results")'
            assert isinstance(response.json()['results'], list), \
                'Поле "results" должно быть списком'

    @pytest.mark.parametrize(
        'user_fixture,token_fixture,expected_status',
        [
            ('admin_user', 'admin_token', HTTPStatus.OK),
            ('regular_user', 'regular_token', HTTPStatus.OK),
            (None, None, HTTPStatus.UNAUTHORIZED),
        ]
    )
    def test_get_worker_detail_permissions(
        self, client, request, user_fixture, token_fixture, expected_status, worker
    ):
        """
        Тест: доступ к детальной информации о работнике (GET /api/workers/{id}/)
        - доступен для админа и авторизованного пользователя;
        - запрещён для анонима.
        """
        url = f'{self.URL_WORKERS}{worker.id}/'

        if user_fixture and token_fixture:
            user = request.getfixturevalue(user_fixture)
            token = request.getfixturevalue(token_fixture)
            client.force_login(user)
            auth_header = f'Token {token.key}'
        else:
            auth_header = None

        response = client.get(
            url,
            **({'HTTP_AUTHORIZATION': auth_header} if auth_header else {})
        )

        assert response.status_code == expected_status, \
            f'Response: {response.data}, Expected: {expected_status}'

        if expected_status == HTTPStatus.OK:
            response_data = response.json()
            assert response_data['id'] == worker.id
            assert response_data['first_name'] == worker.first_name
            assert response_data['last_name'] == worker.last_name
            assert response_data['email'] == worker.email
            assert response_data['position'] == worker.position

    def test_new_worker_appears_in_list_with_pagination(
        self, client, admin_user, admin_token
    ):
        """
        Тест: после создания работника его данные появляются в списке.
        Проверяет:
        - новый работник виден при GET к /api/workers/;
        - работает пагинация: 2 работника на странице.
        """

        workers_data = [
            {
                'first_name': 'Алексей',
                'last_name': 'Петров',
                'email': 'alexey.petrov@example.com',
                'position': 'Инженер'
            },
            {
                'first_name': 'Мария',
                'last_name': 'Сидорова',
                'email': 'maria.sidorova@example.com',
                'position': 'Аналитик'
            },
            {
                'first_name': 'Дмитрий',
                'last_name': 'Козлов',
                'email': 'dmitry.kozlov@example.com',
                'position': 'Менеджер'
            }
        ]

        client.force_login(admin_user)
        auth_header = f'Token {admin_token.key}'
        created_workers = []

        for data in workers_data:
            response = client.post(
                self.URL_WORKERS,
                data=data,
                content_type='application/json',
                HTTP_AUTHORIZATION=auth_header
            )
            assert response.status_code == HTTPStatus.CREATED, \
                f'Не удалось создать работника: {data}'
            created_workers.append(response.json()['id'])

        # Проверяем список с пагинацией
        page_sizes = [1, 2]

        for page_size in page_sizes:
            # Первая страница
            response = client.get(
                self.URL_WORKERS,
                {'limit': page_size, 'page': 1},
                HTTP_AUTHORIZATION=auth_header
            )
            assert response.status_code == HTTPStatus.OK
            data = response.json()

            assert 'count' in data, \
                'Ответ должен содержать общее число записей'
            assert data['count'] >= 3, 'Должно быть минимум 3 работника'

            assert 'results' in data, 'Ответ должен содержать "results"'
            assert len(data['results']) == min(page_size, 3), \
                f'На первой странице должно быть {min(page_size, 3)} записей'

            # Вторая страница
            if data['count'] > page_size:
                response = client.get(
                    self.URL_WORKERS,
                    {'limit': page_size, 'page': 2},
                    HTTP_AUTHORIZATION=auth_header
                )
                assert response.status_code == HTTPStatus.OK
                data = response.json()

                remaining = data['count'] - page_size
                assert len(data['results']) == min(page_size, remaining), \
                    f'На второй странице должно быть {min(page_size, remaining)} записей'

        for worker_id, expected_data in zip(created_workers, workers_data):
            response = client.get(
                f'{self.URL_WORKERS}{worker_id}/',
                HTTP_AUTHORIZATION=auth_header
            )
            assert response.status_code == HTTPStatus.OK
            detail_data = response.json()

            assert 'first_name' in detail_data, \
                f'В детальных данных нет first_name работника {worker_id}'
            assert detail_data['first_name'] == expected_data['first_name'], \
                f'First_name не совпадает для работника {worker_id}'
            assert 'last_name' in detail_data, \
                f'В детальных данных нет last_name работника {worker_id}'
            assert detail_data['last_name'] == expected_data['last_name'], \
                f'Last_name не совпадает для работника {worker_id}'
            assert 'position' in detail_data, \
                f'В детальных данных нет position работника {worker_id}'
            assert detail_data['position'] == expected_data['position'], \
                f'Position не совпадает для работника {worker_id}'
            assert 'email' in detail_data, \
                f'В детальных данных нет email для работника {worker_id}'
            assert detail_data['email'] == expected_data['email'], \
                f'Email не совпадает для работника {worker_id}'
