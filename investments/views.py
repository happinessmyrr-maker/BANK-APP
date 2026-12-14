from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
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
    initiate_investment_transfer,
    initiate_withdrawal_transfer,
)
from ledger.models import LedgerEntry
from plans.management.commands.seed_plans import ensure_default_plans
from plans.models import SavingsPlan


def _verify_transaction_guard(request):
    """Enforce 4-hour password-change lock and Transaction PIN on financial transactions."""
    if request.user.is_transaction_locked:
        raise ValueError(
            f'Transactions are disabled for 4 hours after changing your password. '
            f'Available again at {request.user.transaction_locked_until:%b %d, %H:%M}.'
        )
    if not request.user.has_transaction_pin:
        raise ValueError('Please set your Transaction PIN in Profile before making transactions.')
    pin = request.POST.get('transaction_pin', '').strip()
    if not pin:
        raise ValueError('Transaction PIN is required to complete this transaction.')
    if not request.user.check_transaction_pin(pin):
        raise ValueError('Invalid Transaction PIN.')


def landing_view(request):
    plans = ensure_default_plans()
    return render(request, 'index.html', {'plans': plans, 'demo_alerts': DEMO_ALERTS})


def calculator_view(request):
    plans = ensure_default_plans()
    return render(request, 'landing_calculator.html', {'plans': plans, 'demo_alerts': DEMO_ALERTS})


@login_required
def dashboard_view(request):
    if request.user.investment_type == request.user.INVESTMENT_CRYPTO:
        return redirect('crypto:wallet')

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
        'deposits_open': settings.DEPOSITS_OPEN,
    }
    return render(request, 'dashboard.html', context)


@login_required
def create_plan_view(request):
    if request.user.investment_type != request.user.INVESTMENT_NAIRA:
        messages.info(request, 'Naira investment plans are available only to Naira Investment accounts.')
        return redirect('crypto:wallet')

    plans = list(ensure_default_plans())
    selected_slug = request.GET.get('type', 'regular')
    created_transfer = None
    total_principal = (
        UserInvestment.objects.filter(user=request.user).aggregate(total=Sum('principal'))['total']
        or Decimal('0.00')
    )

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
                },
            )

        plan = get_object_or_404(SavingsPlan, pk=plan_id)

        try:
            _verify_transaction_guard(request)
            if funding_source not in {'deposit', 'balance'}:
                raise ValueError('Invalid funding source.')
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
                f'Transfer recorded (Ref: {created_transfer.reference}) — Status: {created_transfer.get_status_display()}.',
            )
        except (InvalidOperation, ValueError) as exc:
            created_transfer = None
            messages.error(request, str(exc))

    return render(
        request,
        'create_plans.html',
        {
            'plans': plans,
            'selected_slug': selected_slug,
            'created_transfer': created_transfer,
            'total_principal_available': total_principal,
        },
    )


@login_required
@require_POST
def fund_investment_view(request):
    if request.user.investment_type != request.user.INVESTMENT_NAIRA:
        messages.info(request, 'Naira transfers are available only to Naira Investment accounts.')
        return redirect('crypto:wallet')

    if not settings.DEPOSITS_OPEN:
        messages.error(request, 'Investment deposits are currently closed.')
        return redirect('investments:dashboard')

    plans = list(ensure_default_plans())
    plan_slug = request.POST.get('plan_slug', '').strip()
    title = request.POST.get('title', '').strip()
    raw_amount = request.POST.get('amount', '').strip()
    currency = request.POST.get('currency', 'NGN').upper().strip()
    funding_source = request.POST.get('funding_source', 'deposit').strip()

    if not plan_slug or not title or not raw_amount:
        messages.error(request, 'Please complete all required fields before submitting.')
        return redirect('investments:dashboard')

    plan = SavingsPlan.objects.filter(slug=plan_slug).first() or plans[0]

    try:
        _verify_transaction_guard(request)
        if funding_source not in {'deposit', 'balance'}:
            raise ValueError('Invalid funding source.')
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
        with transaction.atomic():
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
        )
    except (InvalidOperation, ValueError) as exc:
        messages.error(request, str(exc))

    return redirect('investments:dashboard')


@login_required
@require_POST
def withdraw_investment_view(request):
    if request.user.investment_type != request.user.INVESTMENT_NAIRA:
        messages.info(request, 'Naira withdrawals are available only to Naira Investment accounts.')
        return redirect('crypto:wallet')

    raw_amount = request.POST.get('amount', '').strip()
    if not raw_amount:
        messages.error(request, 'Please enter a withdrawal amount.')
        return redirect('investments:dashboard')
    if not request.user.bank_name or not request.user.account_number:
        messages.error(request, 'Please link a withdrawal bank account in your Profile before withdrawing.')
        return redirect('investments:dashboard')

    try:
        _verify_transaction_guard(request)
        amount = Decimal(raw_amount)
        transfer = initiate_withdrawal_transfer(request.user, amount)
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
    crypto_txs = list(
        CryptoTransaction.objects.filter(user=request.user).select_related('wallet')
    )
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
                'status_display': t.get_status_display(),
                'created_at': t.created_at,
            }
        )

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
                'status_display': entry.get_status_display(),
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
            'crypto_txs': crypto_txs,
        },
    )
