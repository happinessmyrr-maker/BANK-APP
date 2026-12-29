import uuid
from decimal import Decimal, ROUND_CEILING

from django.conf import settings
from django.db import transaction
from django.utils import timezone

<<<<<<< HEAD
=======
from crypto.models import NGN_PER_USD
>>>>>>> ea32552 (MAIN)
from investments.models import InvestmentTransfer, UserInvestment
from ledger.models import LedgerEntry
from plans.models import SavingsPlan

MIN_INVEST_NGN = Decimal(str(getattr(settings, 'MIN_INVEST_NGN', 5000))).quantize(Decimal('0.01'))
<<<<<<< HEAD
NGN_PER_USD = Decimal(str(getattr(settings, 'NGN_PER_USD', '1500')))
=======
MIN_INVEST_USD = (MIN_INVEST_NGN / NGN_PER_USD).quantize(Decimal('0.01'), rounding=ROUND_CEILING)
>>>>>>> ea32552 (MAIN)


def _new_ref(prefix: str) -> str:
    return f'{prefix}-{uuid.uuid4().hex[:10].upper()}'


def _ensure_transactions_unlocked(user):
    if getattr(user, 'is_transaction_locked', False):
        unlock_at = timezone.localtime(user.transaction_locked_until).strftime('%b %d, %Y %H:%M')
        raise ValueError(
            f'Transactions are disabled for 4 hours after changing your password. Try again after {unlock_at}.'
        )


@transaction.atomic
def initiate_investment_transfer(
    user,
    plan: SavingsPlan,
    title: str,
    amount: Decimal,
    duration_days: int = 90,
<<<<<<< HEAD
    investment: UserInvestment | None = None,
=======
    investment: UserInvestment = None,
>>>>>>> ea32552 (MAIN)
    funding_source: str = 'deposit',
):
    """Create/select a UserInvestment and record an account transfer starting in Processing status."""
    _ensure_transactions_unlocked(user)

    if amount <= 0:
        raise ValueError('Transfer amount must be greater than zero.')

    min_required = max(MIN_INVEST_NGN, plan.min_amount)
    min_usd = (min_required / NGN_PER_USD).quantize(Decimal('0.01'), rounding=ROUND_CEILING)
    if amount < min_required:
        raise ValueError(
            f'Minimum investment for {plan.name} is ₦{min_required:,.2f} (${min_usd} USD equivalent).'
        )

    if funding_source == 'balance':
<<<<<<< HEAD
        sources = list(UserInvestment.objects.select_for_update().filter(user=user).order_by('pk'))
        total_available = sum((inv.principal for inv in sources), Decimal('0.00'))
=======
        total_available = sum(
            (inv.principal for inv in UserInvestment.objects.select_for_update().filter(user=user)),
            Decimal('0.00'),
        )
>>>>>>> ea32552 (MAIN)
        if total_available < amount:
            raise ValueError(f'Insufficient balance. Available investment balance: ₦{total_available:,.2f}.')

        remaining = amount
<<<<<<< HEAD
        for inv_src in sources:
            if remaining <= 0:
                break
            if inv_src.principal <= 0:
                continue
=======
        for inv_src in UserInvestment.objects.select_for_update().filter(user=user, principal__gt=0):
            if remaining <= 0:
                break
>>>>>>> ea32552 (MAIN)
            take = min(inv_src.principal, remaining)
            inv_src.principal -= take
            inv_src.save(update_fields=['principal'])
            remaining -= take

<<<<<<< HEAD
        # The target may also have been a source. Reload it so the deduction
        # is not overwritten by the old principal when we add the amount.
        if investment is not None:
            investment.refresh_from_db()

=======
>>>>>>> ea32552 (MAIN)
    if investment is None:
        investment = UserInvestment.objects.create(
            user=user,
            plan=plan,
            title=title.strip() or plan.name,
            principal=amount if funding_source == 'balance' else Decimal('0.00'),
            target_amount=amount,
            rate_snapshot=plan.annual_rate,
            duration_days=duration_days,
            status=UserInvestment.STATUS_ACTIVE if funding_source == 'balance' else UserInvestment.STATUS_PROCESSING,
        )
    elif funding_source == 'balance':
        investment.principal += amount
        if investment.status == UserInvestment.STATUS_PROCESSING:
            investment.status = UserInvestment.STATUS_ACTIVE
        investment.save(update_fields=['principal', 'status'])

    destination = (
        f'Internal Balance -> {investment.title}'
        if funding_source == 'balance'
<<<<<<< HEAD
        else ''
=======
        else f'{settings.CORPORATE_ACCOUNT_NAME} • {settings.CORPORATE_BANK_NAME} • {settings.CORPORATE_ACCOUNT_NUMBER}'
>>>>>>> ea32552 (MAIN)
    )
    ref = _new_ref('INV')
    transfer_status = InvestmentTransfer.STATUS_COMPLETE if funding_source == 'balance' else InvestmentTransfer.STATUS_PROCESSING
    transfer = InvestmentTransfer.objects.create(
        user=user,
        investment=investment,
        transfer_type=InvestmentTransfer.TYPE_DEPOSIT,
        amount=amount,
        narration=user.reg_no or user.username,
        destination_account=destination,
        reference=ref,
        status=transfer_status,
        completed_at=timezone.now() if funding_source == 'balance' else None,
    )

    LedgerEntry.objects.create(
        user=user,
        reference=ref,
        entry_type=LedgerEntry.TYPE_INVESTMENT_DEPOSIT,
        currency='NGN',
        amount=amount,
        ngn_equivalent=amount,
        status=LedgerEntry.STATUS_COMPLETE if funding_source == 'balance' else LedgerEntry.STATUS_PROCESSING,
        description=f'Transfer to investment account ({investment.title})',
    )
    return investment, transfer


@transaction.atomic
<<<<<<< HEAD
def initiate_withdrawal_transfer(user, amount: Decimal, investment: UserInvestment | None = None):
=======
def initiate_withdrawal_transfer(user, amount: Decimal, investment: UserInvestment = None):
>>>>>>> ea32552 (MAIN)
    """Request a withdrawal to user's verified bank account (starts as Processing)."""
    _ensure_transactions_unlocked(user)

    if amount <= 0:
        raise ValueError('Withdrawal amount must be greater than zero.')

<<<<<<< HEAD
    sources = list(UserInvestment.objects.select_for_update().filter(user=user).order_by('pk'))
    total_available = sum((inv.principal for inv in sources), Decimal('0.00'))
=======
    total_available = sum(
        (inv.principal for inv in UserInvestment.objects.select_for_update().filter(user=user)),
        Decimal('0.00'),
    )
>>>>>>> ea32552 (MAIN)
    if total_available < amount:
        raise ValueError(f'Insufficient balance. Available investment balance: ₦{total_available:,.2f}.')

    if investment is None:
<<<<<<< HEAD
        investment = next(
            (inv for inv in sources if inv.principal >= amount),
            next((inv for inv in sources if inv.principal > 0), None),
        )

    remaining = amount
    for inv in sources:
        if remaining <= 0:
            break
        if inv.principal <= 0:
            continue
=======
        investment = (
            UserInvestment.objects.select_for_update()
            .filter(user=user, principal__gte=amount)
            .first()
            or UserInvestment.objects.select_for_update().filter(user=user, principal__gt=0).first()
        )

    remaining = amount
    for inv in UserInvestment.objects.select_for_update().filter(user=user, principal__gt=0):
        if remaining <= 0:
            break
>>>>>>> ea32552 (MAIN)
        take = min(inv.principal, remaining)
        inv.principal -= take
        inv.save(update_fields=['principal'])
        remaining -= take

    bank_label = f'{user.bank_name or "Bank"} • {user.account_number or "Pending"}'
    ref = _new_ref('WDR')
    transfer = InvestmentTransfer.objects.create(
        user=user,
        investment=investment,
        transfer_type=InvestmentTransfer.TYPE_WITHDRAWAL,
        amount=amount,
        narration=user.reg_no or user.username,
        destination_account=bank_label,
        reference=ref,
        status=InvestmentTransfer.STATUS_PROCESSING,
    )

    LedgerEntry.objects.create(
        user=user,
        reference=ref,
        entry_type=LedgerEntry.TYPE_WITHDRAWAL,
        currency='NGN',
        amount=amount,
        ngn_equivalent=amount,
        status=LedgerEntry.STATUS_PROCESSING,
        description=f'Withdrawal to {bank_label}',
    )
    return transfer


@transaction.atomic
def complete_investment_transfer(transfer_id: int):
    """Transition an InvestmentTransfer from Processing -> Complete and activate/credit principal."""
<<<<<<< HEAD
    # No select_related here: PostgreSQL cannot lock the nullable side of a join.
    transfer = InvestmentTransfer.objects.select_for_update().get(pk=transfer_id)
    if transfer.status == InvestmentTransfer.STATUS_COMPLETE:
        return transfer
    if transfer.status != InvestmentTransfer.STATUS_PROCESSING:
        raise ValueError('Only a processing transfer can be completed.')

    linked = transfer.investment
    if transfer.transfer_type == InvestmentTransfer.TYPE_DEPOSIT and linked is not None:
        inv = UserInvestment.objects.select_for_update().get(pk=linked.pk)
=======
    transfer = InvestmentTransfer.objects.select_for_update().select_related('investment').get(pk=transfer_id)
    if transfer.status == InvestmentTransfer.STATUS_COMPLETE:
        return transfer

    if transfer.transfer_type == InvestmentTransfer.TYPE_DEPOSIT and transfer.investment_id:
        inv = UserInvestment.objects.select_for_update().get(pk=transfer.investment_id)
>>>>>>> ea32552 (MAIN)
        inv.principal += transfer.amount
        if inv.status == UserInvestment.STATUS_PROCESSING:
            inv.status = UserInvestment.STATUS_ACTIVE
        inv.save(update_fields=['principal', 'status'])

    transfer.status = InvestmentTransfer.STATUS_COMPLETE
    transfer.completed_at = timezone.now()
    transfer.save(update_fields=['status', 'completed_at'])

    LedgerEntry.objects.filter(reference=transfer.reference).update(status=LedgerEntry.STATUS_COMPLETE)
    return transfer
