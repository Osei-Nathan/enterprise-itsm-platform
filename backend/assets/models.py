from django.conf import settings
from django.db import models


class AssetCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'asset categories'
        ordering = ('name',)

    def __str__(self):
        return self.name


class AssetType(models.TextChoices):
    LAPTOP = 'LAPTOP', 'Laptop'
    DESKTOP = 'DESKTOP', 'Desktop'
    SERVER = 'SERVER', 'Server'
    PHONE = 'PHONE', 'Phone'
    PRINTER = 'PRINTER', 'Printer'
    MONITOR = 'MONITOR', 'Monitor'
    SOFTWARE = 'SOFTWARE', 'Software'
    NETWORK = 'NETWORK', 'Network Device'
    OTHER = 'OTHER', 'Other'


class AssetStatus(models.TextChoices):
    AVAILABLE = 'AVAILABLE', 'Available'
    ASSIGNED = 'ASSIGNED', 'Assigned'
    IN_REPAIR = 'IN_REPAIR', 'In Repair'
    RETIRED = 'RETIRED', 'Retired'
    LOST = 'LOST', 'Lost'


class Asset(models.Model):
    asset_tag = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    category = models.ForeignKey(
        AssetCategory,
        on_delete=models.PROTECT,
        related_name='assets',
    )
    asset_type = models.CharField(
        max_length=20,
        choices=AssetType.choices,
        default=AssetType.OTHER,
    )
    status = models.CharField(
        max_length=20,
        choices=AssetStatus.choices,
        default=AssetStatus.AVAILABLE,
    )
    manufacturer = models.CharField(max_length=100, blank=True)
    model_name = models.CharField(max_length=150, blank=True)
    serial_number = models.CharField(max_length=100, blank=True, null=True, unique=True)
    purchase_date = models.DateField(null=True, blank=True)
    warranty_expiry = models.DateField(null=True, blank=True)
    purchase_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    department = models.ForeignKey(
        'accounts.Department',
        on_delete=models.SET_NULL,
        related_name='assets',
        null=True,
        blank=True,
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='assigned_assets',
        null=True,
        blank=True,
    )
    location = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('asset_tag',)

    def __str__(self):
        return f'{self.asset_tag} - {self.name}'


class AssetAssignment(models.Model):
    asset = models.ForeignKey(
        Asset,
        on_delete=models.CASCADE,
        related_name='assignments',
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='asset_assignments',
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='created_asset_assignments',
        null=True,
        blank=True,
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ('-assigned_at',)
        constraints = (
            models.UniqueConstraint(
                fields=('asset',),
                condition=models.Q(returned_at__isnull=True),
                name='unique_active_asset_assignment',
            ),
        )

    def __str__(self):
        return f'{self.asset.asset_tag} → {self.assigned_to}'
