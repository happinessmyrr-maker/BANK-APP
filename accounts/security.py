"""Security helpers for email confirmation codes, TOTP 2FA, and transaction guards."""

import base64
import hashlib
import hmac
import os
import secrets
import struct
import time
from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse
from django.utils import timezone

from accounts.models import EmailConfirmationCode


def generate_totp_secret() -> str:
    return base64.b32encode(os.urandom(20)).decode('ascii').rstrip('=')


def _totp_for_counter(secret: str, counter: int) -> str:
    padded = secret.upper() + '=' * ((8 - len(secret) % 8) % 8)
    key = base64.b32decode(padded, casefold=True)
    msg = struct.pack('>Q', counter)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code_int = struct.unpack('>I', digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return f'{code_int % 1000000:06d}'


def get_totp_code(secret: str, for_time: int = None) -> str:
    ts = int(time.time()) if for_time is None else int(for_time)
    return _totp_for_counter(secret, ts // 30)


def verify_totp_code(secret: str, code: str) -> bool:
    clean = (code or '').strip()
    if not secret or not clean.isdigit() or len(clean) != 6:
        return False
    now_counter = int(time.time()) // 30
    for delta in (-1, 0, 1):
        if hmac.compare_digest(_totp_for_counter(secret, now_counter + delta), clean):
            return True
    return False


def create_email_code(user, purpose: str, payload: dict = None, ttl_minutes: int = 15) -> EmailConfirmationCode:
    EmailConfirmationCode.objects.filter(user=user, purpose=purpose, is_used=False).update(is_used=True)
    code = f'{secrets.randbelow(1000000):06d}'
    token = secrets.token_urlsafe(32)
    return EmailConfirmationCode.objects.create(
        user=user,
        purpose=purpose,
        code=code,
        token=token,
        payload=payload or {},
        expires_at=timezone.now() + timedelta(minutes=ttl_minutes),
    )


def send_confirmation_email(user, purpose: str, request=None, payload: dict = None, target_email: str = None):
    record = create_email_code(user, purpose, payload=payload)
    recipient = target_email or user.email
    site_url = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000').rstrip('/')

    if purpose == EmailConfirmationCode.PURPOSE_SIGNUP:
        subject = 'DeThri — Confirm Your Email Address'
        path = reverse('accounts:confirm_email_token', kwargs={'token': record.token})
        link = request.build_absolute_uri(path) if request else f'{site_url}{path}'
        body = (
            f'Hello {user.full_name or user.username},\n\n'
            f'Welcome to DeThri ({user.reg_no}).\n'
            f'Your email confirmation code is: {record.code}\n\n'
            f'Or click this confirmation link:\n{link}\n\n'
            f'This code expires in 15 minutes.\n\n'
            f'— Dethri Technology 2026'
        )
    elif purpose == EmailConfirmationCode.PURPOSE_DETAIL_CHANGE:
        subject = 'DeThri — Confirm Account Detail Change'
        body = (
            f'Hello {user.full_name or user.username},\n\n'
            f'We received a request to update your DeThri account details ({user.reg_no}).\n'
            f'Your confirmation code is: {record.code}\n\n'
            f'If you did not request this change, ignore this message.\n\n'
            f'— Dethri Technology 2026'
        )
<<<<<<< HEAD
    elif purpose == EmailConfirmationCode.PURPOSE_PASSWORD_RESET:
        subject = 'DeThri — Reset Your Password'
        path = reverse('accounts:password_reset_confirm', kwargs={'token': record.token})
        link = request.build_absolute_uri(path) if request else f'{site_url}{path}'
        body = (
            f'Hello {user.full_name or user.username},\n\n'
            f'We received a request to reset the password for your DeThri account ({user.reg_no}).\n'
            f'Use this one-time link within 15 minutes:\n{link}\n\n'
            f'If you did not request this reset, ignore this email. Your password will not change.\n\n'
            f'— Dethri Technology 2026'
        )
=======
>>>>>>> ea32552 (MAIN)
    else:
        subject = 'DeThri — Two-Factor Verification Code'
        body = (
            f'Hello {user.full_name or user.username},\n\n'
            f'Your DeThri 2FA login verification code is: {record.code}\n\n'
            f'This code expires in 15 minutes.\n\n'
            f'— Dethri Technology 2026'
        )

    send_mail(
        subject=subject,
        message=body,
        from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@dethri.tech'),
        recipient_list=[recipient],
        fail_silently=True,
    )
    return record


def send_password_change_alert(user):
    unlock_at = timezone.localtime(user.transaction_locked_until).strftime('%b %d, %Y %H:%M %Z')
    send_mail(
        subject='DeThri Security Alert — Password Changed',
        message=(
            f'Hello {user.full_name or user.username},\n\n'
            f'Your DeThri password for {user.reg_no} was just changed.\n'
            f'For your protection, all financial transactions are locked for 4 hours (until {unlock_at}).\n\n'
            f'— Dethri Technology 2026'
        ),
        from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@dethri.tech'),
        recipient_list=[user.email],
        fail_silently=True,
    )
