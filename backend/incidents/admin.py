from django.contrib import admin

from .models import Incident


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = (
        'incident_number',
        'title',
        'severity',
        'status',
        'major_incident',
        'incident_manager',
        'department',
        'detected_at',
    )
    list_filter = ('severity', 'status', 'major_incident', 'department')
    search_fields = ('incident_number', 'title', 'description')
    filter_horizontal = ('related_tickets', 'affected_assets')
