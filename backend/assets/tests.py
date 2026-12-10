from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone

from accounts.models import Department, User, UserRole

from .models import (
    Asset,
    AssetAssignment,
    AssetCategory,
    AssetStatus,
    AssetType,
)


class AssetModelTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='IT')
        self.owner = User.objects.create_user(
            username='asset-owner',
            password='local-test-password',
            role=UserRole.EMPLOYEE,
            department=self.department,
        )
        self.category = AssetCategory.objects.create(name='Computers')

    def test_asset_defaults_and_identity(self):
        asset = Asset.objects.create(
            asset_tag='LAP-0001',
            name='Developer Laptop',
            category=self.category,
            asset_type=AssetType.LAPTOP,
        )

        self.assertEqual(asset.status, AssetStatus.AVAILABLE)
        self.assertEqual(asset.asset_type, AssetType.LAPTOP)
        self.assertEqual(str(asset), 'LAP-0001 - Developer Laptop')

    def test_asset_can_be_assigned_to_user_and_department(self):
        asset = Asset.objects.create(
            asset_tag='LAP-0002',
            name='Employee Laptop',
            category=self.category,
            asset_type=AssetType.LAPTOP,
            status=AssetStatus.ASSIGNED,
            department=self.department,
            assigned_to=self.owner,
        )

        self.assertEqual(asset.department, self.department)
        self.assertEqual(asset.assigned_to, self.owner)
        self.assertEqual(asset.status, AssetStatus.ASSIGNED)

    def test_asset_category_cannot_be_deleted_while_in_use(self):
        Asset.objects.create(
            asset_tag='LAP-0003',
            name='Protected Laptop',
            category=self.category,
            asset_type=AssetType.LAPTOP,
        )

        with self.assertRaises(ProtectedError):
            self.category.delete()

    def test_asset_allows_only_one_active_assignment(self):
        asset = Asset.objects.create(
            asset_tag='LAP-0004',
            name='Assigned Laptop',
            category=self.category,
            asset_type=AssetType.LAPTOP,
        )
        AssetAssignment.objects.create(asset=asset, assigned_to=self.owner)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AssetAssignment.objects.create(asset=asset, assigned_to=self.owner)

    def test_asset_can_be_reassigned_after_return(self):
        asset = Asset.objects.create(
            asset_tag='LAP-0005',
            name='Reassigned Laptop',
            category=self.category,
            asset_type=AssetType.LAPTOP,
        )
        first = AssetAssignment.objects.create(asset=asset, assigned_to=self.owner)
        first.returned_at = timezone.now()
        first.save(update_fields=('returned_at',))

        second = AssetAssignment.objects.create(asset=asset, assigned_to=self.owner)

        self.assertIsNotNone(first.returned_at)
        self.assertIsNone(second.returned_at)
        self.assertEqual(asset.assignments.count(), 2)
