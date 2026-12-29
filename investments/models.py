from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from plans.models import SavingsPlan


class UserInvestment(models.Model):
    STATUS_PROCESSING = 'processing'
    STATUS_ACTIVE = 'active'
    STATUS_MATURED = 'matured'
    STATUS_COMPLETED = 'completed'

    STATUS_CHOICES = [
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_ACTIVE, 'Active'),
        (STATUS_MATURED, 'Matured'),
        (STATUS_COMPLETED, 'Completed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='investments',
    )
    plan = models.ForeignKey(
        SavingsPlan,
        on_delete=models.PROTECT,
        related_name='user_investments',
    )
    title = models.CharField(max_length=120)
    principal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    target_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    rate_snapshot = models.DecimalField(max_digits=5, decimal_places=2)
    duration_days = models.PositiveIntegerField(default=90)
    accrued_interest = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PROCESSING)
    start_date = models.DateField(default=timezone.localdate)
    maturity_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.maturity_date:
            self.maturity_date = self.start_date + timedelta(days=self.duration_days)
        super().save(*args, **kwargs)

    @property
    def daily_interest(self):
        return (self.principal * (self.rate_snapshot / Decimal('100')) / Decimal('365')).quantize(
            Decimal('0.01')
        )

    @property
    def total_balance(self):
        return (self.principal + self.accrued_interest).quantize(Decimal('0.01'))

    @property
    def progress_percent(self):
        if self.target_amount and self.target_amount > 0:
            pct = int((self.principal / self.target_amount) * 100)
            return min(max(pct, 0), 100)
        if self.duration_days > 0:
            elapsed = (timezone.localdate() - self.start_date).days
            pct = int((max(elapsed, 0) / self.duration_days) * 100)
            return min(max(pct, 0), 100)
        return 0

    def __str__(self):
        return f'{self.user.reg_no} - {self.title} (₦{self.principal})'


class InvestmentTransfer(models.Model):
    """Tracks transfers to/from the DeThri investment account with Processing & Complete statuses."""

    TYPE_DEPOSIT = 'deposit'
    TYPE_WITHDRAWAL = 'withdrawal'
    TYPE_CHOICES = [
        (TYPE_DEPOSIT, 'Transfer to Investment Account'),
        (TYPE_WITHDRAWAL, 'Withdrawal to Bank Account'),
    ]

    STATUS_PROCESSING = 'processing'
    STATUS_COMPLETE = 'complete'
    STATUS_CHOICES = [
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_COMPLETE, 'Complete'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='investment_transfers',
    )
    investment = models.ForeignKey(
        UserInvestment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transfers',
    )
    transfer_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_DEPOSIT)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    narration = models.CharField(max_length=64)
    destination_account = models.CharField(max_length=160)
    reference = models.CharField(max_length=64, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PROCESSING)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def is_processing(self):
        return self.status == self.STATUS_PROCESSING

    @property
    def is_complete(self):
        return self.status == self.STATUS_COMPLETE

    def __str__(self):
        return f'{self.reference} | {self.user.reg_no} | ₦{self.amount} | {self.get_status_display()}'
<<<<<<< HEAD


class CompanyBankAccount(models.Model):
    bank_name = models.CharField(max_length=120, blank=True)
    account_name = models.CharField(max_length=150, default='DeThri Technologies Ltd')
    account_number = models.CharField(max_length=20, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Company Bank Account'
        verbose_name_plural = 'Company Bank Account'

    @classmethod
    def get_active(cls):
        import os
        obj = cls.objects.first()
        if obj is None:
            obj = cls.objects.create(
                bank_name=os.environ.get('CORPORATE_BANK_NAME', ''),
                account_name=os.environ.get('CORPORATE_ACCOUNT_NAME', 'DeThri Technologies Ltd'),
                account_number=os.environ.get('CORPORATE_ACCOUNT_NUMBER', ''),
            )
        return obj

    def __str__(self):
        return f'{self.bank_name} - {self.account_number} ({self.account_name})'
=======
>>>>>>> ea32552 (MAIN)
