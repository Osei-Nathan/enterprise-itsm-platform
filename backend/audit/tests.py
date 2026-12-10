from django.test import TestCase

from accounts.models import Department, User, UserRole

from .models import AuditAction, AuditLog


class AuditLogModelTests(TestCase):
    def setUp(self):
        department = Department.objects.create(name='IT')
        self.actor = User.objects.create_user(
            username='audit-actor',
            password='local-test-password',
            role=UserRole.ADMIN,
            department=department,
        )

    def test_audit_log_defaults_and_identity(self):
        log = AuditLog.objects.create(
            actor=self.actor,
            action=AuditAction.UPDATE,
            object_type='Ticket',
            object_id='42',
            description='Ticket status changed.',
        )

        self.assertEqual(log.action, AuditAction.UPDATE)
        self.assertEqual(log.object_type, 'Ticket')
        self.assertEqual(log.object_id, '42')
        self.assertEqual(log.changes, {})
        self.assertIn('audit-actor', str(log))

    def test_audit_log_stores_change_details_and_request_metadata(self):
        log = AuditLog.objects.create(
            actor=self.actor,
            action=AuditAction.STATUS_CHANGE,
            object_type='Ticket',
            object_id='42',
            description='Ticket status changed.',
            changes={'status': {'before': 'OPEN', 'after': 'ASSIGNED'}},
            ip_address='127.0.0.1',
            user_agent='Test Browser',
        )

        self.assertEqual(log.changes['status']['before'], 'OPEN')
        self.assertEqual(log.changes['status']['after'], 'ASSIGNED')
        self.assertEqual(log.ip_address, '127.0.0.1')

    def test_system_audit_log_can_have_no_actor(self):
        log = AuditLog.objects.create(
            action=AuditAction.OTHER,
            object_type='SLA',
            object_id='1',
            description='Automated SLA check.',
        )

        self.assertIsNone(log.actor)
        self.assertIn('System', str(log))
