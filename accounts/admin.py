from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils import timezone

from accounts.models import EmailConfirmationCode, KYCProfile, SupportMessage, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
<<<<<<< HEAD
    list_display = ('reg_no', 'email', 'full_name', 'investment_type', 'role', 'kyc_status', 'email_verified', 'two_factor_enabled', 'is_staff')
    list_filter = ('investment_type', 'role', 'kyc_status', 'email_verified', 'two_factor_enabled', 'is_staff')
=======
    list_display = ('reg_no', 'email', 'full_name', 'role', 'kyc_status', 'email_verified', 'two_factor_enabled', 'is_staff')
    list_filter = ('role', 'kyc_status', 'email_verified', 'two_factor_enabled', 'is_staff')
>>>>>>> ea32552 (MAIN)
    search_fields = ('reg_no', 'email', 'full_name', 'phone_number')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('DeThri Profile & Security', {
            'fields': (
<<<<<<< HEAD
                'reg_no', 'full_name', 'phone_number', 'investment_type', 'passport_photo', 'role', 'kyc_status',
=======
                'reg_no', 'full_name', 'phone_number', 'passport_photo', 'role', 'kyc_status',
>>>>>>> ea32552 (MAIN)
                'bank_name', 'account_number', 'account_name', 'email_verified',
                'password_changed_at', 'two_factor_enabled', 'two_factor_method',
                'biometric_lock_enabled', 'camera_permission_granted', 'contacts_permission_granted',
            ),
        }),
    )


@admin.register(EmailConfirmationCode)
class EmailConfirmationCodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'purpose', 'code', 'is_used', 'expires_at', 'created_at')
    list_filter = ('purpose', 'is_used')


@admin.register(SupportMessage)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'sender_type', 'message', 'is_read_by_admin', 'created_at')
    list_filter = ('sender_type', 'is_read_by_admin')
    search_fields = ('user__reg_no', 'user__email', 'message')


@admin.register(KYCProfile)
class KYCProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'id_type', 'name_matched', 'submitted_at', 'reviewed_at')
    list_filter = ('id_type', 'name_matched')
    actions = ['approve_selected_verifications', 'reject_selected_verifications']

    @admin.action(description='Approve selected verifications')
    def approve_selected_verifications(self, request, queryset):
        now = timezone.now()
        for kyc in queryset.select_related('user'):
            kyc.user.kyc_status = User.KYC_VERIFIED
            kyc.user.save(update_fields=['kyc_status'])
            kyc.reviewed_by = request.user
            kyc.reviewed_at = now
            kyc.save(update_fields=['reviewed_by', 'reviewed_at'])

    @admin.action(description='Reject selected verifications')
    def reject_selected_verifications(self, request, queryset):
        now = timezone.now()
        for kyc in queryset.select_related('user'):
            kyc.user.kyc_status = User.KYC_REJECTED
            kyc.user.save(update_fields=['kyc_status'])
            kyc.reviewed_by = request.user
            kyc.reviewed_at = now
            kyc.save(update_fields=['reviewed_by', 'reviewed_at'])
