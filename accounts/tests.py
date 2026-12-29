import json
import unittest
from datetime import timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch

from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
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
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Create Account')

        resp = self.client.post(
            reverse('accounts:signup'),
            {
                'full_name': 'Jane Doe',
                'email': 'jane@example.com',
                'phone_number': '08012345678',
                'investment_type': User.INVESTMENT_NAIRA,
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

    @unittest.skip('Crypto investment type removed; app is Naira-only')
    def test_crypto_signup_does_not_require_bank_and_provisions_shared_addresses(self):
        response = self.client.post(
            reverse('accounts:signup'),
            {
                'full_name': 'Crypto Customer',
                'email': 'crypto@example.com',
                'phone_number': '08012345678',
                'investment_type': User.INVESTMENT_CRYPTO,
                'password': 'strongpassword123',
                'transaction_pin': '4321',
                'passport_photo': SimpleUploadedFile('pass.jpg', b'jpegdata', content_type='image/jpeg'),
            },
        )

        self.assertRedirects(response, reverse('accounts:confirm_email'))
        user = User.objects.get(email='crypto@example.com')
        self.assertEqual(user.investment_type, User.INVESTMENT_CRYPTO)
        self.assertEqual(user.crypto_wallets.count(), 2)
        self.assertEqual(user.bank_name, '')
        self.assertEqual(user.account_number, '')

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

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_password_reset_email_changes_password_and_locks_withdrawals(self):
        self.assertContains(self.client.get(reverse('accounts:login')), 'Forgot password?')
        user = User.objects.create_user(
            username='reset@example.com',
            email='reset@example.com',
            password='oldpassword123',
            full_name='Reset User',
            bank_name='GTBank',
            account_number='0123456789',
        )
        user.set_transaction_pin('1234')
        user.save()

        request_response = self.client.post(
            reverse('accounts:password_reset_request'),
            {'email': user.email},
        )
        self.assertEqual(request_response.status_code, 200)
        self.assertContains(request_response, 'If an active account uses that email')
        self.assertEqual(len(mail.outbox), 1)

        reset_record = EmailConfirmationCode.objects.get(
            user=user,
            purpose=EmailConfirmationCode.PURPOSE_PASSWORD_RESET,
            is_used=False,
        )
        self.assertIn(reset_record.token, mail.outbox[0].body)

        unknown_response = self.client.post(
            reverse('accounts:password_reset_request'),
            {'email': 'unknown@example.com'},
        )
        self.assertContains(unknown_response, 'If an active account uses that email')
        self.assertEqual(len(mail.outbox), 1)

        new_password = 'Fjord!Kestrel-9248-Paper'
        reset_response = self.client.post(
            reverse('accounts:password_reset_confirm', kwargs={'token': reset_record.token}),
            {'new_password': new_password, 'confirm_password': new_password},
        )
        self.assertRedirects(reset_response, reverse('accounts:login'))

        user.refresh_from_db()
        reset_record.refresh_from_db()
        self.assertTrue(user.check_password(new_password))
        self.assertFalse(user.check_password('oldpassword123'))
        self.assertTrue(user.is_transaction_locked)
        self.assertTrue(reset_record.is_used)

        self.client.force_login(user)
        withdrawal_response = self.client.post(
            reverse('investments:withdraw'),
            {'amount': '1000', 'transaction_pin': '1234'},
            follow=True,
        )
        self.assertContains(withdrawal_response, '4 hours')
        self.assertFalse(user.investment_transfers.filter(transfer_type='withdrawal').exists())

        self.assertEqual(len(mail.outbox), 2)
        self.assertIn('all financial transactions are locked for 4 hours', mail.outbox[1].body)

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_expired_password_reset_link_is_rejected(self):
        user = User.objects.create_user(
            username='expiredreset@example.com',
            email='expiredreset@example.com',
            password='oldpassword123',
        )
        self.client.post(
            reverse('accounts:password_reset_request'),
            {'email': user.email},
        )
        reset_record = EmailConfirmationCode.objects.get(
            user=user,
            purpose=EmailConfirmationCode.PURPOSE_PASSWORD_RESET,
        )
        reset_record.expires_at = timezone.now() - timedelta(minutes=1)
        reset_record.save(update_fields=['expires_at'])

        response = self.client.get(
            reverse('accounts:password_reset_confirm', kwargs={'token': reset_record.token})
        )
        self.assertRedirects(response, reverse('accounts:password_reset_request'))
        user.refresh_from_db()
        self.assertTrue(user.check_password('oldpassword123'))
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

    def test_two_factor_login_and_live_support_chat_visible_to_admin(self):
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

        # A normal message goes directly to customer care without an automatic bot response.
        chat_resp = self.client.post(reverse('accounts:support_chat'), {'message': 'My transfer is still processing. Please help.'})
        self.assertRedirects(chat_resp, reverse('accounts:profile'))
        msgs = SupportMessage.objects.filter(user=user)
        self.assertEqual(msgs.count(), 1)
        self.assertEqual(msgs.first().sender_type, SupportMessage.SENDER_USER)

        # Admin sees chat and replies
        self.client.force_login(admin)
        admin_resp = self.client.get(reverse('payouts:manage') + f'?queue=chats&chat_user={user.pk}')
        self.assertContains(admin_resp, 'My transfer is still processing.')

        reply_response = self.client.post(
            reverse('accounts:support_chat'),
            data=json.dumps({'user_id': user.pk, 'message': 'Happy to help!'}),
            content_type='application/json',
        )
        self.assertEqual(reply_response.status_code, 200)
        self.assertTrue(reply_response.json()['ok'])
        self.assertTrue(SupportMessage.objects.filter(user=user, sender_type=SupportMessage.SENDER_ADMIN, message='Happy to help!').exists())

        # The customer receives the staff reply through the live updates endpoint.
        self.client.force_login(user)
        update_resp = self.client.get(
            reverse('accounts:support_chat_updates'),
            {'after': msgs.first().pk},
        )
        self.assertEqual(update_resp.status_code, 200)
        self.assertEqual(update_resp.json()['messages'][0]['message'], 'Happy to help!')

    def test_login_rejects_external_next_url(self):
        user = User.objects.create_user(
            username='redirect@example.com',
            email='redirect@example.com',
            password='strongpassword123',
        )
        response = self.client.post(
            reverse('accounts:login') + '?next=https://attacker.example/',
            {'identifier': user.email, 'password': 'strongpassword123'},
        )

        self.assertRedirects(response, reverse('investments:dashboard'))

    @override_settings(GOOGLE_CLIENT_ID='client-id', GOOGLE_CLIENT_SECRET='client-secret')
    def test_google_login_requires_verified_email(self):
        token_response = MagicMock()
        token_response.__enter__.return_value.read.return_value = b'{"access_token":"access-token"}'
        profile_response = MagicMock()
        profile_response.__enter__.return_value.read.return_value = (
            b'{"email":"unverified@example.com","email_verified":false}'
        )
        session = self.client.session
        session['google_oauth_state'] = 'state-token'
        session.save()

        with patch(
            'accounts.views.urllib.request.urlopen',
            side_effect=[token_response, profile_response],
        ):
            response = self.client.get(
                reverse('accounts:google_callback'),
                {'state': 'state-token', 'code': 'authorization-code'},
            )

        self.assertRedirects(response, reverse('accounts:login'))
        self.assertFalse(User.objects.filter(email='unverified@example.com').exists())

    def test_biometric_mode_cannot_unlock_without_server_verification(self):
        user = User.objects.create_user(
            username='lock@example.com',
            email='lock@example.com',
            password='strongpassword123',
            biometric_lock_enabled=True,
        )
        user.set_transaction_pin('1234')
        user.save(update_fields=['transaction_pin_hash'])
        self.client.force_login(user)

        response = self.client.post(
            reverse('accounts:biometric_unlock'),
            data=json.dumps({'mode': 'webauthn', 'credential_id': 'unverified'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.client.session.get('biometric_unlocked', False))

        pin_response = self.client.post(
            reverse('accounts:biometric_unlock'),
            data=json.dumps({'mode': 'pin', 'transaction_pin': '1234'}),
            content_type='application/json',
        )
        self.assertEqual(pin_response.status_code, 200)
        self.assertTrue(self.client.session['biometric_unlocked'])

    def test_security_state_rejects_string_boolean_values(self):
        user = User.objects.create_user(
            username='settings@example.com',
            email='settings@example.com',
            password='strongpassword123',
        )
        self.client.force_login(user)

        response = self.client.post(
            reverse('accounts:security_state'),
            data=json.dumps({'camera_permission_granted': 'false'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 400)
        user.refresh_from_db()
        self.assertFalse(user.camera_permission_granted)

    def test_live_support_polling_delivers_customer_messages_to_staff(self):
        user = User.objects.create_user(
            username='livechat@example.com',
            email='livechat@example.com',
            password='strongpassword123',
            full_name='Live Chat User',
        )
        admin = User.objects.create_user(
            username='liveadmin@example.com',
            email='liveadmin@example.com',
            password='adminpassword123',
            full_name='Live Admin',
            role=User.ROLE_ADMIN,
            is_staff=True,
        )
        earlier = SupportMessage.objects.create(
            user=user,
            sender_type=SupportMessage.SENDER_USER,
            message='Earlier message',
        )
        self.client.force_login(admin)
        self.client.get(reverse('payouts:manage') + f'?queue=chats&chat_user={user.pk}')

        latest = SupportMessage.objects.create(
            user=user,
            sender_type=SupportMessage.SENDER_USER,
            message='New live message',
        )
        response = self.client.get(
            reverse('accounts:support_chat_updates'),
            {'user_id': user.pk, 'after': earlier.pk},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['messages'][0]['message'], 'New live message')
        latest.refresh_from_db()
        self.assertTrue(latest.is_read_by_admin)

        forbidden = self.client.get(
            reverse('accounts:support_chat_updates'),
            {'user_id': admin.pk, 'after': 0},
        )
        self.assertEqual(forbidden.status_code, 400)

    def test_quick_faq_answers_are_opt_in(self):
        user = User.objects.create_user(
            username='faqchat@example.com',
            email='faqchat@example.com',
            password='strongpassword123',
            full_name='FAQ User',
        )
        self.client.force_login(user)
        response = self.client.post(
            reverse('accounts:support_chat'),
            data=json.dumps({'message': 'What is the minimum investment?', 'mode': 'faq'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['messages']), 2)
        self.assertEqual(response.json()['messages'][1]['sender_type'], SupportMessage.SENDER_BOT)
        self.assertIn('5,000', response.json()['messages'][1]['message'])

    def test_chat_polling_does_not_extend_user_inactivity_timeout(self):
        user = User.objects.create_user(
            username='polltimeout@example.com',
            email='polltimeout@example.com',
            password='strongpassword123',
        )
        self.client.force_login(user)
        session = self.client.session
        last_activity = timezone.now().timestamp()
        session['last_activity'] = last_activity
        session.save()

        response = self.client.get(reverse('accounts:support_chat_updates'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.session['last_activity'], last_activity)

    def test_login_rejects_external_next_url(self):
        user = User.objects.create_user(
            username='redirect@example.com',
            email='redirect@example.com',
            password='strongpassword123',
        )
        response = self.client.post(
            f"{reverse('accounts:login')}?next=https%3A%2F%2Fevil.example",
            {'identifier': user.email, 'password': 'strongpassword123'},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], reverse('investments:dashboard'))

    def test_signup_applies_configured_password_validators(self):
        response = self.client.post(
            reverse('accounts:signup'),
            {
                'full_name': 'Weak Password User',
                'email': 'weak-password@example.com',
                'phone_number': '08012345678',
                'bank_name': 'GTBank',
                'account_number': '0123456789',
                'password': 'password',
                'transaction_pin': '4321',
                'passport_photo': SimpleUploadedFile(
                    'pass.jpg',
                    b'jpegdata',
                    content_type='image/jpeg',
                ),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'too common')
        self.assertFalse(User.objects.filter(email='weak-password@example.com').exists())

    def test_security_state_rejects_non_boolean_preferences(self):
        user = User.objects.create_user(
            username='security@example.com',
            email='security@example.com',
            password='strongpassword123',
        )
        self.client.force_login(user)
        response = self.client.post(
            reverse('accounts:security_state'),
            data=json.dumps({'biometric_lock_enabled': 'false'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)
        user.refresh_from_db()
        self.assertFalse(user.biometric_lock_enabled)

    def test_biometric_unlock_rejects_unverified_webauthn(self):
        user = User.objects.create_user(
            username='biometric@example.com',
            email='biometric@example.com',
            password='strongpassword123',
        )
        self.client.force_login(user)
        response = self.client.post(
            reverse('accounts:biometric_unlock'),
            data=json.dumps({'mode': 'webauthn', 'credential_id': 'arbitrary-value'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.client.session.get('biometric_unlocked', False))

    @override_settings(GOOGLE_CLIENT_ID='test-client', GOOGLE_CLIENT_SECRET='')
    def test_google_login_requires_client_secret(self):
        response = self.client.get(reverse('accounts:google_login'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], reverse('accounts:login'))

    @override_settings(GOOGLE_CLIENT_ID='test-client', GOOGLE_CLIENT_SECRET='test-secret')
    def test_google_login_rejects_unverified_email(self):
        session = self.client.session
        session['google_oauth_state'] = 'expected-state'
        session.save()

        token_response = MagicMock()
        token_response.__enter__.return_value.read.return_value = json.dumps(
            {'access_token': 'test-token'}
        ).encode()
        profile_response = MagicMock()
        profile_response.__enter__.return_value.read.return_value = json.dumps(
            {'email': 'unverified@example.com', 'email_verified': False}
        ).encode()

        with patch(
            'accounts.views.urllib.request.urlopen',
            side_effect=[token_response, profile_response],
        ):
            response = self.client.get(
                reverse('accounts:google_callback'),
                {'state': 'expected-state', 'code': 'test-code'},
            )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(User.objects.filter(email='unverified@example.com').exists())
