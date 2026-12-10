from django.contrib import admin

from .models import Asset, AssetAssignment, AssetCategory


@admin.register(AssetCategory)
class AssetCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')
    search_fields = ('name', 'description')


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = (
        'asset_tag',
        'name',
        'asset_type',
        'status',
        'assigned_to',
        'department',
        'warranty_expiry',
    )
    list_filter = ('asset_type', 'status', 'category', 'department')
    search_fields = (
        'asset_tag',
        'name',
        'manufacturer',
        'model_name',
        'serial_number',
    )


@admin.register(AssetAssignment)
class AssetAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        'asset',
        'assigned_to',
        'assigned_by',
        'assigned_at',
        'returned_at',
    )
    list_filter = ('assigned_at', 'returned_at')
    search_fields = (
        'asset__asset_tag',
        'asset__name',
        'assigned_to__username',
    )
