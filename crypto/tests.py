from decimal import Decimal
import unittest

from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import User
from crypto.models import CryptoTransaction, CryptoWallet
from crypto.services import (
    complete_crypto_transaction,
    ensure_user_wallets,
    initiate_crypto_send,
    record_crypto_receive,
)


class CryptoWalletAndTxTests(TestCase):
    @unittest.skip('Crypto investment accounts are disabled.')
    def test_wallet_deposit_addresses_are_shared_across_crypto_accounts(self):
        self.user1 = User.objects.create_user(
            username='user1@example.com',
            email='user1@example.com',
            password='strongpassword123',
            full_name='User One',
            investment_type=User.INVESTMENT_CRYPTO,
        )
        self.user2 = User.objects.create_user(
            username='user2@example.com',
            email='user2@example.com',
            password='strongpassword123',
            full_name='User Two',
            investment_type=User.INVESTMENT_CRYPTO,
        )
        wallets1 = ensure_user_wallets(self.user1)
        wallets2 = ensure_user_wallets(self.user2)
        self.assertEqual(wallets1.count(), 2)
        self.assertEqual(wallets2.count(), 2)
        addrs1 = {w.address for w in wallets1}
        addrs2 = {w.address for w in wallets2}
        self.assertEqual(addrs1, addrs2)
        self.assertEqual(
            addrs1,
            {
                'bc1qt8rzs2p0jyk63wqc4wx76e6k4kxpp3gqvf5wh6',
                'UQAsTXzOq3LnLLw1o0WRQ-xUdzDu0QiM5uC9sjx_ggDib-ZB',
            },
        )

    def test_naira_accounts_do_not_receive_crypto_wallets(self):
        naira_user = User.objects.create_user(
            username='naira@example.com',
            email='naira@example.com',
            password='strongpassword123',
            full_name='Naira User',
        )

        self.assertEqual(ensure_user_wallets(naira_user).count(), 0)
        self.assertFalse(naira_user.crypto_wallets.exists())

    @unittest.skip('Crypto investment accounts are disabled.')
    def test_account_type_controls_wallet_and_dashboard_visibility(self):
        self.user1 = User.objects.create_user(
            username='user1@example.com',
            email='user1@example.com',
            password='strongpassword123',
            full_name='User One',
            investment_type=User.INVESTMENT_CRYPTO,
        )
        client = Client()
        client.force_login(self.user1)

        wallet_response = client.get(reverse('crypto:wallet'))
        self.assertEqual(wallet_response.status_code, 200)
        self.assertContains(wallet_response, 'bc1qt8rzs2p0jyk63wqc4wx76e6k4kxpp3gqvf5wh6')
        self.assertContains(wallet_response, 'UQAsTXzOq3LnLLw1o0WRQ-xUdzDu0QiM5uC9sjx_ggDib-ZB')

        self.assertRedirects(
            client.get(reverse('investments:dashboard')),
            reverse('crypto:wallet'),
        )

    @unittest.skip('Crypto investment accounts are disabled.')
    def test_crypto_receive_and_send_lifecycle(self):
        self.user1 = User.objects.create_user(
            username='user1@example.com',
            email='user1@example.com',
            password='strongpassword123',
            full_name='User One',
            investment_type=User.INVESTMENT_CRYPTO,
        )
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
