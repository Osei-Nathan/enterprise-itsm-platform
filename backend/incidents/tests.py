from django.db.models.deletion import ProtectedError
from django.test import TestCase

from accounts.models import Department, User, UserRole
from assets.models import Asset, AssetCategory, AssetType
from tickets.models import Ticket

from .models import Incident, IncidentSeverity, IncidentStatus


class IncidentModelTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='IT')
        self.reporter = User.objects.create_user(
            username='incident-reporter',
            password='local-test-password',
            role=UserRole.EMPLOYEE,
            department=self.department,
        )
        self.manager = User.objects.create_user(
            username='incident-manager',
            password='local-test-password',
            role=UserRole.IT_MANAGER,
            department=self.department,
        )
        self.category = AssetCategory.objects.create(name='Computers')
        self.asset = Asset.objects.create(
            asset_tag='LAP-INC-001',
            name='Affected Laptop',
            category=self.category,
            asset_type=AssetType.LAPTOP,
        )
        self.primary_ticket = Ticket.objects.create(
            title='Email outage',
            description='Users cannot access email.',
            requester=self.reporter,
            department=self.department,
        )

    def test_incident_defaults_and_identity(self):
        incident = Incident.objects.create(
            title='Email service outage',
            description='Email is unavailable across the company.',
            reported_by=self.reporter,
            department=self.department,
            primary_ticket=self.primary_ticket,
        )

        self.assertTrue(incident.incident_number.startswith('INC-'))
        self.assertEqual(incident.severity, IncidentSeverity.SEV3)
        self.assertEqual(incident.status, IncidentStatus.DETECTED)
        self.assertFalse(incident.major_incident)
        self.assertEqual(str(incident), f'{incident.incident_number} - Email service outage')

    def test_incident_links_manager_tickets_and_assets(self):
        related_ticket = Ticket.objects.create(
            title='Outlook login failures',
            description='Related login failures.',
            requester=self.reporter,
            department=self.department,
        )
        incident = Incident.objects.create(
            title='Major email outage',
            description='Email unavailable for a subset of users.',
            severity=IncidentSeverity.SEV1,
            status=IncidentStatus.INVESTIGATING,
            major_incident=True,
            reported_by=self.reporter,
            incident_manager=self.manager,
            department=self.department,
            primary_ticket=self.primary_ticket,
        )
        incident.related_tickets.add(related_ticket)
        incident.affected_assets.add(self.asset)

        self.assertEqual(incident.incident_manager, self.manager)
        self.assertTrue(incident.major_incident)
        self.assertIn(related_ticket, incident.related_tickets.all())
        self.assertIn(self.asset, incident.affected_assets.all())

    def test_reporter_cannot_be_deleted_while_incident_exists(self):
        Incident.objects.create(
            title='Service outage',
            description='Service unavailable.',
            reported_by=self.reporter,
            department=self.department,
        )

        with self.assertRaises(ProtectedError):
            self.reporter.delete()
