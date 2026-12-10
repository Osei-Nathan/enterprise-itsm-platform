from django.conf import settings
from django.db import models


class KnowledgeCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'knowledge categories'
        ordering = ('name',)

    def __str__(self):
        return self.name


class KnowledgeStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    REVIEW = 'REVIEW', 'In Review'
    PUBLISHED = 'PUBLISHED', 'Published'
    ARCHIVED = 'ARCHIVED', 'Archived'


class KnowledgeArticle(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    summary = models.TextField(blank=True)
    content = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=KnowledgeStatus.choices,
        default=KnowledgeStatus.DRAFT,
    )
    category = models.ForeignKey(
        KnowledgeCategory,
        on_delete=models.PROTECT,
        related_name='articles',
        null=True,
        blank=True,
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='authored_articles',
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='reviewed_articles',
        null=True,
        blank=True,
    )
    view_count = models.PositiveIntegerField(default=0)
    published_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    related_tickets = models.ManyToManyField(
        'tickets.Ticket',
        related_name='knowledge_articles',
        blank=True,
    )
    related_incidents = models.ManyToManyField(
        'incidents.Incident',
        related_name='knowledge_articles',
        blank=True,
    )
    related_problems = models.ManyToManyField(
        'problems.Problem',
        related_name='knowledge_articles',
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-published_at', '-created_at')

    def __str__(self):
        return self.title
