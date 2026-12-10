from django.contrib import admin

from .models import KnowledgeArticle, KnowledgeCategory


@admin.register(KnowledgeCategory)
class KnowledgeCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')
    search_fields = ('name', 'description')


@admin.register(KnowledgeArticle)
class KnowledgeArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'category', 'author', 'reviewer', 'view_count', 'published_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'slug', 'summary', 'content')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('related_tickets', 'related_incidents', 'related_problems')
