import logging
from datetime import date

from rest_framework import serializers

from .models import User, Worker
from .constants import MAX_LENGTH_NAME, MAX_LENGTH_POSITION


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class UserSerializer(serializers.ModelSerializer):
    """
    Сериализатор данных пользователя
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']
        read_only_fields = ['password']


class WorkerDetailSerializer(serializers.ModelSerializer):
    """
    Сериализатор для получения просмотра деталей записи о работнике
    """
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = Worker
        fields = '__all__'


class WorkerListSerializer(WorkerDetailSerializer):
    """
    Сериализатор для просмотра списка работников
    """
    class Meta(WorkerDetailSerializer.Meta):
        fields = (
            'id', 'first_name', 'middle_name',
            'last_name', 'position', 'is_active'
        )


class WorkerWriteSerializer(serializers.ModelSerializer):
    """
    Сериализатор для создания/изменения/удаления записи о работнике
    """
    email = serializers.EmailField()

    class Meta:
        model = Worker
        fields = '__all__'
        read_only_fields = ('created_by', 'hired_date')

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        worker = super().create(validated_data)
        logger.info(
            f'Сотрудник {worker.first_name} {worker.last_name} успешно создан.'
        )
        return worker

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            if attr not in ['created_by', 'hired_date']:
                setattr(instance, attr, value)
        instance.save()
        return instance

    def validate_name_field(self, value, field_name, max_length):
        if not value.strip():
            raise serializers.ValidationError(
                f'{field_name} не может быть пустым'
            )
        if len(value) > max_length:
            raise serializers.ValidationError(f'{field_name} слишком длинное')
        return value

    def validate_first_name(self, value):
        return self.validate_name_field(value, 'Имя', MAX_LENGTH_NAME)

    def validate_last_name(self, value):
        return self.validate_name_field(value, 'Фамилия', MAX_LENGTH_NAME)

    def validate_middle_name(self, value):
        if value:
            return self.validate_name_field(value, 'Отчество', MAX_LENGTH_NAME)
        return value

    def validate_position(self, value):
        return self.validate_name_field(
            value, 'Должность', MAX_LENGTH_POSITION
        )

    def validate_email(self, value):
        instance = self.instance
        if Worker.objects.filter(email=value).exists():
            if instance and Worker.objects.get(email=value) == instance:
                return value
            else:
                raise serializers.ValidationError(
                    'Пользователь с таким email уже существует'
                )
        return value

    def validate_date_field(self, value, field_name):
        if value > date.today():
            raise serializers.ValidationError(
                f'{field_name} не может быть в будущем'
            )
        return value

    def validate_hired_date(self, value):
        return self.validate_date_field(value, 'Дата приема')

    def validate_employment_end_date(self, value):
        hired_date = self.initial_data.get('hired_date', date.min)
        if value and value < hired_date:
            raise serializers.ValidationError(
                'Дата увольнения не может быть раньше даты приема'
            )
        return value

    def validate(self, attrs):
        if attrs.get('is_active') and attrs.get('employment_end_date'):
            raise serializers.ValidationError({
                'employment_end_date': (
                    'Уволенный сотрудник не может быть активным'
                )
            })
        return attrs
