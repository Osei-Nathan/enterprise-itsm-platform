from django.test import TestCase
from rest_framework.test import APITestCase

from accounts.models import Department, User, UserRole


class DashboardMetricsTests(APITestCase):
    def setUp(self):
        self.department = Department.objects.create(name='Operations')
        self.employee = User.objects.create_user(
            username='dashboard-employee',
            password='local-test-password',
            role=UserRole.EMPLOYEE,
            department=self.department,
        )
        self.manager = User.objects.create_user(
            username='dashboard-manager',
            password='local-test-password',
            role=UserRole.IT_MANAGER,
            department=self.department,
        )
        self.admin = User.objects.create_user(
            username='dashboard-admin',
            password='local-test-password',
            role=UserRole.ADMIN,
            department=self.department,
        )

    def test_employee_cannot_access_dashboard_metrics(self):
        self.client.force_authenticate(user=self.employee)

        response = self.client.get('/api/dashboard/metrics/')

        self.assertEqual(response.status_code, 403)

    def test_manager_can_access_dashboard_metrics(self):
        self.client.force_authenticate(user=self.manager)

        response = self.client.get('/api/dashboard/metrics/')

        self.assertEqual(response.status_code, 200)
        self.assertIn('tickets', response.data)
        self.assertIn('assets', response.data)
        self.assertIn('incidents', response.data)
        self.assertIn('problems', response.data)
        self.assertIn('changes', response.data)
        self.assertIn('users', response.data)
        self.assertIn('notifications', response.data)

    def test_admin_can_access_dashboard_metrics(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get('/api/dashboard/metrics/')

        self.assertEqual(response.status_code, 200)
