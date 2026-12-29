from decimal import Decimal

from django.conf import settings
from django.db import models


ASSET_USD_PRICES = {
    'USDT': Decimal('1.00'),
    'BTC': Decimal('96500.00'),
    'ETH': Decimal('3450.00'),
    'SOL': Decimal('195.00'),
}

NGN_PER_USD = Decimal('1620.00')


class CryptoWallet(models.Model):
    ASSET_USDT = 'USDT'
    ASSET_BTC = 'BTC'
    ASSET_ETH = 'ETH'
    ASSET_SOL = 'SOL'

    ASSET_CHOICES = [
        (ASSET_USDT, 'Tether (USDT)'),
        (ASSET_BTC, 'Bitcoin (BTC)'),
        (ASSET_ETH, 'Ethereum (ETH)'),
        (ASSET_SOL, 'Solana (SOL)'),
    ]

    NETWORK_TRC20 = 'TRC20'
    NETWORK_BITCOIN = 'Bitcoin'
    NETWORK_ETHEREUM = 'Ethereum'
    NETWORK_SOLANA = 'Solana'
<<<<<<< HEAD
    NETWORK_TON = 'TON'
=======
>>>>>>> ea32552 (MAIN)

    NETWORK_CHOICES = [
        (NETWORK_TRC20, 'TRON (TRC20)'),
        (NETWORK_BITCOIN, 'Bitcoin Network'),
        (NETWORK_ETHEREUM, 'Ethereum (ERC20)'),
        (NETWORK_SOLANA, 'Solana Network'),
<<<<<<< HEAD
        (NETWORK_TON, 'TON Network'),
=======
>>>>>>> ea32552 (MAIN)
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='crypto_wallets',
    )
    asset = models.CharField(max_length=12, choices=ASSET_CHOICES)
    network = models.CharField(max_length=24, choices=NETWORK_CHOICES)
<<<<<<< HEAD
    address = models.CharField(max_length=128)
=======
    address = models.CharField(max_length=128, unique=True)
>>>>>>> ea32552 (MAIN)
    balance = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'asset', 'network')
        ordering = ['-is_primary', 'asset']

    @property
    def usd_price(self):
        return ASSET_USD_PRICES.get(self.asset, Decimal('1.00'))

    @property
    def usd_balance(self):
        return (self.balance * self.usd_price).quantize(Decimal('0.01'))

    @property
    def ngn_balance(self):
        return (self.usd_balance * NGN_PER_USD).quantize(Decimal('0.01'))

    @property
    def short_address(self):
        if len(self.address) <= 14:
            return self.address
        return f'{self.address[:8]}...{self.address[-6:]}'

    def __str__(self):
        return f'{self.user.reg_no} {self.asset} ({self.network}): {self.short_address}'


class CryptoTransaction(models.Model):
    DIRECTION_SEND = 'send'
    DIRECTION_RECEIVE = 'receive'
    DIRECTION_CHOICES = [
        (DIRECTION_SEND, 'Send'),
        (DIRECTION_RECEIVE, 'Receive'),
    ]

    STATUS_PROCESSING = 'processing'
    STATUS_COMPLETE = 'complete'
    STATUS_FAILED = 'failed'
    STATUS_CHOICES = [
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_COMPLETE, 'Complete'),
        (STATUS_FAILED, 'Failed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='crypto_transactions',
    )
    wallet = models.ForeignKey(
        CryptoWallet,
        on_delete=models.CASCADE,
        related_name='transactions',
    )
    direction = models.CharField(max_length=12, choices=DIRECTION_CHOICES)
    asset = models.CharField(max_length=12)
    network = models.CharField(max_length=24)
    amount = models.DecimalField(max_digits=20, decimal_places=8)
    fee_amount = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
    usd_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    counterparty_address = models.CharField(max_length=128)
    tx_hash = models.CharField(max_length=128, unique=True)
    reference = models.CharField(max_length=64, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PROCESSING)
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def short_tx_hash(self):
        if len(self.tx_hash) <= 16:
            return self.tx_hash
        return f'{self.tx_hash[:10]}...{self.tx_hash[-6:]}'

    @property
    def short_counterparty(self):
        if len(self.counterparty_address) <= 14:
            return self.counterparty_address
        return f'{self.counterparty_address[:8]}...{self.counterparty_address[-6:]}'

    def __str__(self):
        return f'{self.user.reg_no} {self.direction.upper()} {self.amount} {self.asset} [{self.status}]'
