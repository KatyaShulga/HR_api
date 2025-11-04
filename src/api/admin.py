from django.contrib import admin

from .models import Worker


@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'last_name', 'first_name', 'middle_name', 'email',
        'position', 'hired_date', 'created_by', 'is_active',
        'employment_end_date'
    )
    search_fields = ('last_name',)
    list_filter = ('position', 'is_active')
