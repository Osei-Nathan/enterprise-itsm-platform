from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone

from accounts.models import Department, User, UserRole
from incidents.models import Incident
from problems.models import Problem
from tickets.models import Ticket

from .models import (
    ApprovalStatus,
    ChangeRequest,
    ChangeRisk,
    ChangeStatus,
    ChangeType,
)


class ChangeRequestModelTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='IT')
        self.requester = User.objects.create_user(
            username='change-requester',
            password='local-test-password',
            role=UserRole.EMPLOYEE,
            department=self.department,
        )
        self.owner = User.objects.create_user(
            username='change-owner',
            password='local-test-password',
            role=UserRole.IT_MANAGER,
            department=self.department,
        )
        self.approver = User.objects.create_user(
            username='change-approver',
            password='local-test-password',
            role=UserRole.ADMIN,
            department=self.department,
        )
        self.ticket = Ticket.objects.create(
            title='Email gateway change ticket',
            description='Change ticket for gateway maintenance.',
            requester=self.requester,
            department=self.department,
        )
        self.incident = Incident.objects.create(
            title='Email gateway incident',
            description='Email gateway outage.',
            reported_by=self.requester,
            department=self.department,
            primary_ticket=self.ticket,
        )
        self.problem = Problem.objects.create(
            title='Email gateway problem',
            description='Recurring gateway failures.',
            reported_by=self.requester,
            department=self.department,
        )

    def test_change_defaults_and_identity(self):
        change = ChangeRequest.objects.create(
            title='Patch email gateway',
            description='Apply vendor patch.',
            requested_by=self.requester,
        )

        self.assertTrue(change.change_number.startswith('CHG-'))
        self.assertEqual(change.change_type, ChangeType.NORMAL)
        self.assertEqual(change.risk, ChangeRisk.MEDIUM)
        self.assertEqual(change.status, ChangeStatus.DRAFT)
        self.assertEqual(change.approval_status, ApprovalStatus.PENDING)
        self.assertEqual(str(change), f'{change.change_number} - Patch email gateway')

    def test_change_links_owner_approver_and_related_records(self):
        approved_at = timezone.now()
        change = ChangeRequest.objects.create(
            title='Upgrade email gateway',
            description='Upgrade gateway firmware.',
            change_type=ChangeType.EMERGENCY,
            risk=ChangeRisk.HIGH,
            status=ChangeStatus.APPROVED,
            approval_status=ApprovalStatus.APPROVED,
            requested_by=self.requester,
            owner=self.owner,
            approver=self.approver,
            department=self.department,
            related_ticket=self.ticket,
            related_incident=self.incident,
            related_problem=self.problem,
            approved_at=approved_at,
        )

        self.assertEqual(change.owner, self.owner)
        self.assertEqual(change.approver, self.approver)
        self.assertEqual(change.related_ticket, self.ticket)
        self.assertEqual(change.related_incident, self.incident)
        self.assertEqual(change.related_problem, self.problem)
        self.assertEqual(change.approved_at, approved_at)

    def test_requester_cannot_be_deleted_while_change_exists(self):
        ChangeRequest.objects.create(
            title='Protected change',
            description='A change linked to this requester.',
            requested_by=self.requester,
        )

        with self.assertRaises(ProtectedError):
            self.requester.delete()
