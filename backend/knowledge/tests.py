from django.db.models.deletion import ProtectedError
from django.test import TestCase

from accounts.models import Department, User, UserRole
from incidents.models import Incident
from problems.models import Problem
from tickets.models import Ticket

from .models import KnowledgeArticle, KnowledgeCategory, KnowledgeStatus


class KnowledgeModelTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='IT')
        self.author = User.objects.create_user(
            username='knowledge-author',
            password='local-test-password',
            role=UserRole.TECHNICIAN,
            department=self.department,
        )
        self.category = KnowledgeCategory.objects.create(name='Email')

    def test_article_defaults_and_identity(self):
        article = KnowledgeArticle.objects.create(
            title='Email Troubleshooting',
            slug='email-troubleshooting',
            content='Steps to troubleshoot email issues.',
            author=self.author,
            category=self.category,
        )

        self.assertEqual(article.status, KnowledgeStatus.DRAFT)
        self.assertEqual(article.view_count, 0)
        self.assertIsNone(article.published_at)
        self.assertEqual(str(article), 'Email Troubleshooting')

    def test_article_links_related_it_records(self):
        ticket = Ticket.objects.create(
            title='Email ticket',
            description='Email issue.',
            requester=self.author,
            department=self.department,
        )
        incident = Incident.objects.create(
            title='Email incident',
            description='Email outage.',
            reported_by=self.author,
            department=self.department,
            primary_ticket=ticket,
        )
        problem = Problem.objects.create(
            title='Email problem',
            description='Recurring email outage.',
            reported_by=self.author,
            department=self.department,
        )
        article = KnowledgeArticle.objects.create(
            title='Email recovery runbook',
            slug='email-recovery-runbook',
            content='Recovery procedure.',
            author=self.author,
            category=self.category,
            status=KnowledgeStatus.PUBLISHED,
        )
        article.related_tickets.add(ticket)
        article.related_incidents.add(incident)
        article.related_problems.add(problem)

        self.assertIn(ticket, article.related_tickets.all())
        self.assertIn(incident, article.related_incidents.all())
        self.assertIn(problem, article.related_problems.all())

    def test_author_cannot_be_deleted_while_article_exists(self):
        KnowledgeArticle.objects.create(
            title='Protected article',
            slug='protected-article',
            content='Protected content.',
            author=self.author,
        )

        with self.assertRaises(ProtectedError):
            self.author.delete()
