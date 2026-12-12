from decimal import Decimal
from django.db import models


class SavingsPlan(models.Model):
    SLUG_REGULAR = 'regular'
    SLUG_LOCKED = 'locked'
    SLUG_TARGET = 'target'
    SLUG_FIXED = 'fixed'
    SLUG_AJO = 'ajo'

    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)
    tagline = models.CharField(max_length=120)
    description = models.TextField()
    annual_rate = models.DecimalField(max_digits=5, decimal_places=2)
    rate_display = models.CharField(max_length=32)
    min_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('5000.00'))
    default_days = models.PositiveIntegerField(default=90)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.name} ({self.rate_display})'
