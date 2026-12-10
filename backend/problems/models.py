import uuid

from django.conf import settings
from django.db import models


def generate_problem_number():
    return f'PRB-{uuid.uuid4().hex[:12].upper()}'


class ProblemPriority(models.TextChoices):
    CRITICAL = 'CRITICAL', 'Critical'
    HIGH = 'HIGH', 'High'
    MEDIUM = 'MEDIUM', 'Medium'
    LOW = 'LOW', 'Low'


class ProblemStatus(models.TextChoices):
    LOGGED = 'LOGGED', 'Logged'
    INVESTIGATING = 'INVESTIGATING', 'Investigating'
    ROOT_CAUSE_IDENTIFIED = 'ROOT_CAUSE_IDENTIFIED', 'Root Cause Identified'
    WORKAROUND_AVAILABLE = 'WORKAROUND_AVAILABLE', 'Workaround Available'
    RESOLVED = 'RESOLVED', 'Resolved'
    CLOSED = 'CLOSED', 'Closed'


class Problem(models.Model):
    problem_number = models.CharField(
        max_length=16,
        unique=True,
        default=generate_problem_number,
        editable=False,
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    priority = models.CharField(
        max_length=20,
        choices=ProblemPriority.choices,
        default=ProblemPriority.MEDIUM,
    )
    status = models.CharField(
        max_length=30,
        choices=ProblemStatus.choices,
        default=ProblemStatus.LOGGED,
    )
    root_cause = models.TextField(blank=True)
    workaround = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='owned_problems',
        null=True,
        blank=True,
    )
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='reported_problems',
    )
    department = models.ForeignKey(
        'accounts.Department',
        on_delete=models.SET_NULL,
        related_name='problems',
        null=True,
        blank=True,
    )
    related_incidents = models.ManyToManyField(
        'incidents.Incident',
        related_name='problems',
        blank=True,
    )
    related_tickets = models.ManyToManyField(
        'tickets.Ticket',
        related_name='problems',
        blank=True,
    )
    detected_at = models.DateTimeField(null=True, blank=True)
    root_cause_identified_at = models.DateTimeField(null=True, blank=True)
    workaround_available_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f'{self.problem_number} - {self.title}'
