import pandas as pd

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.core.exceptions import ObjectDoesNotExist, ValidationError

from .models import Worker, User
from .serializers import (
    WorkerDetailSerializer, WorkerListSerializer,
    WorkerWriteSerializer
)
from .permissions import IsAdminOrReadOnly


class WorkerViewSet(viewsets.ModelViewSet):
    """
    Представление для образботки запросов на получение, создание,
    изменение, удаление информации о сотрудниках
    """
    queryset = Worker.objects.all()
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (DjangoFilterBackend,)
    filterset_fields = ('is_active', 'position')
    serializer_class = WorkerDetailSerializer
    serializer_classes = {
        'retrieve': WorkerDetailSerializer,
        'list': WorkerListSerializer,
        'create': WorkerWriteSerializer,
        'update': WorkerWriteSerializer,
        'partial_update': WorkerWriteSerializer
    }

    def get_serializer_class(self):
        return self.serializer_classes.get(self.action, self.serializer_class)

    @action(
        detail=False,
        methods=['POST'],
        url_path='import',
        permission_classes=[IsAuthenticated]
    )
    def import_excel(self, request):
        """Метод для импорта из excel файла"""
        try:
            excel_file = request.data.get('excel_file')
            if not excel_file:
                return Response(
                    {'error': 'Файл не был предоставлен'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                df = pd.read_excel(excel_file, engine='openpyxl')
            except pd.errors.EmptyDataError:
                return Response(
                    {'error': 'Файл пуст'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            except pd.errors.ParserError:
                return Response(
                    {'error': 'Ошибка парсинга файла'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            except Exception as e:
                return Response(
                    {'error': f'Не удалось прочитать файл: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            success_count = 0
            error_count = 0
            errors = []

            for _, row in df.iterrows():
                try:
                    author_full = row.get('Автор записи', '').strip()

                    parts = author_full.split()
                    if len(parts) < 2:
                        raise ValueError(
                            f'Поле "Автор записи" заполнено некорректно: '
                            f'{author_full}'
                        )

                    last_name = parts[0]

                    try:
                        user = User.objects.get(last_name=last_name)
                    except User.DoesNotExist:
                        raise ValueError(
                            'Пользователь с ФИО {author_full} не найден'
                        )
                    except User.MultipleObjectsReturned:
                        raise ValueError(
                            f'Найдено несколько пользователей с ФИО '
                            f'{author_full}'
                        )

                    try:
                        is_active_value = row.get(
                            'Активен', ''
                        ).strip().lower()
                        if is_active_value in ['да', 'yes', 'y', '1', 'true']:
                            is_active_value = True
                        elif is_active_value in ['нет', 'no', 'n', '0', 'false']:
                            is_active_value = False
                        else:
                            raise ValueError(
                                f'Некорректное значение поля "Активен": '
                                f'{is_active_value}'
                            )

                    except ValueError as ve:
                        error_count += 1
                        errors.append(f'Ошибка в поле "Активен": {str(ve)}')

                    raw_date = row.get('Дата увольнения')

                    if pd.isna(raw_date) or raw_date == '':
                        employment_end_date = None
                    else:
                        try:
                            employment_end_date = pd.to_datetime(
                                raw_date
                            ).date()
                        except ValueError:
                            raise ValueError(
                                f'Некорректный формат даты: {raw_date}'
                            )

                    worker_data = {
                        'first_name': row['Имя'],
                        'middle_name': row['Отчество'],
                        'last_name': row['Фамилия'],
                        'email': row['email'],
                        'position': row['Должность'],
                        'is_active': is_active_value,
                        'created_by': user,
                        'employment_end_date': employment_end_date,
                    }

                    serializer = WorkerWriteSerializer(data=worker_data)
                    if not serializer.is_valid():
                        raise ValidationError(serializer.errors)

                    Worker.objects.create(**worker_data)
                    success_count += 1

                except ObjectDoesNotExist:
                    error_count += 1
                    errors.append(
                        f'Пользователь с ID {row['Автор записи']} не найден'
                    )

                except ValidationError as ve:
                    error_count += 1
                    errors.append(f'Ошибка валидации: {ve}')

                except Exception as e:
                    error_count += 1
                    errors.append(f'Неизвестная ошибка: {str(e)}')

            report = {
                'success_count': success_count,
                'error_count': error_count,
                'errors': errors,
                'message': 'Данные успешно импортированы'
            }

            if error_count == 0:
                report['message'] = 'Данные успешно импортированы'
            else:
                report['message'] = (
                    f'Импорт выполнен с ошибками ({error_count} ошибок)'
                )

            return Response(
                {'report': report},
                status=status.HTTP_201_CREATED
            )

        except Exception as e:
            return Response(
                {'error': f'Внутренняя ошибка сервера: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
