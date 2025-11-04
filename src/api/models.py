from django.db import models
from django.contrib.auth import get_user_model

from .constants import (
    MAX_LENGTH_NAME, MAX_LENGTH_EMAIL, MAX_LENGTH_POSITION
)


User = get_user_model()


class Worker(models.Model):
    """
    Модель, содержащая информацию о сотруднике
    """
    first_name = models.CharField(
        verbose_name='Имя',
        max_length=MAX_LENGTH_NAME
    )
    middle_name = models.CharField(
        verbose_name='Отчество',
        max_length=MAX_LENGTH_NAME,
        blank=True
    )
    last_name = models.CharField(
        verbose_name='Фамилия',
        max_length=MAX_LENGTH_NAME,
        db_index=True
    )
    email = models.EmailField(
        verbose_name='email',
        max_length=MAX_LENGTH_EMAIL,
        unique=True,
        error_messages={
            'unique': 'ользователь с таким email уже существует.'
        },
    )
    position = models.CharField(
        verbose_name='Должность',
        max_length=MAX_LENGTH_POSITION,
        db_index=True
    )
    is_active = models.BooleanField(
        verbose_name='Активен',
        default=True,
        db_index=True
    )
    hired_date = models.DateField(
        verbose_name='Дата приема',
        auto_now_add=True
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.DO_NOTHING,
        verbose_name='Автор записи'
    )
    employment_end_date = models.DateField(
        verbose_name='Дата увольнения',
        blank=True, null=True
    )

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
        ordering = ('last_name',)

    def __str__(self):
        return f'{self.first_name} {self.last_name}'
