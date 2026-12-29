from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
<<<<<<< HEAD
from django.http import HttpResponseForbidden, JsonResponse
=======
from django.http import JsonResponse
>>>>>>> ea32552 (MAIN)
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from crypto.models import CryptoTransaction
from crypto.services import (
    ASSET_NETWORK_FEES,
    ensure_user_wallets,
    get_crypto_portfolio_summary,
    initiate_crypto_send,
    record_crypto_receive,
)

<<<<<<< HEAD
def _is_crypto_account(request):
    return request.user.investment_type == request.user.INVESTMENT_CRYPTO

=======
>>>>>>> ea32552 (MAIN)

def _verify_crypto_guard(request):
    if request.user.is_transaction_locked:
        raise ValueError(
            f'Transactions are disabled for 4 hours after changing your password. '
            f'Available again at {request.user.transaction_locked_until:%b %d, %H:%M}.'
        )
    if not request.user.has_transaction_pin:
        raise ValueError('Please set your Transaction PIN in Profile before making crypto transactions.')
    pin = request.POST.get('transaction_pin', '').strip()
    if not pin:
        raise ValueError('Transaction PIN is required.')
    if not request.user.check_transaction_pin(pin):
        raise ValueError('Invalid Transaction PIN.')


@login_required
def crypto_wallet_view(request):
<<<<<<< HEAD
    if not _is_crypto_account(request):
        messages.info(request, 'Crypto wallets are available only to Crypto Investment accounts.')
        return redirect('investments:dashboard')

=======
>>>>>>> ea32552 (MAIN)
    summary = get_crypto_portfolio_summary(request.user)
    recent_crypto = list(
        CryptoTransaction.objects.filter(user=request.user).select_related('wallet')[:10]
    )
    fees_map = {k: str(v) for k, v in ASSET_NETWORK_FEES.items()}
    return render(
        request,
        'crypto_wallet.html',
        {
            'crypto_wallets': summary['wallets'],
            'primary_wallet': summary['primary_wallet'],
            'crypto_total_usd': summary['total_usd'],
            'crypto_total_ngn': summary['total_ngn'],
            'recent_crypto': recent_crypto,
            'fees_map': fees_map,
        },
    )


@login_required
def wallet_addresses_json(request):
<<<<<<< HEAD
    if not _is_crypto_account(request):
        return HttpResponseForbidden('Crypto Investment account required.')

=======
>>>>>>> ea32552 (MAIN)
    wallets = ensure_user_wallets(request.user)
    data = [
        {
            'asset': w.asset,
            'network': w.network,
            'address': w.address,
            'balance': str(w.balance.normalize()),
            'usd_balance': str(w.usd_balance),
            'is_primary': w.is_primary,
        }
        for w in wallets
    ]
    return JsonResponse({'wallets': data})


@login_required
@require_POST
def send_crypto_view(request):
<<<<<<< HEAD
    if not _is_crypto_account(request):
        messages.info(request, 'Crypto transfers are available only to Crypto Investment accounts.')
        return redirect('investments:dashboard')

=======
>>>>>>> ea32552 (MAIN)
    asset = request.POST.get('asset', '').upper().strip()
    recipient = request.POST.get('recipient_address', '').strip()
    note = request.POST.get('note', '').strip()
    raw_amount = request.POST.get('amount', '').strip()

    if not asset or not recipient or not raw_amount:
        messages.error(request, 'Please complete all required fields before sending crypto.')
        return redirect('crypto:wallet')

    try:
        _verify_crypto_guard(request)
        amount = Decimal(raw_amount)
    except (InvalidOperation, ValueError) as exc:
        messages.error(request, str(exc) if isinstance(exc, ValueError) else 'Enter a valid crypto amount to send.')
        return redirect('crypto:wallet')

    try:
        tx = initiate_crypto_send(request.user, asset, recipient, amount, note=note)
        messages.success(
            request,
            f'Crypto send ({tx.amount} {tx.asset}) submitted with status Processing (Ref: {tx.reference}).',
        )
    except ValueError as exc:
        messages.error(request, str(exc))

    return redirect('crypto:wallet')


@login_required
@require_POST
def receive_crypto_view(request):
<<<<<<< HEAD
    if not _is_crypto_account(request):
        messages.info(request, 'Crypto transfers are available only to Crypto Investment accounts.')
        return redirect('investments:dashboard')

=======
>>>>>>> ea32552 (MAIN)
    asset = request.POST.get('asset', '').upper().strip()
    sender_address = request.POST.get('sender_address', '').strip()
    note = request.POST.get('note', '').strip()
    raw_amount = request.POST.get('amount', '').strip()

    if not asset or not raw_amount:
        messages.error(request, 'Please complete all required deposit fields.')
        return redirect('crypto:wallet')

    try:
        if request.user.is_transaction_locked:
            raise ValueError(
                f'Transactions are disabled for 4 hours after changing your password. '
                f'Available again at {request.user.transaction_locked_until:%b %d, %H:%M}.'
            )
        amount = Decimal(raw_amount)
    except (InvalidOperation, ValueError) as exc:
        messages.error(request, str(exc) if isinstance(exc, ValueError) else 'Enter a valid incoming crypto amount.')
        return redirect('crypto:wallet')

    try:
        tx = record_crypto_receive(request.user, asset, amount, sender_address=sender_address, note=note)
        messages.success(
            request,
            f'Incoming {tx.amount} {tx.asset} deposit to your unique address is Processing (Ref: {tx.reference}).',
        )
    except ValueError as exc:
        messages.error(request, str(exc))

    return redirect('crypto:wallet')
