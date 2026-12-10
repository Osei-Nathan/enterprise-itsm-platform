from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'actor', 'action', 'object_type', 'object_id', 'ip_address')
    list_filter = ('action', 'created_at', 'object_type')
    search_fields = ('actor__username', 'object_type', 'object_id', 'description')
    readonly_fields = ('created_at',)
