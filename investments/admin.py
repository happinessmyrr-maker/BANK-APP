from django.contrib import admin

from investments.models import InvestmentTransfer, UserInvestment
from investments.services import complete_investment_transfer


@admin.register(UserInvestment)
class UserInvestmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'plan', 'principal', 'rate_snapshot', 'accrued_interest', 'status', 'maturity_date')
    list_filter = ('status', 'plan')
    search_fields = ('user__reg_no', 'user__email', 'title')


@admin.register(InvestmentTransfer)
class InvestmentTransferAdmin(admin.ModelAdmin):
    list_display = ('reference', 'user', 'transfer_type', 'amount', 'narration', 'status', 'created_at')
    list_filter = ('transfer_type', 'status')
    search_fields = ('reference', 'narration', 'user__reg_no', 'user__email')
    actions = ['mark_selected_complete']

    @admin.action(description='Mark selected transfers Complete')
    def mark_selected_complete(self, request, queryset):
        for transfer in queryset:
            complete_investment_transfer(transfer.pk)
