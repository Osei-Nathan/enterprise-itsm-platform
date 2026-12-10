from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone

from accounts.models import Department, User, UserRole
from incidents.models import Incident
from tickets.models import Ticket

from .models import Problem, ProblemPriority, ProblemStatus


class ProblemModelTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='IT')
        self.reporter = User.objects.create_user(
            username='problem-reporter',
            password='local-test-password',
            role=UserRole.EMPLOYEE,
            department=self.department,
        )
        self.owner = User.objects.create_user(
            username='problem-owner',
            password='local-test-password',
            role=UserRole.IT_MANAGER,
            department=self.department,
        )
        self.ticket = Ticket.objects.create(
            title='Recurring email failures',
            description='Several users report recurring email failures.',
            requester=self.reporter,
            department=self.department,
        )
        self.incident = Incident.objects.create(
            title='Email outage',
            description='Email service unavailable.',
            reported_by=self.reporter,
            department=self.department,
            primary_ticket=self.ticket,
        )

    def test_problem_defaults_and_identity(self):
        problem = Problem.objects.create(
            title='Email gateway root cause',
            description='Recurring email gateway failures.',
            reported_by=self.reporter,
        )

        self.assertTrue(problem.problem_number.startswith('PRB-'))
        self.assertEqual(problem.priority, ProblemPriority.MEDIUM)
        self.assertEqual(problem.status, ProblemStatus.LOGGED)
        self.assertEqual(str(problem), f'{problem.problem_number} - Email gateway root cause')

    def test_problem_links_incidents_tickets_and_owner(self):
        problem = Problem.objects.create(
            title='Email gateway root cause',
            description='Recurring email gateway failures.',
            priority=ProblemPriority.HIGH,
            status=ProblemStatus.INVESTIGATING,
            owner=self.owner,
            reported_by=self.reporter,
            department=self.department,
            root_cause='Pending vendor analysis.',
            root_cause_identified_at=timezone.now(),
        )
        problem.related_incidents.add(self.incident)
        problem.related_tickets.add(self.ticket)

        self.assertEqual(problem.owner, self.owner)
        self.assertIn(self.incident, problem.related_incidents.all())
        self.assertIn(self.ticket, problem.related_tickets.all())
        self.assertIsNotNone(problem.root_cause_identified_at)

    def test_reporter_cannot_be_deleted_while_problem_exists(self):
        Problem.objects.create(
            title='Protected problem',
            description='A problem linked to this reporter.',
            reported_by=self.reporter,
        )

        with self.assertRaises(ProtectedError):
            self.reporter.delete()
