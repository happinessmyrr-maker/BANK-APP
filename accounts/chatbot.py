"""Project-grounded support chatbot for DeThri user inquiries."""

<<<<<<< HEAD
from decimal import Decimal

from django.conf import settings

=======
from decimal import Decimal, ROUND_CEILING

from django.conf import settings

from crypto.models import ASSET_USD_PRICES, NGN_PER_USD
from crypto.services import ASSET_NETWORK_FEES
>>>>>>> ea32552 (MAIN)
from plans.management.commands.seed_plans import ensure_default_plans


def generate_bot_reply(user, question: str) -> str:
    """Answer user inquiries using live DeThri project rules, rates, and account details."""
    q = (question or '').strip().lower()
    plans = list(ensure_default_plans())
    min_ngn = Decimal(str(getattr(settings, 'MIN_INVEST_NGN', 5000)))
<<<<<<< HEAD

    if any(k in q for k in ('plan', 'rate', 'interest', 'return', 'roi', 'savings', 'ajo', 'locked', 'fixed', 'target', 'regular')):
        lines = ['Here are our active DeThri savings plans:']
        for p in plans:
            p_min = max(min_ngn, p.min_amount)
            lines.append(
                f'• {p.name}: {p.rate_display} | Default {p.default_days} days | Min ₦{p_min:,.0f} — {p.tagline}'
            )
        return '\n'.join(lines)

    if any(k in q for k in ('min', 'minimum', '5000', 'how much', 'start')):
        return (
            f'The minimum savings amount on DeThri is ₦{min_ngn:,.2f}. '
            f'Some plans like Locked (₦10,000) and Fixed (₦50,000) have higher minimums.'
        )

    if any(k in q for k in ('fund', 'deposit', 'bank', 'transfer', 'account number', 'pay')):
        return (
            'To fund your investment, choose a plan and select a deposit. '
            'Bank transfer details are currently unavailable. Contact support for current funding instructions.'
=======
    min_usd = (min_ngn / NGN_PER_USD).quantize(Decimal('0.01'), rounding=ROUND_CEILING)

    if any(k in q for k in ('plan', 'rate', 'interest', 'return', 'roi', 'savings', 'ajo', 'locked', 'fixed', 'target', 'regular')):
        lines = ['Here are our active DeThri investment & savings plans:']
        for p in plans:
            p_min = max(min_ngn, p.min_amount)
            p_usd = (p_min / NGN_PER_USD).quantize(Decimal('0.01'), rounding=ROUND_CEILING)
            lines.append(
                f'• {p.name}: {p.rate_display} | Default {p.default_days} days | Min ₦{p_min:,.0f} (${p_usd}) — {p.tagline}'
            )
        return '\n'.join(lines)

    if any(k in q for k in ('min', 'minimum', '5000', 'dollar', 'usd', 'how much', 'start')):
        return (
            f'The minimum investment on DeThri is ₦{min_ngn:,.2f} (or its USD equivalent of ${min_usd} at ₦{NGN_PER_USD:,.2f}/$1). '
            f'Some plans like Locked (₦10,000) and Fixed (₦50,000) have higher minimums.'
        )

    if any(k in q for k in ('crypto', 'wallet', 'usdt', 'btc', 'eth', 'sol', 'address', 'fee', 'network', 'send', 'receive')):
        assets_info = ', '.join(
            f'{asset} (${price:,.2f}, fee {ASSET_NETWORK_FEES.get(asset, Decimal("0"))} {asset})'
            for asset, price in ASSET_USD_PRICES.items()
        )
        return (
            f'DeThri gives every user unique custodial wallets on the Crypto page (before Plans in the menu): {assets_info}. '
            f'Exchange rate reference: ₦{NGN_PER_USD:,.2f}/USD. You can toggle wallet address visibility and send/receive with your Transaction PIN.'
        )

    if any(k in q for k in ('fund', 'deposit', 'bank', 'transfer', 'account number', 'pay')):
        return (
            f'To fund your Naira investment account, transfer to:\n'
            f'• Account Name: {settings.CORPORATE_ACCOUNT_NAME}\n'
            f'• Bank: {settings.CORPORATE_BANK_NAME}\n'
            f'• Account Number: {settings.CORPORATE_ACCOUNT_NUMBER}\n'
            f'• Required Narration: {user.reg_no}\n'
            f'Deposits start in Processing status until confirmed Complete.'
>>>>>>> ea32552 (MAIN)
        )

    if any(k in q for k in ('withdraw', 'payout', 'cashout', 'cash out')):
        bank_info = f'{user.bank_name} ({user.account_number})' if user.bank_name and user.account_number else 'not yet linked'
        return (
            f'Withdrawals are sent to your linked bank account (currently {bank_info}) and require your Transaction PIN. '
            f'You cannot withdraw more than your available balance, and transactions are blocked for 4 hours after any password change.'
        )

    if any(k in q for k in ('kyc', 'verify', 'verification', 'id', 'selfie', 'passport', 'name')):
        return (
            f'Your KYC status is currently "{user.get_kyc_status_display()}". '
            f'KYC requires completing all fields: Government ID type & number, ID document upload, live/uploaded Selfie with ID, and Proof of Address. '
            f'Note: Your registered Full Name and Passport photo are locked after registration and cannot be edited.'
        )

    if any(k in q for k in ('password', '4 hour', '4-hour', 'lock', 'pin', '2fa', 'two factor', 'fingerprint', 'biometric', 'security', 'email')):
        lock_note = (
            'Your account currently has an active 4-hour transaction lock following a password change.'
            if user.is_transaction_locked
            else 'Changing your password locks all transactions for 4 hours for security.'
        )
        return (
            f'DeThri security features include: Email confirmation for signup and detail changes, 2-Factor Authentication (Email OTP or Authenticator TOTP), '
            f'4–6 digit Transaction PIN for transfers/withdrawals, and Fingerprint/Biometric app lock. {lock_note}'
        )

    if any(k in q for k in ('camera', 'contact', 'permission')):
        return (
            'You can grant Camera permission (for live KYC selfie/ID capture) and Contacts access permission from your Profile Security & Permissions section or during KYC.'
        )

    return (
        f'Hello {user.full_name or user.username} ({user.reg_no})! I am the DeThri Assistant (Dethri Technology 2026). '
        f'You can ask me about:\n'
<<<<<<< HEAD
        f'• Savings plans & interest rates (8%–20% p.a., min ₦{min_ngn:,.0f})\n'
        f'• Funding bank details & withdrawals\n'
=======
        f'• Investment plans & interest rates (8%–20% p.a., min ₦{min_ngn:,.0f} / ${min_usd})\n'
        f'• Funding bank details & withdrawals\n'
        f'• Crypto wallets (USDT, BTC, ETH, SOL), fees & addresses\n'
>>>>>>> ea32552 (MAIN)
        f'• KYC verification, Transaction PIN, 2FA, Fingerprint lock & 4-hour password lock\n\n'
        f'An admin can also view this chat and reply directly to you here.'
    )
