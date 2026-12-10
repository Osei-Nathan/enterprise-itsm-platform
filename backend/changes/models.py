from django.db import models
import uuid
from django.conf import settings


def generate_change_number():
    return f'CHG-{uuid.uuid4().hex[:12].upper()}'


class ChangeType(models.TextChoices):
    STANDARD = 'STANDARD', 'Standard'
    NORMAL = 'NORMAL', 'Normal'
    EMERGENCY = 'EMERGENCY', 'Emergency'


class ChangeRisk(models.TextChoices):
    LOW = 'LOW', 'Low'
    MEDIUM = 'MEDIUM', 'Medium'
    HIGH = 'HIGH', 'High'


class ChangeStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    PENDING_APPROVAL = 'PENDING_APPROVAL', 'Pending Approval'
    APPROVED = 'APPROVED', 'Approved'
    SCHEDULED = 'SCHEDULED', 'Scheduled'
    IMPLEMENTING = 'IMPLEMENTING', 'Implementing'
    COMPLETED = 'COMPLETED', 'Completed'
    FAILED = 'FAILED', 'Failed'
    CANCELLED = 'CANCELLED', 'Cancelled'


class ApprovalStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    APPROVED = 'APPROVED', 'Approved'
    REJECTED = 'REJECTED', 'Rejected'


class ChangeRequest(models.Model):
    change_number = models.CharField(
        max_length=16,
        unique=True,
        default=generate_change_number,
        editable=False,
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    justification = models.TextField(blank=True)
    implementation_plan = models.TextField(blank=True)
    rollback_plan = models.TextField(blank=True)
    change_type = models.CharField(
        max_length=20,
        choices=ChangeType.choices,
        default=ChangeType.NORMAL,
    )
    risk = models.CharField(
        max_length=20,
        choices=ChangeRisk.choices,
        default=ChangeRisk.MEDIUM,
    )
    status = models.CharField(
        max_length=30,
        choices=ChangeStatus.choices,
        default=ChangeStatus.DRAFT,
    )
    approval_status = models.CharField(
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING,
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='requested_changes',
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='owned_changes',
        null=True,
        blank=True,
    )
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='approved_changes',
        null=True,
        blank=True,
    )
    department = models.ForeignKey(
        'accounts.Department',
        on_delete=models.SET_NULL,
        related_name='changes',
        null=True,
        blank=True,
    )
    related_ticket = models.ForeignKey(
        'tickets.Ticket',
        on_delete=models.SET_NULL,
        related_name='changes',
        null=True,
        blank=True,
    )
    related_incident = models.ForeignKey(
        'incidents.Incident',
        on_delete=models.SET_NULL,
        related_name='changes',
        null=True,
        blank=True,
    )
    related_problem = models.ForeignKey(
        'problems.Problem',
        on_delete=models.SET_NULL,
        related_name='changes',
        null=True,
        blank=True,
    )
    planned_start = models.DateTimeField(null=True, blank=True)
    planned_end = models.DateTimeField(null=True, blank=True)
    implemented_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f'{self.change_number} - {self.title}'
