from django.contrib import admin

from crypto.models import CryptoTransaction, CryptoWallet
from crypto.services import complete_crypto_transaction


@admin.register(CryptoWallet)
class CryptoWalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'asset', 'network', 'address', 'balance', 'is_primary')
    list_filter = ('asset', 'network', 'is_primary')
    search_fields = ('user__reg_no', 'user__email', 'address')


@admin.register(CryptoTransaction)
class CryptoTransactionAdmin(admin.ModelAdmin):
    list_display = ('reference', 'user', 'direction', 'asset', 'amount', 'status', 'created_at')
    list_filter = ('direction', 'asset', 'status')
    search_fields = ('reference', 'tx_hash', 'counterparty_address', 'user__reg_no')
    actions = ['mark_selected_complete']

    @admin.action(description='Mark selected crypto transactions Complete')
    def mark_selected_complete(self, request, queryset):
        for tx in queryset:
            complete_crypto_transaction(tx.pk)
