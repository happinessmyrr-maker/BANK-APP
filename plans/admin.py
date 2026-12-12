from django.contrib import admin

from plans.models import SavingsPlan


@admin.register(SavingsPlan)
class SavingsPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'annual_rate', 'min_amount', 'default_days', 'is_active')
    list_filter = ('is_active',)
    ordering = ('sort_order',)
