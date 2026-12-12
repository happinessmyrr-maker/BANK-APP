from decimal import Decimal
from django.conf import settings
from django.db import models


class LedgerEntry(models.Model):
    TYPE_INVESTMENT_DEPOSIT = 'investment_deposit'
    TYPE_INTEREST = 'interest'
    TYPE_WITHDRAWAL = 'withdrawal'
    TYPE_CRYPTO_SEND = 'crypto_send'
    TYPE_CRYPTO_RECEIVE = 'crypto_receive'

    TYPE_CHOICES = [
        (TYPE_INVESTMENT_DEPOSIT, 'Investment Transfer Deposit'),
        (TYPE_INTEREST, 'Daily Interest'),
        (TYPE_WITHDRAWAL, 'Withdrawal'),
        (TYPE_CRYPTO_SEND, 'Crypto Send'),
        (TYPE_CRYPTO_RECEIVE, 'Crypto Receive'),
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
        related_name='ledger_entries',
    )
    reference = models.CharField(max_length=64, unique=True)
    entry_type = models.CharField(max_length=32, choices=TYPE_CHOICES)
    currency = models.CharField(max_length=12, default='NGN')
    amount = models.DecimalField(max_digits=20, decimal_places=8)
    ngn_equivalent = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PROCESSING)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Ledger entries'

    @property
    def category(self):
        if self.entry_type in {self.TYPE_CRYPTO_SEND, self.TYPE_CRYPTO_RECEIVE}:
            return 'crypto'
        return 'investment'

    def __str__(self):
        return f'{self.reference} | {self.user.reg_no} | {self.entry_type} | {self.status}'
