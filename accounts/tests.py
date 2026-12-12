from datetime import timedelta
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import EmailConfirmationCode, KYCProfile, SupportMessage, User
from accounts.security import get_totp_code
from plans.management.commands.seed_plans import ensure_default_plans


class SecurityAndSupportTests(TestCase):
    def setUp(self):
        ensure_default_plans()
        self.client = Client()
        self.img = SimpleUploadedFile('passport.jpg', b'fake-jpeg-bytes', content_type='image/jpeg')

    def test_signup_requires_complete_fields_and_email_confirmation(self):
        resp = self.client.post(reverse('accounts:signup'), {'full_name': 'Jane Doe', 'email': 'jane@example.com'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Please complete all fields')

        resp = self.client.post(
            reverse('accounts:signup'),
            {
                'full_name': 'Jane Doe',
                'email': 'jane@example.com',
                'phone_number': '08012345678',
                'bank_name': 'GTBank',
                'account_number': '0123456789',
                'password': 'strongpassword123',
                'transaction_pin': '4321',
                'passport_photo': SimpleUploadedFile('pass.jpg', b'jpegdata', content_type='image/jpeg'),
            },
        )
        self.assertRedirects(resp, reverse('accounts:confirm_email'))
        user = User.objects.get(email='jane@example.com')
        self.assertFalse(user.email_verified)
        self.assertTrue(user.check_transaction_pin('4321'))

        code_obj = EmailConfirmationCode.objects.get(user=user, purpose=EmailConfirmationCode.PURPOSE_SIGNUP, is_used=False)
        confirm_resp = self.client.post(reverse('accounts:confirm_email'), {'action': 'verify', 'code': code_obj.code})
        self.assertRedirects(confirm_resp, reverse('investments:dashboard'))
        user.refresh_from_db()
        self.assertTrue(user.email_verified)

    def test_name_and_passport_locked_after_registration_and_detail_change_needs_email_confirm(self):
        user = User.objects.create_user(
            username='locked@example.com',
            email='locked@example.com',
            password='strongpassword123',
            full_name='Original Name',
            phone_number='08011112222',
            bank_name='GTBank',
            account_number='0123456789',
            passport_photo=SimpleUploadedFile('orig.jpg', b'origbytes', content_type='image/jpeg'),
        )
        self.client.force_login(user)

        resp = self.client.post(reverse('accounts:profile'), {'full_name': 'Hacked Name'}, follow=True)
        user.refresh_from_db()
        self.assertEqual(user.full_name, 'Original Name')
        self.assertContains(resp, 'locked after registration')

        # Detail change creates email confirmation code before applying
        self.client.post(
            reverse('accounts:profile'),
            {
                'action': 'request_detail_change',
                'bank_name': 'Zenith Bank',
                'account_number': '9876543210',
                'phone_number': '08099998888',
                'email': 'locked@example.com',
            },
        )
        user.refresh_from_db()
        self.assertEqual(user.bank_name, 'GTBank')

        code_obj = EmailConfirmationCode.objects.get(user=user, purpose=EmailConfirmationCode.PURPOSE_DETAIL_CHANGE, is_used=False)
        self.client.post(reverse('accounts:profile'), {'action': 'confirm_detail_change', 'code': code_obj.code})
        user.refresh_from_db()
        self.assertEqual(user.bank_name, 'Zenith Bank')
        self.assertEqual(user.account_number, '9876543210')

    def test_password_change_locks_transactions_for_4_hours(self):
        user = User.objects.create_user(
            username='pwlock@example.com',
            email='pwlock@example.com',
            password='oldpassword123',
            full_name='Lock Tester',
            bank_name='GTBank',
            account_number='0123456789',
        )
        user.set_transaction_pin('1234')
        user.save()
        self.client.force_login(user)

        self.client.post(
            reverse('accounts:profile'),
            {
                'action': 'change_password',
                'current_password': 'oldpassword123',
                'new_password': 'newpassword456',
                'confirm_password': 'newpassword456',
            },
        )
        user.refresh_from_db()
        self.assertTrue(user.is_transaction_locked)

        resp = self.client.post(
            reverse('investments:fund'),
            {
                'plan_slug': 'regular',
                'title': 'Blocked Topup',
                'amount': '5000',
                'currency': 'NGN',
                'funding_source': 'deposit',
                'transaction_pin': '1234',
            },
            follow=True,
        )
        self.assertContains(resp, '4 hours')

        # After 4 hours elapse, transactions are unlocked
        user.password_changed_at = timezone.now() - timedelta(hours=4, minutes=1)
        user.save(update_fields=['password_changed_at'])
        self.assertFalse(user.is_transaction_locked)

    def test_kyc_blocks_incomplete_submission(self):
        user = User.objects.create_user(
            username='kyc@example.com',
            email='kyc@example.com',
            password='strongpassword123',
            full_name='KYC Tester',
        )
        self.client.force_login(user)
        resp = self.client.post(reverse('accounts:kyc'), {'id_type': KYCProfile.ID_NIN, 'id_number': ''})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'complete all required KYC fields')
        user.refresh_from_db()
        self.assertEqual(user.kyc_status, User.KYC_PENDING)

    def test_two_factor_login_and_support_chatbot_visible_to_admin(self):
        user = User.objects.create_user(
            username='chat@example.com',
            email='chat@example.com',
            password='strongpassword123',
            full_name='Chat User',
            two_factor_enabled=True,
            two_factor_method=User.TWO_FA_TOTP,
            totp_secret='JBSWY3DPEHPK3PXP',
        )
        admin = User.objects.create_user(
            username='admin@example.com',
            email='admin@example.com',
            password='adminpassword123',
            full_name='Admin Staff',
            role=User.ROLE_ADMIN,
            is_staff=True,
        )

        # Login redirects to 2FA
        login_resp = self.client.post(reverse('accounts:login'), {'identifier': 'chat@example.com', 'password': 'strongpassword123'})
        self.assertRedirects(login_resp, reverse('accounts:verify_2fa'))

        totp = get_totp_code('JBSWY3DPEHPK3PXP')
        verify_resp = self.client.post(reverse('accounts:verify_2fa'), {'action': 'verify', 'code': totp})
        self.assertRedirects(verify_resp, reverse('investments:dashboard'))

        # User sends chatbot inquiry
        chat_resp = self.client.post(reverse('accounts:support_chat'), {'message': 'What is the minimum investment?'})
        self.assertRedirects(chat_resp, reverse('accounts:profile'))
        msgs = SupportMessage.objects.filter(user=user)
        self.assertEqual(msgs.count(), 2)
        self.assertIn('5,000', msgs.last().message)

        # Admin sees chat and replies
        self.client.force_login(admin)
        admin_resp = self.client.get(reverse('payouts:manage') + f'?queue=chats&chat_user={user.pk}')
        self.assertContains(admin_resp, 'What is the minimum investment?')
        self.assertContains(admin_resp, 'Dethri Technology 2026')

        self.client.post(
            reverse('payouts:manage'),
            {'action': 'reply_support_chat', 'target_id': user.pk, 'reply_message': 'Happy to help!'},
        )
        self.assertTrue(SupportMessage.objects.filter(user=user, sender_type=SupportMessage.SENDER_ADMIN, message='Happy to help!').exists())
