from django.contrib import admin

from ledger.models import LedgerEntry


@admin.register(LedgerEntry)
class LedgerEntryAdmin(admin.ModelAdmin):
    list_display = ('reference', 'user', 'entry_type', 'currency', 'amount', 'status', 'created_at')
    list_filter = ('entry_type', 'currency', 'status')
    search_fields = ('reference', 'user__reg_no', 'user__email', 'description')
    readonly_fields = ('user', 'reference', 'entry_type', 'currency', 'amount', 'ngn_equivalent', 'description', 'created_at')
