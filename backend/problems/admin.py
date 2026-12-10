from django.contrib import admin

from .models import Problem


@admin.register(Problem)
class ProblemAdmin(admin.ModelAdmin):
    list_display = (
        'problem_number',
        'title',
        'priority',
        'status',
        'owner',
        'department',
        'created_at',
    )
    list_filter = ('priority', 'status', 'department')
    search_fields = ('problem_number', 'title', 'description', 'root_cause', 'workaround')
    filter_horizontal = ('related_incidents', 'related_tickets')
