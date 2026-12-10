from django.test import TestCase
from django.utils import timezone

from accounts.models import Department, User, UserRole
from tickets.models import Ticket

from .models import Notification, NotificationChannel, NotificationStatus


class NotificationModelTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='IT')
        self.recipient = User.objects.create_user(
            username='notification-user',
            password='local-test-password',
            role=UserRole.EMPLOYEE,
            department=self.department,
        )
        self.ticket = Ticket.objects.create(
            title='Notification ticket',
            description='Ticket for notification testing.',
            requester=self.recipient,
            department=self.department,
        )

    def test_notification_defaults_and_identity(self):
        notification = Notification.objects.create(
            recipient=self.recipient,
            title='Ticket update',
            message='Your ticket was updated.',
            ticket=self.ticket,
        )

        self.assertEqual(notification.channel, NotificationChannel.IN_APP)
        self.assertEqual(notification.status, NotificationStatus.PENDING)
        self.assertEqual(notification.ticket, self.ticket)
        self.assertIsNone(notification.read_at)

    def test_notification_can_be_sent_and_read(self):
        sent_at = timezone.now()
        notification = Notification.objects.create(
            recipient=self.recipient,
            channel=NotificationChannel.EMAIL,
            status=NotificationStatus.SENT,
            title='Ticket assigned',
            message='A ticket was assigned to you.',
            ticket=self.ticket,
            sent_at=sent_at,
            read_at=timezone.now(),
        )

        self.assertEqual(notification.channel, NotificationChannel.EMAIL)
        self.assertEqual(notification.status, NotificationStatus.SENT)
        self.assertIsNotNone(notification.sent_at)
        self.assertIsNotNone(notification.read_at)

    def test_recipient_delete_removes_notifications(self):
        Notification.objects.create(
            recipient=self.recipient,
            title='Temporary notice',
            message='This notification will be deleted with the recipient.',
        )

        self.ticket.delete()
        self.recipient.delete()

        self.assertFalse(Notification.objects.exists())
