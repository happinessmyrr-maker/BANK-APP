from datetime import timedelta

from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
<<<<<<< HEAD
    INVESTMENT_NAIRA = 'naira'
    INVESTMENT_TYPE_CHOICES = [
        (INVESTMENT_NAIRA, 'Naira Savings'),
    ]

=======
>>>>>>> ea32552 (MAIN)
    ROLE_CUSTOMER = 'customer'
    ROLE_ADMIN = 'admin'
    ROLE_COMPLIANCE = 'compliance'
    ROLE_CHOICES = [
        (ROLE_CUSTOMER, 'Customer'),
        (ROLE_ADMIN, 'Admin'),
        (ROLE_COMPLIANCE, 'Compliance'),
    ]

    KYC_PENDING = 'pending'
    KYC_UNDER_REVIEW = 'under_review'
    KYC_VERIFIED = 'verified'
    KYC_REJECTED = 'rejected'
    KYC_CHOICES = [
        (KYC_PENDING, 'Pending'),
        (KYC_UNDER_REVIEW, 'Under Review'),
        (KYC_VERIFIED, 'Verified'),
        (KYC_REJECTED, 'Rejected'),
    ]

    TWO_FA_EMAIL = 'email'
    TWO_FA_TOTP = 'totp'
    TWO_FA_CHOICES = [
        (TWO_FA_EMAIL, 'Email Code'),
        (TWO_FA_TOTP, 'Authenticator App (TOTP)'),
    ]

    email = models.EmailField(unique=True)
    reg_no = models.CharField(max_length=24, unique=True, blank=True)
    full_name = models.CharField(max_length=150, blank=True)
    phone_number = models.CharField(max_length=32, blank=True)
<<<<<<< HEAD
    investment_type = models.CharField(
        max_length=10,
        choices=INVESTMENT_TYPE_CHOICES,
        default=INVESTMENT_NAIRA,
    )
=======
>>>>>>> ea32552 (MAIN)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CUSTOMER)
    passport_photo = models.FileField(upload_to='passports/', blank=True, null=True)

    bank_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=20, blank=True)
    account_name = models.CharField(max_length=150, blank=True)

    kyc_status = models.CharField(max_length=20, choices=KYC_CHOICES, default=KYC_PENDING)

    # Security, confirmation, PIN, 2FA, biometric lock & permissions
    email_verified = models.BooleanField(default=True)
    password_changed_at = models.DateTimeField(null=True, blank=True)
    transaction_pin_hash = models.CharField(max_length=128, blank=True)
    two_factor_enabled = models.BooleanField(default=False)
    two_factor_method = models.CharField(max_length=16, choices=TWO_FA_CHOICES, default=TWO_FA_EMAIL)
    totp_secret = models.CharField(max_length=64, blank=True)
    biometric_lock_enabled = models.BooleanField(default=False)
    biometric_credential_id = models.CharField(max_length=255, blank=True)
    camera_permission_granted = models.BooleanField(default=False)
    contacts_permission_granted = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.username:
            self.username = self.email
        if not self.full_name:
            self.full_name = self.get_full_name() or self.username
        if not self.account_name and self.full_name:
            self.account_name = self.full_name.upper()
        creating = self.pk is None
        super().save(*args, **kwargs)
        if creating and not self.reg_no:
            year = timezone.now().year
            self.reg_no = f'DTH-{year}-{self.pk:04d}'
            User.objects.filter(pk=self.pk).update(reg_no=self.reg_no)

    @property
    def initials(self):
        parts = [p for p in (self.full_name or self.username).split() if p]
        if len(parts) >= 2:
            return (parts[0][0] + parts[1][0]).upper()
        return (parts[0][:2] if parts else 'DT').upper()

    @property
    def is_kyc_verified(self):
        return self.kyc_status == self.KYC_VERIFIED

    @property
    def is_operations_staff(self):
        return self.is_staff or self.role in {self.ROLE_ADMIN, self.ROLE_COMPLIANCE}

    @property
<<<<<<< HEAD
=======
    def primary_wallet_address(self):
        wallet = self.crypto_wallets.filter(is_primary=True).first() or self.crypto_wallets.first()
        return wallet.address if wallet else ''

    @property
>>>>>>> ea32552 (MAIN)
    def has_transaction_pin(self):
        return bool(self.transaction_pin_hash)

    def set_transaction_pin(self, raw_pin: str):
        pin = (raw_pin or '').strip()
        if not pin.isdigit() or not (4 <= len(pin) <= 6):
            raise ValueError('Transaction PIN must be 4 to 6 digits.')
        self.transaction_pin_hash = make_password(pin)

    def check_transaction_pin(self, raw_pin: str) -> bool:
        pin = (raw_pin or '').strip()
        return bool(self.transaction_pin_hash and pin and check_password(pin, self.transaction_pin_hash))

    @property
    def transaction_locked_until(self):
        if not self.password_changed_at:
            return None
        unlock_at = self.password_changed_at + timedelta(hours=4)
        if timezone.now() < unlock_at:
            return unlock_at
        return None

    @property
    def is_transaction_locked(self):
        return self.transaction_locked_until is not None

    @property
    def is_name_locked(self):
        return bool(self.pk and self.full_name)

    @property
    def is_passport_locked(self):
        return bool(self.pk and self.passport_photo)

    def __str__(self):
        return f'{self.reg_no or self.username} ({self.full_name or self.email})'


class KYCProfile(models.Model):
    ID_NIN = 'NIN'
    ID_PASSPORT = 'PASSPORT'
    ID_DRIVERS_LICENSE = 'DRIVERS_LICENSE'
    ID_TYPE_CHOICES = [
        (ID_NIN, 'National Identity Number (NIN)'),
        (ID_PASSPORT, 'International Passport'),
        (ID_DRIVERS_LICENSE, "Driver's License"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='kyc_profile')
    id_type = models.CharField(max_length=30, choices=ID_TYPE_CHOICES, default=ID_NIN)
    id_number = models.CharField(max_length=64, blank=True)
    id_document = models.FileField(upload_to='kyc/ids/', blank=True, null=True)
    selfie_document = models.FileField(upload_to='kyc/selfies/', blank=True, null=True)
    proof_of_address = models.FileField(upload_to='kyc/address/', blank=True, null=True)
    name_matched = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_kycs',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'KYC {self.user.reg_no} - {self.user.get_kyc_status_display()}'


class EmailConfirmationCode(models.Model):
    PURPOSE_SIGNUP = 'signup'
    PURPOSE_DETAIL_CHANGE = 'detail_change'
    PURPOSE_TWO_FACTOR = 'two_factor'
<<<<<<< HEAD
    PURPOSE_PASSWORD_RESET = 'password_reset'
=======
>>>>>>> ea32552 (MAIN)
    PURPOSE_CHOICES = [
        (PURPOSE_SIGNUP, 'Signup Email Confirmation'),
        (PURPOSE_DETAIL_CHANGE, 'Account Detail Change Confirmation'),
        (PURPOSE_TWO_FACTOR, 'Two-Factor Login Code'),
<<<<<<< HEAD
        (PURPOSE_PASSWORD_RESET, 'Password Reset'),
=======
>>>>>>> ea32552 (MAIN)
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_codes')
    purpose = models.CharField(max_length=32, choices=PURPOSE_CHOICES)
    code = models.CharField(max_length=12)
    token = models.CharField(max_length=64, unique=True)
    payload = models.JSONField(default=dict, blank=True)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        return f'{self.user.email} | {self.purpose} | used={self.is_used}'


class SupportMessage(models.Model):
    SENDER_USER = 'user'
    SENDER_BOT = 'bot'
    SENDER_ADMIN = 'admin'
    SENDER_CHOICES = [
        (SENDER_USER, 'User'),
        (SENDER_BOT, 'DeThri Bot'),
        (SENDER_ADMIN, 'Admin'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='support_messages')
    sender_type = models.CharField(max_length=16, choices=SENDER_CHOICES)
    sender_admin = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_support_replies',
    )
    message = models.TextField()
    is_read_by_admin = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'id']

    def __str__(self):
        return f'{self.user.reg_no} [{self.sender_type}]: {self.message[:40]}'
