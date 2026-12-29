<<<<<<< HEAD
from decimal import ROUND_UP, Decimal, InvalidOperation
from typing import Any
=======
from decimal import Decimal, InvalidOperation
>>>>>>> ea32552 (MAIN)

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
<<<<<<< HEAD
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from investments.models import InvestmentTransfer, UserInvestment
from investments.services import (
    MIN_INVEST_NGN,
=======
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from crypto.models import CryptoTransaction, NGN_PER_USD
from crypto.services import get_crypto_portfolio_summary
from dethri.demo_alerts import DEMO_ALERTS
from investments.models import InvestmentTransfer, UserInvestment
from investments.services import (
    MIN_INVEST_NGN,
    MIN_INVEST_USD,
>>>>>>> ea32552 (MAIN)
    initiate_investment_transfer,
    initiate_withdrawal_transfer,
)
from ledger.models import LedgerEntry
from plans.management.commands.seed_plans import ensure_default_plans
from plans.models import SavingsPlan

<<<<<<< HEAD
NGN_PER_USD = Decimal(str(getattr(settings, 'NGN_PER_USD', '1500')))
# Round up so the USD minimum never converts to less than the Naira minimum.
MIN_INVEST_USD = (MIN_INVEST_NGN / NGN_PER_USD).quantize(Decimal('0.01'), rounding=ROUND_UP)

=======
>>>>>>> ea32552 (MAIN)

def _verify_transaction_guard(request):
    """Enforce 4-hour password-change lock and Transaction PIN on financial transactions."""
    if request.user.is_transaction_locked:
<<<<<<< HEAD
        locked_until = request.user.transaction_locked_until
        if timezone.is_aware(locked_until):
            locked_until = timezone.localtime(locked_until)
        raise ValueError(
            f'Transactions are disabled for 4 hours after changing your password. '
            f'Available again at {locked_until:%b %d, %H:%M}.'
=======
        raise ValueError(
            f'Transactions are disabled for 4 hours after changing your password. '
            f'Available again at {request.user.transaction_locked_until:%b %d, %H:%M}.'
>>>>>>> ea32552 (MAIN)
        )
    if not request.user.has_transaction_pin:
        raise ValueError('Please set your Transaction PIN in Profile before making transactions.')
    pin = request.POST.get('transaction_pin', '').strip()
    if not pin:
        raise ValueError('Transaction PIN is required to complete this transaction.')
    if not request.user.check_transaction_pin(pin):
        raise ValueError('Invalid Transaction PIN.')


<<<<<<< HEAD
def _parse_amount(raw_amount):
    """Turn form input into a positive, finite Decimal."""
    try:
        amount = Decimal(raw_amount.replace(',', ''))
    except InvalidOperation:
        raise ValueError('Please enter a valid amount.')
    if not amount.is_finite() or amount <= 0:
        raise ValueError('Please enter an amount greater than zero.')
    return amount


def _to_naira(raw_amount, currency):
    amount = _parse_amount(raw_amount)
    if currency not in {'NGN', 'USD'}:
        raise ValueError('Invalid currency.')
    if currency == 'USD':
        if amount < MIN_INVEST_USD:
            raise ValueError(
                f'Minimum investment is ${MIN_INVEST_USD} USD (equivalent of ₦{MIN_INVEST_NGN:,.2f}).'
            )
        amount = (amount * NGN_PER_USD).quantize(Decimal('0.01'))
    return amount


def _status_display(obj: object) -> str:
    """Call get_status_display(), which Django adds at runtime, so type checkers can't see it."""
    return getattr(obj, 'get_status_display')()


def _total_principal(user):
    return (
        UserInvestment.objects.filter(user=user).aggregate(total=Sum('principal'))['total']
        or Decimal('0.00')
    )


def landing_view(request):
    plans = ensure_default_plans()
    return render(request, 'index.html', {'plans': plans})
=======
def landing_view(request):
    plans = ensure_default_plans()
    return render(request, 'index.html', {'plans': plans, 'demo_alerts': DEMO_ALERTS})
>>>>>>> ea32552 (MAIN)


def calculator_view(request):
    plans = ensure_default_plans()
<<<<<<< HEAD
    return render(request, 'landing_calculator.html', {'plans': plans})
=======
    return render(request, 'landing_calculator.html', {'plans': plans, 'demo_alerts': DEMO_ALERTS})
>>>>>>> ea32552 (MAIN)


@login_required
def dashboard_view(request):
    ensure_default_plans()

    investments = list(
        UserInvestment.objects.filter(user=request.user).select_related('plan')[:6]
    )
    agg = UserInvestment.objects.filter(user=request.user).aggregate(
        total_saved=Sum('principal'),
        total_interest=Sum('accrued_interest'),
    )
    total_saved = agg['total_saved'] or Decimal('0.00')
    total_interest = agg['total_interest'] or Decimal('0.00')
    investment_balance = (total_saved + total_interest).quantize(Decimal('0.01'))

    recent_transfers = list(
        InvestmentTransfer.objects.filter(user=request.user).select_related('investment')[:5]
    )
    processing_deposits = (
        InvestmentTransfer.objects.filter(
            user=request.user,
            transfer_type=InvestmentTransfer.TYPE_DEPOSIT,
            status=InvestmentTransfer.STATUS_PROCESSING,
        ).aggregate(total=Sum('amount'))['total']
        or Decimal('0.00')
    )
    recent_ledger = list(LedgerEntry.objects.filter(user=request.user)[:6])

    context = {
        'investments': investments,
        'total_saved': total_saved,
        'total_interest': total_interest,
        'investment_balance': investment_balance,
        'total_principal_available': total_saved,
        'processing_deposits': processing_deposits,
        'recent_transfers': recent_transfers,
        'recent_ledger': recent_ledger,
<<<<<<< HEAD
=======
        'corporate_bank_name': settings.CORPORATE_BANK_NAME,
        'corporate_account_name': settings.CORPORATE_ACCOUNT_NAME,
        'corporate_account_number': settings.CORPORATE_ACCOUNT_NUMBER,
>>>>>>> ea32552 (MAIN)
        'deposits_open': settings.DEPOSITS_OPEN,
    }
    return render(request, 'dashboard.html', context)


@login_required
def create_plan_view(request):
<<<<<<< HEAD
    if request.user.investment_type != request.user.INVESTMENT_NAIRA:
        messages.info(request, 'Naira investment plans are available only to Naira Investment accounts.')
        return redirect('investments:dashboard')

    plans = list(ensure_default_plans())
    selected_slug = request.GET.get('type', 'regular')
    created_transfer = None
=======
    plans = list(ensure_default_plans())
    selected_slug = request.GET.get('type', 'regular')
    created_transfer = None
    total_principal = (
        UserInvestment.objects.filter(user=request.user).aggregate(total=Sum('principal'))['total']
        or Decimal('0.00')
    )
>>>>>>> ea32552 (MAIN)

    if request.method == 'POST':
        if not settings.DEPOSITS_OPEN:
            messages.error(request, 'Deposits are currently paused pending launch activation.')
            return redirect('investments:create_plan')

        plan_id = request.POST.get('plan_id', '').strip()
        title = request.POST.get('title', '').strip()
        raw_amount = request.POST.get('amount', '').strip()
        currency = request.POST.get('currency', 'NGN').upper().strip()
        funding_source = request.POST.get('funding_source', 'deposit').strip()
        raw_days = request.POST.get('duration_days', '').strip()

<<<<<<< HEAD
        try:
            if not all([plan_id, title, raw_amount, raw_days]):
                raise ValueError('Please complete all required fields before submitting.')

            # Match against the loaded plans so a bad plan_id cannot crash the page.
            plan = next((p for p in plans if str(p.pk) == plan_id), None)
            if plan is None:
                raise ValueError('Please select a valid investment plan.')

            _verify_transaction_guard(request)
            if funding_source not in {'deposit', 'balance'}:
                raise ValueError('Invalid funding source.')
            amount = _to_naira(raw_amount, currency)

            try:
                duration_days = int(raw_days)
            except ValueError:
                raise ValueError('Duration must be a whole number of days.')
            if duration_days < 1:
                raise ValueError('Duration must be at least 1 day.')

            with transaction.atomic():
                _, created_transfer = initiate_investment_transfer(
                    request.user,
                    plan=plan,
                    title=title,
                    amount=amount,
                    duration_days=duration_days,
                    funding_source=funding_source,
                )
            messages.success(
                request,
                f'Transfer recorded (Ref: {created_transfer.reference}) — Status: {_status_display(created_transfer)}.',
            )
        except (InvalidOperation, ValueError) as exc:
            created_transfer = None
=======
        if not plan_id or not title or not raw_amount or not raw_days:
            messages.error(request, 'Please complete all required fields before submitting.')
            return render(
                request,
                'create_plans.html',
                {
                    'plans': plans,
                    'selected_slug': selected_slug,
                    'created_transfer': created_transfer,
                    'total_principal_available': total_principal,
                    'corporate_bank_name': settings.CORPORATE_BANK_NAME,
                    'corporate_account_name': settings.CORPORATE_ACCOUNT_NAME,
                    'corporate_account_number': settings.CORPORATE_ACCOUNT_NUMBER,
                },
            )

        plan = get_object_or_404(SavingsPlan, pk=plan_id)

        try:
            _verify_transaction_guard(request)
            entered_amount = Decimal(raw_amount)
            if currency == 'USD':
                if entered_amount < MIN_INVEST_USD:
                    raise ValueError(
                        f'Minimum investment is ${MIN_INVEST_USD} USD (equivalent of ₦{MIN_INVEST_NGN:,.2f}).'
                    )
                amount = (entered_amount * NGN_PER_USD).quantize(Decimal('0.01'))
            else:
                amount = entered_amount
            duration_days = max(int(raw_days), 1)
            _, created_transfer = initiate_investment_transfer(
                request.user,
                plan=plan,
                title=title,
                amount=amount,
                duration_days=duration_days,
                funding_source=funding_source,
            )
            messages.success(
                request,
                f'Transfer recorded (Ref: {created_transfer.reference}) — Status: {created_transfer.get_status_display()}.',
            )
        except (InvalidOperation, ValueError) as exc:
>>>>>>> ea32552 (MAIN)
            messages.error(request, str(exc))

    return render(
        request,
        'create_plans.html',
        {
            'plans': plans,
            'selected_slug': selected_slug,
            'created_transfer': created_transfer,
<<<<<<< HEAD
            # Calculated after any transfer, so the balance shown is up to date.
            'total_principal_available': _total_principal(request.user),
=======
            'total_principal_available': total_principal,
            'corporate_bank_name': settings.CORPORATE_BANK_NAME,
            'corporate_account_name': settings.CORPORATE_ACCOUNT_NAME,
            'corporate_account_number': settings.CORPORATE_ACCOUNT_NUMBER,
>>>>>>> ea32552 (MAIN)
        },
    )


@login_required
@require_POST
def fund_investment_view(request):
<<<<<<< HEAD
    if request.user.investment_type != request.user.INVESTMENT_NAIRA:
        messages.info(request, 'Naira transfers are available only to Naira Investment accounts.')
        return redirect('investments:dashboard')

=======
>>>>>>> ea32552 (MAIN)
    if not settings.DEPOSITS_OPEN:
        messages.error(request, 'Investment deposits are currently closed.')
        return redirect('investments:dashboard')

<<<<<<< HEAD
    ensure_default_plans()
=======
    plans = list(ensure_default_plans())
>>>>>>> ea32552 (MAIN)
    plan_slug = request.POST.get('plan_slug', '').strip()
    title = request.POST.get('title', '').strip()
    raw_amount = request.POST.get('amount', '').strip()
    currency = request.POST.get('currency', 'NGN').upper().strip()
    funding_source = request.POST.get('funding_source', 'deposit').strip()

    if not plan_slug or not title or not raw_amount:
        messages.error(request, 'Please complete all required fields before submitting.')
        return redirect('investments:dashboard')

<<<<<<< HEAD
    # Never fall back to another plan: the user's money must go where they chose.
    plan = SavingsPlan.objects.filter(slug=plan_slug).first()
    if plan is None:
        messages.error(request, 'Please select a valid investment plan.')
        return redirect('investments:dashboard')

    try:
        _verify_transaction_guard(request)
        if funding_source not in {'deposit', 'balance'}:
            raise ValueError('Invalid funding source.')
        amount = _to_naira(raw_amount, currency)

        investment = UserInvestment.objects.filter(user=request.user, plan=plan).first()
        # Only pass an existing investment; otherwise the service uses its default.
        existing: dict[str, Any] = {'investment': investment} if investment else {}
        with transaction.atomic():
            _, transfer = initiate_investment_transfer(
                request.user,
                plan=plan,
                title=title,
                amount=amount,
                duration_days=plan.default_days,
                funding_source=funding_source,
                **existing,
            )
        messages.success(
            request,
            f'Investment transfer ₦{transfer.amount:,.2f} recorded as {_status_display(transfer)} (Ref: {transfer.reference}).',
=======
    plan = SavingsPlan.objects.filter(slug=plan_slug).first() or plans[0]

    try:
        _verify_transaction_guard(request)
        entered_amount = Decimal(raw_amount)
        if currency == 'USD':
            if entered_amount < MIN_INVEST_USD:
                raise ValueError(
                    f'Minimum investment is ${MIN_INVEST_USD} USD (equivalent of ₦{MIN_INVEST_NGN:,.2f}).'
                )
            amount = (entered_amount * NGN_PER_USD).quantize(Decimal('0.01'))
        else:
            amount = entered_amount

        investment = UserInvestment.objects.filter(user=request.user, plan=plan).first()
        _, transfer = initiate_investment_transfer(
            request.user,
            plan=plan,
            title=title,
            amount=amount,
            duration_days=plan.default_days,
            investment=investment,
            funding_source=funding_source,
        )
        messages.success(
            request,
            f'Investment transfer ₦{transfer.amount:,.2f} recorded as {transfer.get_status_display()} (Ref: {transfer.reference}).',
>>>>>>> ea32552 (MAIN)
        )
    except (InvalidOperation, ValueError) as exc:
        messages.error(request, str(exc))

    return redirect('investments:dashboard')


@login_required
@require_POST
def withdraw_investment_view(request):
<<<<<<< HEAD
    if request.user.investment_type != request.user.INVESTMENT_NAIRA:
        messages.info(request, 'Naira withdrawals are available only to Naira Investment accounts.')
        return redirect('investments:dashboard')

=======
>>>>>>> ea32552 (MAIN)
    raw_amount = request.POST.get('amount', '').strip()
    if not raw_amount:
        messages.error(request, 'Please enter a withdrawal amount.')
        return redirect('investments:dashboard')
    if not request.user.bank_name or not request.user.account_number:
        messages.error(request, 'Please link a withdrawal bank account in your Profile before withdrawing.')
        return redirect('investments:dashboard')

    try:
        _verify_transaction_guard(request)
<<<<<<< HEAD
        amount = _parse_amount(raw_amount)
        with transaction.atomic():
            transfer = initiate_withdrawal_transfer(request.user, amount)
=======
        amount = Decimal(raw_amount)
        transfer = initiate_withdrawal_transfer(request.user, amount)
>>>>>>> ea32552 (MAIN)
        messages.success(
            request,
            f'Withdrawal ₦{transfer.amount:,.2f} queued with status Processing (Ref: {transfer.reference}).',
        )
    except (InvalidOperation, ValueError) as exc:
        messages.error(request, str(exc))
    return redirect('investments:dashboard')


@login_required
def history_view(request):
    transfers = list(
        InvestmentTransfer.objects.filter(user=request.user).select_related('investment')
    )
<<<<<<< HEAD
=======
    crypto_txs = list(
        CryptoTransaction.objects.filter(user=request.user).select_related('wallet')
    )
>>>>>>> ea32552 (MAIN)
    interest_entries = list(
        LedgerEntry.objects.filter(user=request.user, entry_type=LedgerEntry.TYPE_INTEREST)
    )

    unified_items = []
    for t in transfers:
        tx_type = 'deposit' if t.transfer_type == InvestmentTransfer.TYPE_DEPOSIT else 'withdrawal'
        unified_items.append(
            {
                'kind': tx_type,
                'category': 'investment',
                'title': 'Investment Account Transfer' if tx_type == 'deposit' else 'Bank Withdrawal',
                'subtitle': f'{t.investment.title if t.investment else "Investment"} • {t.reference}',
                'amount_display': f'+₦{t.amount:,.2f}' if tx_type == 'deposit' else f'-₦{t.amount:,.2f}',
                'is_credit': tx_type == 'deposit',
                'status': t.status,
<<<<<<< HEAD
                'status_display': _status_display(t),
=======
                'status_display': t.get_status_display(),
>>>>>>> ea32552 (MAIN)
                'created_at': t.created_at,
            }
        )

<<<<<<< HEAD
=======
    for c in crypto_txs:
        kind = 'crypto_receive' if c.direction == CryptoTransaction.DIRECTION_RECEIVE else 'crypto_send'
        amt_str = str(c.amount.normalize())
        unified_items.append(
            {
                'kind': kind,
                'category': 'crypto',
                'title': f'Crypto Receive ({c.asset})' if kind == 'crypto_receive' else f'Crypto Send ({c.asset})',
                'subtitle': f'{c.network} • {c.short_counterparty} • {c.short_tx_hash}',
                'amount_display': f'+{amt_str} {c.asset}' if kind == 'crypto_receive' else f'-{amt_str} {c.asset}',
                'is_credit': kind == 'crypto_receive',
                'status': c.status,
                'status_display': c.get_status_display(),
                'created_at': c.created_at,
            }
        )

>>>>>>> ea32552 (MAIN)
    for entry in interest_entries:
        unified_items.append(
            {
                'kind': 'interest',
                'category': 'investment',
                'title': 'Daily Interest',
                'subtitle': f'{entry.description} • {entry.reference}',
                'amount_display': f'+₦{entry.amount:,.2f}',
                'is_credit': True,
                'status': entry.status,
<<<<<<< HEAD
                'status_display': _status_display(entry),
=======
                'status_display': entry.get_status_display(),
>>>>>>> ea32552 (MAIN)
                'created_at': entry.created_at,
            }
        )

    unified_items.sort(key=lambda item: item['created_at'], reverse=True)

    return render(
        request,
        'transaction_history.html',
        {
            'items': unified_items,
            'transfers': transfers,
<<<<<<< HEAD
=======
            'crypto_txs': crypto_txs,
>>>>>>> ea32552 (MAIN)
        },
    )
