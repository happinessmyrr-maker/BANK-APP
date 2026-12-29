"""Shared template context processors for DeThri."""

<<<<<<< HEAD
from decimal import Decimal
from django.conf import settings


def app_settings(request):
    min_invest_ngn = Decimal(str(getattr(settings, 'MIN_INVEST_NGN', 5000)))
    return {
        'inactivity_timeout_seconds': getattr(settings, 'INACTIVITY_TIMEOUT_SECONDS', 60),
        'min_invest_ngn': min_invest_ngn,
=======
from decimal import Decimal, ROUND_CEILING
from django.conf import settings

from crypto.models import NGN_PER_USD


def app_settings(request):
    min_invest_ngn = Decimal(str(getattr(settings, 'MIN_INVEST_NGN', 5000)))
    min_invest_usd = (min_invest_ngn / NGN_PER_USD).quantize(Decimal('0.01'), rounding=ROUND_CEILING)
    return {
        'inactivity_timeout_seconds': getattr(settings, 'INACTIVITY_TIMEOUT_SECONDS', 60),
        'min_invest_ngn': min_invest_ngn,
        'min_invest_usd': min_invest_usd,
        'ngn_per_usd': NGN_PER_USD,
>>>>>>> ea32552 (MAIN)
        'footer_brand': 'Dethri Technology 2026',
    }
