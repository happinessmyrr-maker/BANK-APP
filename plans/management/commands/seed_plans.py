from decimal import Decimal
from django.core.management.base import BaseCommand

from plans.models import SavingsPlan


SEED_PLANS = [
    {
        'slug': 'regular',
        'name': 'Regular Savings',
        'tagline': 'Save anytime, any amount',
        'description': '~0.027% daily interest. Withdraw anytime, but forfeit interest if withdrawn before 30 days.',
        'annual_rate': Decimal('10.00'),
        'rate_display': '10% p.a.',
        'min_amount': Decimal('5000.00'),
        'default_days': 30,
        'sort_order': 1,
    },
    {
        'slug': 'locked',
        'name': 'Locked Savings',
        'tagline': 'Lock 30 to 365 days',
        'description': 'Disciplined saving for 30, 60, 90, 180, or 365 days. Funds unlock at maturity only.',
        'annual_rate': Decimal('15.00'),
        'rate_display': '12%–18% p.a.',
        'min_amount': Decimal('10000.00'),
        'default_days': 90,
        'sort_order': 2,
    },
    {
        'slug': 'target',
        'name': 'Target Savings',
        'tagline': 'Rent, School Fees, Business',
        'description': 'Save towards Rent, School Fees, or Business goals and withdraw at your target date.',
        'annual_rate': Decimal('11.00'),
        'rate_display': '11% p.a.',
        'min_amount': Decimal('5000.00'),
        'default_days': 180,
        'sort_order': 3,
    },
    {
        'slug': 'fixed',
        'name': 'Fixed Savings',
        'tagline': 'One-time lump sum deposit',
        'description': 'Fixed-deposit style returns on lump sums. Principal and interest pay out at maturity only.',
        'annual_rate': Decimal('20.00'),
        'rate_display': '15%–20% p.a.',
        'min_amount': Decimal('50000.00'),
        'default_days': 365,
        'sort_order': 4,
    },
    {
        'slug': 'ajo',
        'name': 'Group / Ajo Savings',
        'tagline': 'Weekly or monthly circle',
        'description': 'Save together with verified members. Withdraw when it is your turn or when the group cycle ends.',
        'annual_rate': Decimal('8.00'),
        'rate_display': '8% p.a.',
        'min_amount': Decimal('5000.00'),
        'default_days': 90,
        'sort_order': 5,
    },
]


def ensure_default_plans():
    for data in SEED_PLANS:
        SavingsPlan.objects.update_or_create(slug=data['slug'], defaults=data)
    return SavingsPlan.objects.filter(is_active=True)


class Command(BaseCommand):
    help = 'Seed the 5 default DeThri savings & investment plans.'

    def handle(self, *args, **options):
        plans = ensure_default_plans()
        self.stdout.write(self.style.SUCCESS(f'Seeded {plans.count()} DeThri savings plans.'))
