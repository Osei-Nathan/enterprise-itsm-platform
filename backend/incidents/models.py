import uuid

from django.conf import settings
from django.db import models


def generate_incident_number():
    return f'INC-{uuid.uuid4().hex[:12].upper()}'


class IncidentSeverity(models.TextChoices):
    SEV1 = 'SEV1', 'SEV1 - Critical'
    SEV2 = 'SEV2', 'SEV2 - High'
    SEV3 = 'SEV3', 'SEV3 - Medium'
    SEV4 = 'SEV4', 'SEV4 - Low'


class IncidentStatus(models.TextChoices):
    DETECTED = 'DETECTED', 'Detected'
    INVESTIGATING = 'INVESTIGATING', 'Investigating'
    IDENTIFIED = 'IDENTIFIED', 'Identified'
    MONITORING = 'MONITORING', 'Monitoring'
    RESOLVED = 'RESOLVED', 'Resolved'
    CLOSED = 'CLOSED', 'Closed'


class Incident(models.Model):
    incident_number = models.CharField(
        max_length=16,
        unique=True,
        default=generate_incident_number,
        editable=False,
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    severity = models.CharField(
        max_length=20,
        choices=IncidentSeverity.choices,
        default=IncidentSeverity.SEV3,
    )
    status = models.CharField(
        max_length=20,
        choices=IncidentStatus.choices,
        default=IncidentStatus.DETECTED,
    )
    major_incident = models.BooleanField(default=False)
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='reported_incidents',
    )
    incident_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='managed_incidents',
        null=True,
        blank=True,
    )
    department = models.ForeignKey(
        'accounts.Department',
        on_delete=models.SET_NULL,
        related_name='incidents',
        null=True,
        blank=True,
    )
    primary_ticket = models.ForeignKey(
        'tickets.Ticket',
        on_delete=models.PROTECT,
        related_name='primary_incidents',
        null=True,
        blank=True,
    )
    related_tickets = models.ManyToManyField(
        'tickets.Ticket',
        related_name='related_incidents',
        blank=True,
    )
    affected_assets = models.ManyToManyField(
        'assets.Asset',
        related_name='incidents',
        blank=True,
    )
    detected_at = models.DateTimeField(null=True, blank=True)
    identified_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-detected_at', '-created_at')

    def __str__(self):
        return f'{self.incident_number} - {self.title}'
