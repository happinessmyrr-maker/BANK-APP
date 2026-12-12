import uuid
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from investments.models import UserInvestment
from ledger.models import LedgerEntry


class Command(BaseCommand):
    help = 'Post daily interest and process matured DeThri investments.'

    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.localdate()
        active_investments = UserInvestment.objects.select_for_update().filter(
            status=UserInvestment.STATUS_ACTIVE,
            principal__gt=0,
        )
        credited_count = 0
        matured_count = 0

        for inv in active_investments:
            daily = inv.daily_interest
            if daily > Decimal('0.00'):
                inv.accrued_interest += daily
                ref = f'INT-{today.strftime("%Y%m%d")}-{inv.pk}-{uuid.uuid4().hex[:6].upper()}'
                LedgerEntry.objects.create(
                    user=inv.user,
                    reference=ref,
                    entry_type=LedgerEntry.TYPE_INTEREST,
                    currency='NGN',
                    amount=daily,
                    ngn_equivalent=daily,
                    status=LedgerEntry.STATUS_COMPLETE,
                    description=f'Daily interest on {inv.title}',
                )
                credited_count += 1

            if inv.maturity_date and today >= inv.maturity_date:
                inv.status = UserInvestment.STATUS_MATURED
                matured_count += 1

            inv.save(update_fields=['accrued_interest', 'status'])

        self.stdout.write(
            self.style.SUCCESS(
                f'Processed {credited_count} daily interest credits and {matured_count} matured plans.'
            )
        )
