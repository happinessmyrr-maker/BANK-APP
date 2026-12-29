from decimal import Decimal
from django.test import TestCase

from accounts.models import User
from investments.models import InvestmentTransfer, UserInvestment
from investments.services import complete_investment_transfer, initiate_investment_transfer
from plans.management.commands.seed_plans import ensure_default_plans
from plans.models import SavingsPlan


class InvestmentTransferStatusTests(TestCase):
    def setUp(self):
        ensure_default_plans()
        self.plan = SavingsPlan.objects.get(slug='regular')
        self.user = User.objects.create_user(
            username='saver@example.com',
            email='saver@example.com',
            password='strongpassword123',
            full_name='Ada Obi',
        )

    def test_account_transfer_uses_processing_and_complete_statuses(self):
        inv, transfer = initiate_investment_transfer(
            self.user,
            plan=self.plan,
            title='Emergency Fund',
            amount=Decimal('50000.00'),
            duration_days=90,
        )
        self.assertEqual(transfer.status, InvestmentTransfer.STATUS_PROCESSING)
        self.assertEqual(transfer.get_status_display(), 'Processing')
<<<<<<< HEAD
        self.assertEqual(transfer.destination_account, '')
=======
>>>>>>> ea32552 (MAIN)
        self.assertEqual(inv.status, UserInvestment.STATUS_PROCESSING)
        self.assertEqual(inv.principal, Decimal('0.00'))

        complete_investment_transfer(transfer.pk)
        transfer.refresh_from_db()
        inv.refresh_from_db()

        self.assertEqual(transfer.status, InvestmentTransfer.STATUS_COMPLETE)
        self.assertEqual(transfer.get_status_display(), 'Complete')
        self.assertEqual(inv.status, UserInvestment.STATUS_ACTIVE)
        self.assertEqual(inv.principal, Decimal('50000.00'))

    def test_minimum_investment_5000_and_insufficient_balance_and_nav_separation(self):
        from django.test import Client
        from django.urls import reverse
        from investments.services import initiate_withdrawal_transfer

        with self.assertRaisesMessage(ValueError, '5,000.00'):
            initiate_investment_transfer(
                self.user,
                plan=self.plan,
                title='Too Small',
                amount=Decimal('4999.00'),
            )

        with self.assertRaisesMessage(ValueError, 'Insufficient balance'):
            initiate_withdrawal_transfer(self.user, Decimal('10000.00'))

        self.user.set_transaction_pin('1234')
        self.user.save()
        client = Client()
        client.force_login(self.user)

        dash_resp = client.get(reverse('investments:dashboard'))
        self.assertContains(dash_resp, 'Dethri Technology 2026')
        self.assertContains(dash_resp, 'toggleDarkMode')
<<<<<<< HEAD
        body = dash_resp.content.decode('utf-8')
        self.assertNotIn('href="/crypto/"', body)
        self.assertIn('href="/plans/"', body)

        crypto_resp = client.get(reverse('crypto:wallet'))
        self.assertRedirects(crypto_resp, reverse('investments:dashboard'))
=======
        # Crypto page link appears before Plans link in bottom nav
        body = dash_resp.content.decode('utf-8')
        self.assertLess(body.index('href="/crypto/"'), body.index('href="/plans/"'))

        crypto_resp = client.get(reverse('crypto:wallet'))
        self.assertEqual(crypto_resp.status_code, 200)
        self.assertContains(crypto_resp, 'toggleAddressVisibility')
        self.assertContains(crypto_resp, 'Dethri Technology 2026')
>>>>>>> ea32552 (MAIN)
