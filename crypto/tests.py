from decimal import Decimal
from django.test import TestCase

from accounts.models import User
from crypto.models import CryptoTransaction, CryptoWallet
from crypto.services import (
    complete_crypto_transaction,
    ensure_user_wallets,
    initiate_crypto_send,
    record_crypto_receive,
)


class CryptoWalletAndTxTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1@example.com',
            email='user1@example.com',
            password='strongpassword123',
            full_name='User One',
        )
        self.user2 = User.objects.create_user(
            username='user2@example.com',
            email='user2@example.com',
            password='strongpassword123',
            full_name='User Two',
        )

    def test_unique_wallet_addresses_per_user(self):
        wallets1 = ensure_user_wallets(self.user1)
        wallets2 = ensure_user_wallets(self.user2)
        self.assertEqual(wallets1.count(), 4)
        self.assertEqual(wallets2.count(), 4)
        addrs1 = {w.address for w in wallets1}
        addrs2 = {w.address for w in wallets2}
        self.assertEqual(len(addrs1 & addrs2), 0)

    def test_crypto_receive_and_send_lifecycle(self):
        rcv_tx = record_crypto_receive(self.user1, 'USDT', Decimal('100.00'), sender_address='TSenderAddress')
        self.assertEqual(rcv_tx.status, CryptoTransaction.STATUS_PROCESSING)

        complete_crypto_transaction(rcv_tx.pk)
        usdt_wallet = CryptoWallet.objects.get(user=self.user1, asset='USDT')
        self.assertEqual(usdt_wallet.balance, Decimal('100.00'))

        snd_tx = initiate_crypto_send(self.user1, 'USDT', 'TRecipientAddress', Decimal('25.00'))
        self.assertEqual(snd_tx.status, CryptoTransaction.STATUS_PROCESSING)
        usdt_wallet.refresh_from_db()
        # 100 - (25 + 1 TRC20 fee) = 74
        self.assertEqual(usdt_wallet.balance, Decimal('74.00'))

        with self.assertRaisesMessage(ValueError, 'Insufficient balance'):
            initiate_crypto_send(self.user1, 'USDT', 'TRecipientAddress', Decimal('100.00'))
