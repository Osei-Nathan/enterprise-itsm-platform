from django.contrib import admin

from .models import ChangeRequest


@admin.register(ChangeRequest)
class ChangeRequestAdmin(admin.ModelAdmin):
    list_display = (
        'change_number',
        'title',
        'change_type',
        'risk',
        'status',
        'approval_status',
        'owner',
        'planned_start',
        'planned_end',
    )
    list_filter = (
        'change_type',
        'risk',
        'status',
        'approval_status',
        'department',
    )
    search_fields = (
        'change_number',
        'title',
        'description',
        'justification',
        'implementation_plan',
        'rollback_plan',
    )
