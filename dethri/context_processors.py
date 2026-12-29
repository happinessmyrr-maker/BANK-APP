"""Shared template context processors for DeThri."""

from decimal import Decimal
from django.conf import settings


def app_settings(request):
    min_invest_ngn = Decimal(str(getattr(settings, 'MIN_INVEST_NGN', 5000)))
    return {
        'inactivity_timeout_seconds': getattr(settings, 'INACTIVITY_TIMEOUT_SECONDS', 60),
        'min_invest_ngn': min_invest_ngn,
        'footer_brand': 'Dethri Technology 2026',
    }
