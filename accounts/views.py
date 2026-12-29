import json
import logging
import secrets
from http.client import HTTPException
import urllib.error
import urllib.parse
import urllib.request
from urllib.error import URLError
from typing import cast
from typing import cast
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, password_validation
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import FileResponse, Http404, HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from accounts.chatbot import generate_bot_reply
from accounts.models import EmailConfirmationCode, KYCProfile, SupportMessage, User
from accounts.security import (
    generate_totp_secret,
    send_confirmation_email,
    send_password_change_alert,
    verify_totp_code,
)

logger = logging.getLogger(__name__)

def _safe_next_url(request, next_url: str | None) -> str | None:
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url

    return None

def _password_validation_error(password, user=None):
    try:
        password_validation.validate_password(password, user)
    except ValidationError as exc:
        return ' '.join(exc.messages)
    return None


def _authenticate_user(request, identifier, password) -> User | None:
    user = (
        User.objects.filter(email__iexact=identifier).first()
        or User.objects.filter(reg_no__iexact=identifier).first()
        or User.objects.filter(username__iexact=identifier).first()
    )

    if user and user.check_password(password):
        return user

    authenticated_user = authenticate(
        request,
        username=identifier,
        password=password,
    )

    return cast(User | None, authenticated_user)

def _complete_login(
    request,
    user: User,
    next_url: str | None = 'investments:dashboard',
):
    login(
        request,
        user,
        backend='django.contrib.auth.backends.ModelBackend',
    )

    if user.biometric_lock_enabled:
        request.session['biometric_unlocked'] = False
    else:
        request.session['biometric_unlocked'] = True

    return redirect(
        _safe_next_url(request, next_url) or 'investments:dashboard'
    )

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('investments:dashboard')

    context = {'created_user': None, 'error': None, 'form_data': {}}
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        phone_number = request.POST.get('phone_number', '').strip()
        investment_type = User.INVESTMENT_NAIRA
        bank_name = request.POST.get('bank_name', '').strip()
        account_number = request.POST.get('account_number', '').strip()
        password = request.POST.get('password', '')
        transaction_pin = request.POST.get('transaction_pin', '').strip()
        passport_photo = request.FILES.get('passport_photo')

        context['form_data'] = {
            'full_name': full_name,
            'email': email,
            'phone_number': phone_number,
            'investment_type': investment_type,
            'bank_name': bank_name,
            'account_number': account_number,
        }

        if not all([full_name, email, phone_number, password, transaction_pin]) or not passport_photo:
            context['error'] = 'Please complete all fields including your passport photo and 4-digit Transaction PIN.'
        elif not all([bank_name, account_number]):
            context['error'] = 'Please provide your bank and account number for Naira Savings.'
        elif not account_number.isdigit() or len(account_number) != 10:
            context['error'] = 'Account number must be exactly 10 digits.'
        elif len(password) < 8:
            context['error'] = 'Password must be at least 8 characters.'
        elif not transaction_pin.isdigit() or not (4 <= len(transaction_pin) <= 6):
            context['error'] = 'Transaction PIN must be 4 to 6 digits.'
        elif User.objects.filter(email__iexact=email).exists():
            context['error'] = 'An account with this email already exists.'
        elif password_error := _password_validation_error(
            password,
            User(username=email, email=email, full_name=full_name),
        ):
            context['error'] = password_error
        else:
            user = User(
                username=email,
                email=email,
                full_name=full_name,
                phone_number=phone_number,
                investment_type=investment_type,
                bank_name=bank_name,
                account_number=account_number,
                account_name=full_name.upper(),
                passport_photo=passport_photo,
                email_verified=False,
            )
            password_error = _password_validation_error(password, user)
            if password_error:
                context['error'] = password_error
            else:
                user.set_password(password)
                user.set_transaction_pin(transaction_pin)
                user.save()
                send_confirmation_email(user, EmailConfirmationCode.PURPOSE_SIGNUP, request=request)
                request.session['pending_confirm_user_id'] = user.pk
                messages.info(
                    request,
                    f'Account created ({user.reg_no}). Enter the 6-digit confirmation code sent to {user.email}.',
                )
                return redirect('accounts:confirm_email')

    return render(request, 'sign_up.html', context)


def confirm_email_view(request):
    user_id = request.session.get('pending_confirm_user_id')
    if not user_id:
        return redirect('accounts:login')
    pending_user = get_object_or_404(User, pk=user_id)
    error = None

    if request.method == 'POST':
        action = request.POST.get('action', 'verify')
        if action == 'resend':
            send_confirmation_email(pending_user, EmailConfirmationCode.PURPOSE_SIGNUP, request=request)
            messages.success(request, f'A new confirmation code was sent to {pending_user.email}.')
            return redirect('accounts:confirm_email')

        code = request.POST.get('code', '').strip()
        if not code:
            error = 'Please enter the 6-digit email confirmation code.'
        else:
            record = EmailConfirmationCode.objects.filter(
                user=pending_user,
                purpose=EmailConfirmationCode.PURPOSE_SIGNUP,
                code=code,
                is_used=False,
            ).first()
            if not record or record.is_expired:
                error = 'Invalid or expired confirmation code.'
            else:
                record.is_used = True
                record.save(update_fields=['is_used'])
                pending_user.email_verified = True
                pending_user.save(update_fields=['email_verified'])
                request.session.pop('pending_confirm_user_id', None)
                messages.success(request, f'Email confirmed! Welcome to DeThri ({pending_user.reg_no}).')
                return _complete_login(request, pending_user)

    return render(request, 'confirm_email.html', {'pending_user': pending_user, 'error': error})


def confirm_email_token_view(request, token):
    record = EmailConfirmationCode.objects.filter(
        token=token,
        purpose=EmailConfirmationCode.PURPOSE_SIGNUP,
        is_used=False,
    ).select_related('user').first()
    if not record or record.is_expired:
        messages.error(request, 'Confirmation link is invalid or expired. Sign in to request a new one.')
        return redirect('accounts:login')

    record.is_used = True
    record.save(update_fields=['is_used'])
    user = record.user
    user.email_verified = True
    user.save(update_fields=['email_verified'])
    request.session.pop('pending_confirm_user_id', None)
    messages.success(request, f'Email confirmed! Welcome to DeThri ({user.reg_no}).')
    return _complete_login(request, user)


def password_reset_request_view(request):
    if request.user.is_authenticated:
        return redirect('investments:dashboard')

    sent = False
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        user = User.objects.filter(
            email__iexact=email,
            is_active=True,
            email_verified=True,
        ).first() if email else None
        if user:
            send_confirmation_email(
                user,
                EmailConfirmationCode.PURPOSE_PASSWORD_RESET,
                request=request,
            )
        sent = True

    return render(request, 'password_reset_request.html', {'sent': sent})


def password_reset_confirm_view(request, token):
    reset_record = EmailConfirmationCode.objects.filter(
        token=token,
        purpose=EmailConfirmationCode.PURPOSE_PASSWORD_RESET,
        is_used=False,
    ).select_related('user').first()
    if not reset_record or reset_record.is_expired or not reset_record.user.is_active:
        messages.error(request, 'This password reset link is invalid or expired. Request a new one.')
        return redirect('accounts:password_reset_request')

    error = None
    if request.method == 'POST':
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')
        if not new_password or not confirm_password:
            error = 'Enter and confirm your new password.'
        elif new_password != confirm_password:
            error = 'The passwords do not match.'
        else:
            try:
                password_validation.validate_password(new_password, reset_record.user)
            except ValidationError as exc:
                error = ' '.join(exc.messages)

        if not error:
            with transaction.atomic():
                reset_record = EmailConfirmationCode.objects.select_for_update().filter(
                    token=token,
                    purpose=EmailConfirmationCode.PURPOSE_PASSWORD_RESET,
                    is_used=False,
                ).select_related('user').first()
                if not reset_record or reset_record.is_expired or not reset_record.user.is_active:
                    messages.error(request, 'This password reset link is invalid or expired. Request a new one.')
                    return redirect('accounts:password_reset_request')

                user = reset_record.user
                user.set_password(new_password)
                user.password_changed_at = timezone.now()
                user.save(update_fields=['password', 'password_changed_at'])
                reset_record.is_used = True
                reset_record.save(update_fields=['is_used'])
                EmailConfirmationCode.objects.filter(
                    user=user,
                    purpose=EmailConfirmationCode.PURPOSE_PASSWORD_RESET,
                    is_used=False,
                ).update(is_used=True)

            send_password_change_alert(user)
            messages.success(
                request,
                'Your password has been reset. Withdrawals and other transactions are locked for 4 hours.',
            )
            return redirect('accounts:login')

    return render(request, 'password_reset_confirm.html', {'error': error})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('investments:dashboard')

    context: dict[str, str | None] = {'error': None}
    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip()
        password = request.POST.get('password', '')
        if not identifier or not password:
            context['error'] = 'Please enter both Email / Registration Number and password.'
            return render(request, 'log_in.html', context)

        user = _authenticate_user(request, identifier, password)
        if user is not None and user.is_active:
            next_url = _safe_next_url(
                request,
                request.POST.get('next') or request.GET.get('next', ''),
            )
            if not user.email_verified:
                send_confirmation_email(user, EmailConfirmationCode.PURPOSE_SIGNUP, request=request)
                request.session['pending_confirm_user_id'] = user.pk
                messages.warning(request, 'Please confirm your email address before signing in.')
                return redirect('accounts:confirm_email')

            if user.two_factor_enabled:
                if user.two_factor_method == User.TWO_FA_EMAIL:
                    send_confirmation_email(user, EmailConfirmationCode.PURPOSE_TWO_FACTOR, request=request)
                request.session['pending_2fa_user_id'] = user.pk
                request.session['pending_2fa_next'] = next_url or ''
                return redirect('accounts:verify_2fa')

            return _complete_login(request, user, next_url)

        context['error'] = 'Invalid Email / Registration Number or password.'

    return render(request, 'log_in.html', context)


def verify_2fa_view(request):
    user_id = request.session.get('pending_2fa_user_id')
    if not user_id:
        return redirect('accounts:login')
    pending_user = get_object_or_404(User, pk=user_id)
    error = None

    if request.method == 'POST':
        action = request.POST.get('action', 'verify')
        if action == 'resend':
            if pending_user.two_factor_method == User.TWO_FA_EMAIL:
                send_confirmation_email(pending_user, EmailConfirmationCode.PURPOSE_TWO_FACTOR, request=request)
                messages.success(request, f'2FA verification code sent to {pending_user.email}.')
            return redirect('accounts:verify_2fa')

        code = request.POST.get('code', '').strip()
        if not code:
            error = 'Please enter your 6-digit 2FA verification code.'
        elif pending_user.two_factor_method == User.TWO_FA_TOTP:
            if verify_totp_code(pending_user.totp_secret, code):
                next_url = request.session.pop('pending_2fa_next', '') or 'investments:dashboard'
                request.session.pop('pending_2fa_user_id', None)
                return _complete_login(request, pending_user, next_url)
            error = 'Invalid Authenticator 2FA code.'
        else:
            record = EmailConfirmationCode.objects.filter(
                user=pending_user,
                purpose=EmailConfirmationCode.PURPOSE_TWO_FACTOR,
                code=code,
                is_used=False,
            ).first()
            if not record or record.is_expired:
                error = 'Invalid or expired 2FA code.'
            else:
                record.is_used = True
                record.save(update_fields=['is_used'])
                next_url = request.session.pop('pending_2fa_next', '') or 'investments:dashboard'
                request.session.pop('pending_2fa_user_id', None)
                return _complete_login(request, pending_user, next_url)

    return render(request, 'verify_2fa.html', {'pending_user': pending_user, 'error': error})


def logout_view(request):
    reason = request.GET.get('reason')
    logout(request)
    if reason == 'inactivity':
        messages.info(request, f'Signed out after {getattr(settings, "INACTIVITY_TIMEOUT_SECONDS", 60)}s of inactivity.')
    return redirect('accounts:login')


@login_required
def ping_view(request):
    return HttpResponse(status=204)


@login_required
def kyc_view(request):
    profile, _ = KYCProfile.objects.get_or_create(user=request.user)
    submitted = False
    error = None

    if request.method == 'POST':
        id_type = request.POST.get('id_type', '').strip()
        id_number = request.POST.get('id_number', '').strip()
        id_document = request.FILES.get('id_document')
        selfie_document = request.FILES.get('selfie_document')
        proof_of_address = request.FILES.get('proof_of_address')

        missing = []
        if id_type not in {KYCProfile.ID_NIN, KYCProfile.ID_PASSPORT, KYCProfile.ID_DRIVERS_LICENSE}:
            missing.append('ID Type')
        if not id_number:
            missing.append('ID Number')
        if not id_document and not profile.id_document:
            missing.append('Government ID Document')
        if not selfie_document and not profile.selfie_document:
            missing.append('Selfie with ID')
        if not proof_of_address and not profile.proof_of_address:
            missing.append('Proof of Address')

        if missing:
            error = f'Please complete all required KYC fields before submitting: {", ".join(missing)}.'
            messages.error(request, error)
        else:
            profile.id_type = id_type
            profile.id_number = id_number
            if id_document:
                profile.id_document = id_document
            if selfie_document:
                profile.selfie_document = selfie_document
            if proof_of_address:
                profile.proof_of_address = proof_of_address
            profile.save()

            request.user.kyc_status = User.KYC_UNDER_REVIEW
            request.user.save(update_fields=['kyc_status'])
            submitted = True
            messages.success(request, 'Documents submitted! Your KYC status is now Under Review.')

    return render(request, 'kyc.html', {'profile': profile, 'submitted': submitted, 'error': error})


@login_required
def kyc_document_view(request, user_id, doc_field):
    if not request.user.is_operations_staff:
        return HttpResponseForbidden('Staff access required.')
    profile = get_object_or_404(KYCProfile, user_id=user_id)
    allowed_fields = {'id_document', 'selfie_document', 'proof_of_address'}
    if doc_field not in allowed_fields:
        raise Http404('Document not found.')
    file_field = getattr(profile, doc_field)
    if not file_field:
        raise Http404('Document not uploaded.')
    return FileResponse(file_field.open('rb'))


@login_required
def profile_view(request):
    wallets = []
    pending_detail_change = EmailConfirmationCode.objects.filter(
        user=request.user,
        purpose=EmailConfirmationCode.PURPOSE_DETAIL_CHANGE,
        is_used=False,
        expires_at__gt=timezone.now(),
    ).first()

    if request.method == 'POST':
        action = request.POST.get('action', '').strip()

        # Block any attempt to edit locked name or passport photo after registration
        if 'full_name' in request.POST or 'passport_photo' in request.FILES:
            messages.error(request, 'Full name and passport photo are locked after registration and cannot be edited.')
            return redirect('accounts:profile')

        if action == 'request_detail_change':
            bank_name = request.POST.get('bank_name', '').strip()
            account_number = request.POST.get('account_number', '').strip()
            phone_number = request.POST.get('phone_number', '').strip()
            new_email = request.POST.get('email', '').strip().lower()

            if not all([bank_name, account_number, phone_number, new_email]):
                messages.error(request, 'Please complete all account detail fields before submitting.')
            elif not account_number.isdigit() or len(account_number) != 10:
                messages.error(request, 'Account number must be exactly 10 digits.')
            elif new_email != request.user.email.lower() and User.objects.filter(email__iexact=new_email).exists():
                messages.error(request, 'That email address is already registered to another account.')
            else:
                payload = {
                    'bank_name': bank_name,
                    'account_number': account_number,
                    'phone_number': phone_number,
                    'email': new_email,
                }
                send_confirmation_email(
                    request.user,
                    EmailConfirmationCode.PURPOSE_DETAIL_CHANGE,
                    request=request,
                    payload=payload,
                )
                messages.info(
                    request,
                    f'Confirmation code sent to {request.user.email}. Enter it below to confirm your detail changes.',
                )

        elif action == 'confirm_detail_change':
            code = request.POST.get('code', '').strip()
            if not code:
                messages.error(request, 'Enter the 6-digit confirmation code sent to your email.')
            else:
                record = EmailConfirmationCode.objects.filter(
                    user=request.user,
                    purpose=EmailConfirmationCode.PURPOSE_DETAIL_CHANGE,
                    code=code,
                    is_used=False,
                ).first()
                if not record or record.is_expired:
                    messages.error(request, 'Invalid or expired confirmation code.')
                else:
                    payload = record.payload or {}
                    request.user.bank_name = payload.get('bank_name', request.user.bank_name)
                    request.user.account_number = payload.get('account_number', request.user.account_number)
                    request.user.phone_number = payload.get('phone_number', request.user.phone_number)
                    if payload.get('email'):
                        request.user.email = payload['email']
                    request.user.account_name = (request.user.full_name or request.user.username).upper()
                    request.user.save(
                        update_fields=['bank_name', 'account_number', 'phone_number', 'email', 'account_name']
                    )
                    record.is_used = True
                    record.save(update_fields=['is_used'])
                    messages.success(request, 'Account details confirmed and updated successfully.')

        elif action == 'change_password':
            current_pw = request.POST.get('current_password', '')
            new_pw = request.POST.get('new_password', '')
            confirm_pw = request.POST.get('confirm_password', '')
            if not all([current_pw, new_pw, confirm_pw]):
                messages.error(request, 'Please fill in current password, new password, and confirmation.')
            elif not request.user.check_password(current_pw):
                messages.error(request, 'Current password is incorrect.')
            elif len(new_pw) < 8:
                messages.error(request, 'New password must be at least 8 characters.')
            elif new_pw != confirm_pw:
                messages.error(request, 'New password and confirmation do not match.')
            else:
                password_error = _password_validation_error(new_pw, request.user)
                if password_error:
                    messages.error(request, password_error)
                else:
                    request.user.set_password(new_pw)
                    request.user.password_changed_at = timezone.now()
                    request.user.save()
                    login(request, request.user, backend='django.contrib.auth.backends.ModelBackend')
                    send_password_change_alert(request.user)
                    messages.warning(
                        request,
                        'Password updated. For your security, transactions are disabled for the next 4 hours.',
                    )

        elif action == 'update_pin':
            current_pw = request.POST.get('current_password', '')
            new_pin = request.POST.get('new_pin', '').strip()
            confirm_pin = request.POST.get('confirm_pin', '').strip()
            if not all([current_pw, new_pin, confirm_pin]):
                messages.error(request, 'Complete all Transaction PIN fields before submitting.')
            elif not request.user.check_password(current_pw):
                messages.error(request, 'Account password is incorrect.')
            elif new_pin != confirm_pin:
                messages.error(request, 'Transaction PIN and confirmation do not match.')
            else:
                try:
                    request.user.set_transaction_pin(new_pin)
                    request.user.save(update_fields=['transaction_pin_hash'])
                    messages.success(request, 'Transaction PIN updated successfully.')
                except ValueError as exc:
                    messages.error(request, str(exc))

        elif action == 'toggle_2fa':
            current_pw = request.POST.get('current_password', '')
            method = request.POST.get('two_factor_method', User.TWO_FA_EMAIL)
            enable_flag = request.POST.get('enable_2fa') == '1'
            if not current_pw:
                messages.error(request, 'Enter your password to update 2-Factor Authentication.')
            elif not request.user.check_password(current_pw):
                messages.error(request, 'Account password is incorrect.')
            else:
                if method not in {User.TWO_FA_EMAIL, User.TWO_FA_TOTP}:
                    method = User.TWO_FA_EMAIL
                request.user.two_factor_enabled = enable_flag
                request.user.two_factor_method = method
                if method == User.TWO_FA_TOTP and not request.user.totp_secret:
                    request.user.totp_secret = generate_totp_secret()
                request.user.save(update_fields=['two_factor_enabled', 'two_factor_method', 'totp_secret'])
                state_txt = f'enabled ({request.user.get_two_factor_method_display()})' if enable_flag else 'disabled'
                messages.success(request, f'Two-Factor Authentication {state_txt}.')

        return redirect('accounts:profile')

    if request.user.two_factor_method == User.TWO_FA_TOTP and not request.user.totp_secret:
        request.user.totp_secret = generate_totp_secret()
        request.user.save(update_fields=['totp_secret'])

    chat_messages = list(SupportMessage.objects.filter(user=request.user).order_by('created_at', 'id'))
    if not chat_messages:
        welcome = SupportMessage.objects.create(
            user=request.user,
            sender_type=SupportMessage.SENDER_BOT,
            message='Welcome to DeThri Customer Care. Send us a message about your issue and our support team will reply in this chat.',
            is_read_by_admin=True,
        )
        chat_messages = [welcome]

    context = {
        'wallets': wallets,
        'pending_detail_change': pending_detail_change,
        'chat_messages': chat_messages,
    }
    return render(request, 'profile_bank.html', context)


def _request_data(request):
    if request.content_type == 'application/json':
        try:
            data = json.loads(request.body.decode('utf-8') or '{}')
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        return data if isinstance(data, dict) else None
    return request.POST


def _boolean_value(value, allow_string=False):
    if isinstance(value, bool):
        return value
    if allow_string and isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {'1', 'true'}:
            return True
        if normalized in {'0', 'false'}:
            return False
    return None


@login_required
@require_POST
def security_state_view(request):
    """Update fingerprint lock, camera permission, and contacts permission preferences."""
    data = _request_data(request)
    if data is None:
        return JsonResponse({'ok': False, 'error': 'Invalid security settings request.'}, status=400)
    if data.get('biometric_credential_id'):
        return JsonResponse(
            {'ok': False, 'error': 'Biometric credential registration is unavailable.'},
            status=400,
        )

    allow_string_booleans = request.content_type != 'application/json'
    boolean_fields = {
        'biometric_lock_enabled': 'biometric_lock_enabled',
        'camera_permission_granted': 'camera_permission_granted',
        'contacts_permission_granted': 'contacts_permission_granted',
    }
    values = {}
    for field in boolean_fields:
        if field in data:
            value = _boolean_value(data[field], allow_string=allow_string_booleans)
            if value is None:
                return JsonResponse(
                    {'ok': False, 'error': f'{field} must be a boolean value.'},
                    status=400,
                )
            values[field] = value

    updated_fields = []
    for field, attribute in boolean_fields.items():
        if field in values:
            setattr(request.user, attribute, values[field])
            updated_fields.append(attribute)
    if request.user.biometric_lock_enabled and 'biometric_lock_enabled' in values:
        request.session['biometric_unlocked'] = True

    if updated_fields:
        request.user.save(update_fields=updated_fields)

    return JsonResponse({
        'ok': True,
        'biometric_lock_enabled': request.user.biometric_lock_enabled,
        'camera_permission_granted': request.user.camera_permission_granted,
        'contacts_permission_granted': request.user.contacts_permission_granted,
    })


@login_required
@require_POST
def biometric_unlock_view(request):
    """Unlock the app lock using the account's Transaction PIN."""
    data = _request_data(request)
    if data is None:
        return JsonResponse({'ok': False, 'error': 'Invalid unlock request.'}, status=400)

    mode = data.get('mode', 'pin')
    if mode == 'webauthn':
        return JsonResponse(
            {'ok': False, 'error': 'Biometric verification is unavailable. Use your Transaction PIN.'},
            status=400,
        )
    if mode != 'pin':
        return JsonResponse({'ok': False, 'error': 'Unsupported unlock method.'}, status=400)

    pin = str(data.get('transaction_pin', '')).strip()
    if request.user.check_transaction_pin(pin):
        request.session['biometric_unlocked'] = True
        return JsonResponse({'ok': True})
    return JsonResponse({'ok': False, 'error': 'Invalid Transaction PIN.'}, status=400)


@login_required
@require_POST
def support_chat_view(request):
    """Send a customer-care message or request an explicit quick FAQ answer."""
    is_json = request.content_type == 'application/json' or request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    if request.content_type == 'application/json':
        try:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        except json.JSONDecodeError:
            return JsonResponse({'ok': False, 'error': 'Invalid message request.'}, status=400)
        msg_text = str(payload.get('message', '')).strip()
        target_user_id = payload.get('user_id')
        mode = payload.get('mode', 'support')
    else:
        msg_text = request.POST.get('message', '').strip()
        target_user_id = request.POST.get('user_id')
        mode = request.POST.get('mode', 'support')

    if not msg_text:
        if is_json:
            return JsonResponse({'ok': False, 'error': 'Please enter a message.'}, status=400)
        messages.error(request, 'Please type a message before sending.')
        return redirect('accounts:profile')
    if len(msg_text) > 2000:
        error = 'Messages must be 2,000 characters or fewer.'
        if is_json:
            return JsonResponse({'ok': False, 'error': error}, status=400)
        messages.error(request, error)
        return redirect('accounts:profile')

    if request.user.is_operations_staff and target_user_id:
        chat_user = get_object_or_404(User, pk=target_user_id)
        if chat_user.is_operations_staff:
            return JsonResponse({'ok': False, 'error': 'Choose a customer conversation.'}, status=400)
        reply_msg = SupportMessage.objects.create(
            user=chat_user,
            sender_type=SupportMessage.SENDER_ADMIN,
            sender_admin=request.user,
            message=msg_text,
            is_read_by_admin=True,
        )
        SupportMessage.objects.filter(
            user=chat_user,
            sender_type=SupportMessage.SENDER_USER,
            is_read_by_admin=False,
        ).update(is_read_by_admin=True)
        response_messages = [reply_msg]
    else:
        user_msg = SupportMessage.objects.create(
            user=request.user,
            sender_type=SupportMessage.SENDER_USER,
            message=msg_text,
            is_read_by_admin=(mode == 'faq'),
        )
        response_messages = [user_msg]
        if mode == 'faq':
            response_messages.append(SupportMessage.objects.create(
                user=request.user,
                sender_type=SupportMessage.SENDER_BOT,
                message=generate_bot_reply(request.user, msg_text),
                is_read_by_admin=True,
            ))

    if is_json:
        return JsonResponse({
            'ok': True,
            'messages': [_serialize_support_message(message) for message in response_messages],
        })

    if request.user.is_operations_staff and target_user_id:
        return redirect(f"/manage/?queue=chats&chat_user={chat_user.pk}")
    return redirect('accounts:profile')


def _serialize_support_message(message):
    sender_name = 'Admin Support' if message.sender_type == SupportMessage.SENDER_ADMIN else (
        'You' if message.sender_type == SupportMessage.SENDER_USER else 'DeThri Assistant'
    )
    return {
        'id': message.pk,
        'sender_type': message.sender_type,
        'sender_name': sender_name,
        'message': message.message,
        'created_at': timezone.localtime(message.created_at).strftime('%H:%M'),
    }


@login_required
@require_http_methods(['GET'])
def support_chat_updates_view(request):
    """Return new messages for the signed-in customer or selected staff conversation."""
    try:
        after_id = max(int(request.GET.get('after', '0')), 0)
    except (TypeError, ValueError):
        return JsonResponse({'ok': False, 'error': 'Invalid message cursor.'}, status=400)

    messages_query = SupportMessage.objects.filter(pk__gt=after_id)
    if request.user.is_operations_staff and 'user_id' in request.GET:
        user_id = request.GET.get('user_id', '')
        if not user_id.isdigit():
            return JsonResponse({'ok': False, 'error': 'Choose a customer conversation.'}, status=400)
        chat_user = get_object_or_404(User, pk=user_id)
        if chat_user.is_operations_staff:
            return JsonResponse({'ok': False, 'error': 'Choose a customer conversation.'}, status=400)
        messages_query = messages_query.filter(user=chat_user, sender_type=SupportMessage.SENDER_USER)
    else:
        messages_query = messages_query.filter(
            user=request.user,
            sender_type=SupportMessage.SENDER_ADMIN,
        )

    new_messages = list(messages_query.select_related('sender_admin').order_by('pk')[:100])
    if request.user.is_operations_staff and new_messages:
        SupportMessage.objects.filter(
            pk__in=[message.pk for message in new_messages],
            is_read_by_admin=False,
        ).update(is_read_by_admin=True)
    serialized = [_serialize_support_message(message) for message in new_messages]
    for data, message in zip(serialized, new_messages):
        if request.user.is_operations_staff:
            data['sender_name'] = chat_user.full_name or chat_user.email
        elif message.sender_type == SupportMessage.SENDER_ADMIN and message.sender_admin:
            data['sender_name'] = message.sender_admin.full_name or 'Customer Care'
    return JsonResponse({'ok': True, 'messages': serialized})


@require_http_methods(['GET'])
def google_login_view(request):
    client_id = getattr(settings, 'GOOGLE_CLIENT_ID', '')
    client_secret = getattr(settings, 'GOOGLE_CLIENT_SECRET', '')
    if not client_id or not client_secret:
        messages.error(request, 'Google OAuth is not configured yet. Please set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.')
        return redirect('accounts:login')
    state = secrets.token_urlsafe(24)
    request.session['google_oauth_state'] = state
    redirect_uri = request.build_absolute_uri('/accounts/google/callback/')
    params = urllib.parse.urlencode({
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state,
        'access_type': 'online',
        'prompt': 'select_account',
    })
    return redirect(f'https://accounts.google.com/o/oauth2/v2/auth?{params}')


@require_http_methods(['GET'])
def google_callback_view(request):
    state = request.GET.get('state', '')
    expected_state = request.session.pop('google_oauth_state', '')
    if not state or state != expected_state:
        messages.error(request, 'Invalid Google OAuth state. Please try again.')
        return redirect('accounts:login')

    code = request.GET.get('code', '')
    if not code:
        messages.error(request, 'Google sign-in was cancelled or failed.')
        return redirect('accounts:login')

    client_id = getattr(settings, 'GOOGLE_CLIENT_ID', '')
    client_secret = getattr(settings, 'GOOGLE_CLIENT_SECRET', '')
    if not client_id or not client_secret:
        messages.error(request, 'Google OAuth is not configured yet. Please set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.')
        return redirect('accounts:login')
    redirect_uri = request.build_absolute_uri('/accounts/google/callback/')

    try:
        token_data = urllib.parse.urlencode({
            'code': code,
            'client_id': client_id,
            'client_secret': client_secret,
            'redirect_uri': redirect_uri,
            'grant_type': 'authorization_code',
        }).encode('utf-8')
        token_req = urllib.request.Request(
            'https://oauth2.googleapis.com/token',
            data=token_data,
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
        )
        with urllib.request.urlopen(token_req, timeout=10) as resp:
            token_json = json.loads(resp.read().decode('utf-8'))
        if not isinstance(token_json, dict):
            raise ValueError('Invalid token response')

        access_token = token_json.get('access_token')
        if not access_token:
            raise ValueError('Missing access token')

        info_req = urllib.request.Request(
            'https://www.googleapis.com/oauth2/v3/userinfo',
            headers={'Authorization': f'Bearer {access_token}'},
        )
        with urllib.request.urlopen(info_req, timeout=10) as resp:
            user_info = json.loads(resp.read().decode('utf-8'))
        if not isinstance(user_info, dict):
            raise ValueError('Invalid user profile response')
    except (HTTPException, urllib.error.URLError, URLError, TimeoutError, OSError, ValueError, UnicodeError) as exc:
        logger.warning('Google sign-in request failed: %s', exc)
        messages.error(request, 'Could not complete Google sign-in. Please try again.')
        return redirect('accounts:login')

    if user_info.get('email_verified') is not True:
        messages.error(request, 'Google sign-in requires a verified email address.')
        return redirect('accounts:login')

    email = (user_info.get('email') or '').strip().lower()
    if not email:
        messages.error(request, 'Google account did not provide an email address.')
        return redirect('accounts:login')

    full_name = (user_info.get('name') or email.split('@')[0]).strip()
    user = User.objects.filter(email__iexact=email).first()
    if user is None:
        user = User(
            username=email,
            email=email,
            full_name=full_name,
            investment_type=User.INVESTMENT_NAIRA,
            account_name=full_name.upper(),
            email_verified=True,
        )
        user.set_unusable_password()
        user.save()
        messages.success(request, f'Welcome to DeThri, {user.full_name}! Your account ({user.reg_no}) has been created.')
    elif not user.email_verified:
        user.email_verified = True
        user.save(update_fields=['email_verified'])

    return _complete_login(request, user)
