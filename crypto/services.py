import hashlib
<<<<<<< HEAD
import uuid
from decimal import Decimal

=======
import hmac
import uuid
from decimal import Decimal

from django.conf import settings
>>>>>>> ea32552 (MAIN)
from django.db import transaction
from django.utils import timezone

from crypto.models import ASSET_USD_PRICES, CryptoTransaction, CryptoWallet, NGN_PER_USD

<<<<<<< HEAD
DEFAULT_WALLET_SPECS = [
    (CryptoWallet.ASSET_USDT, CryptoWallet.NETWORK_TON, True),
    (CryptoWallet.ASSET_BTC, CryptoWallet.NETWORK_BITCOIN, False),
]

DEPOSIT_ADDRESSES = {
    CryptoWallet.ASSET_BTC: 'bc1qt8rzs2p0jyk63wqc4wx76e6k4kxpp3gqvf5wh6',
    CryptoWallet.ASSET_USDT: 'UQAsTXzOq3LnLLw1o0WRQ-xUdzDu0QiM5uC9sjx_ggDib-ZB',
}
=======
BASE58_ALPHABET = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
BECH32_ALPHABET = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'

DEFAULT_WALLET_SPECS = [
    (CryptoWallet.ASSET_USDT, CryptoWallet.NETWORK_TRC20, True),
    (CryptoWallet.ASSET_BTC, CryptoWallet.NETWORK_BITCOIN, False),
    (CryptoWallet.ASSET_ETH, CryptoWallet.NETWORK_ETHEREUM, False),
    (CryptoWallet.ASSET_SOL, CryptoWallet.NETWORK_SOLANA, False),
]
>>>>>>> ea32552 (MAIN)

ASSET_NETWORK_FEES = {
    CryptoWallet.ASSET_USDT: Decimal('1.00'),
    CryptoWallet.ASSET_BTC: Decimal('0.00015'),
<<<<<<< HEAD
}


def ensure_user_wallets(user):
    """Create supported shared deposit wallets for a crypto account."""
    if (
        not user
        or not user.pk
        or user.investment_type != user.INVESTMENT_CRYPTO
    ):
        return CryptoWallet.objects.none()

    supported_wallets = []
    for asset, network, is_primary in DEFAULT_WALLET_SPECS:
        wallet, _ = CryptoWallet.objects.get_or_create(
            user=user,
            asset=asset,
            network=network,
            defaults={
                'address': DEPOSIT_ADDRESSES[asset],
                'balance': Decimal('0'),
                'is_primary': is_primary,
            },
        )
        if wallet.address != DEPOSIT_ADDRESSES[asset] or wallet.is_primary != is_primary:
            wallet.address = DEPOSIT_ADDRESSES[asset]
            wallet.is_primary = is_primary
            wallet.save(update_fields=['address', 'is_primary'])
        supported_wallets.append(wallet)

    return user.crypto_wallets.filter(pk__in=[wallet.pk for wallet in supported_wallets])


def _supported_wallet_for_user(user, asset, lock=False):
    if user.investment_type != user.INVESTMENT_CRYPTO:
        raise ValueError('Crypto wallets are available only to Crypto Investment accounts.')
    wallet_spec = next((spec for spec in DEFAULT_WALLET_SPECS if spec[0] == asset), None)
    if not wallet_spec:
        raise ValueError('Unsupported crypto asset.')
    wallets = CryptoWallet.objects
    if lock:
        wallets = wallets.select_for_update()
    return wallets.get(user=user, asset=asset, network=wallet_spec[1])
=======
    CryptoWallet.ASSET_ETH: Decimal('0.0012'),
    CryptoWallet.ASSET_SOL: Decimal('0.002'),
}


def _digest_bytes(seed: str) -> bytes:
    key = (settings.SECRET_KEY or 'dethri-wallet-key').encode('utf-8')
    return hmac.new(key, seed.encode('utf-8'), hashlib.sha256).digest()


def _encode_alphabet(raw: bytes, alphabet: str, length: int) -> str:
    num = int.from_bytes(raw, 'big')
    chars = []
    base = len(alphabet)
    while len(chars) < length:
        num, rem = divmod(num, base)
        chars.append(alphabet[rem])
        if num == 0:
            num = int.from_bytes(hashlib.sha256(raw + bytes([len(chars)])).digest(), 'big')
    return ''.join(chars[:length])


def generate_unique_address(user, asset: str, network: str) -> str:
    """Deterministically derive a unique, chain-formatted custodial wallet address per user."""
    attempt = 0
    while True:
        seed = f'{user.pk}:{user.reg_no}:{asset}:{network}:{attempt}'
        digest = _digest_bytes(seed)
        if network == CryptoWallet.NETWORK_ETHEREUM:
            candidate = '0x' + digest[:20].hex()
        elif network == CryptoWallet.NETWORK_TRC20:
            candidate = 'T' + _encode_alphabet(digest, BASE58_ALPHABET, 33)
        elif network == CryptoWallet.NETWORK_BITCOIN:
            candidate = 'bc1q' + _encode_alphabet(digest, BECH32_ALPHABET, 38)
        elif network == CryptoWallet.NETWORK_SOLANA:
            candidate = _encode_alphabet(digest, BASE58_ALPHABET, 44)
        else:
            candidate = '0x' + digest[:20].hex()

        if not CryptoWallet.objects.filter(address=candidate).exists():
            return candidate
        attempt += 1


def ensure_user_wallets(user):
    """Create unique multi-asset wallet addresses for a user if missing and return all wallets."""
    if not user or not user.pk:
        return CryptoWallet.objects.none()

    for asset, network, is_primary in DEFAULT_WALLET_SPECS:
        if not CryptoWallet.objects.filter(user=user, asset=asset, network=network).exists():
            address = generate_unique_address(user, asset, network)
            CryptoWallet.objects.create(
                user=user,
                asset=asset,
                network=network,
                address=address,
                balance=Decimal('0'),
                is_primary=is_primary,
            )
    return user.crypto_wallets.all()
>>>>>>> ea32552 (MAIN)


def get_crypto_portfolio_summary(user):
    wallets = list(ensure_user_wallets(user))
    total_usd = sum((w.usd_balance for w in wallets), Decimal('0.00'))
    total_ngn = (total_usd * NGN_PER_USD).quantize(Decimal('0.01'))
    primary_wallet = next((w for w in wallets if w.is_primary), wallets[0] if wallets else None)
    return {
        'wallets': wallets,
        'primary_wallet': primary_wallet,
        'total_usd': total_usd.quantize(Decimal('0.01')),
        'total_ngn': total_ngn,
    }


def _new_tx_hash(asset: str) -> str:
    raw = hashlib.sha256(f'{asset}:{uuid.uuid4()}'.encode('utf-8')).hexdigest()
    return f'0x{raw}'


def _new_reference(prefix: str) -> str:
    return f'{prefix}-{uuid.uuid4().hex[:10].upper()}'


def _ensure_crypto_unlocked(user):
    if getattr(user, 'is_transaction_locked', False):
        unlock_at = timezone.localtime(user.transaction_locked_until).strftime('%b %d, %Y %H:%M')
        raise ValueError(
            f'Transactions are disabled for 4 hours after changing your password. Try again after {unlock_at}.'
        )


@transaction.atomic
def initiate_crypto_send(user, asset: str, recipient_address: str, amount: Decimal, note: str = ''):
    """Send crypto from user's custodial wallet; records transaction with Processing status."""
    from ledger.models import LedgerEntry

    _ensure_crypto_unlocked(user)
    ensure_user_wallets(user)
<<<<<<< HEAD
    wallet = _supported_wallet_for_user(user, asset, lock=True)
=======
    wallet = CryptoWallet.objects.select_for_update().get(user=user, asset=asset)
>>>>>>> ea32552 (MAIN)
    fee = ASSET_NETWORK_FEES.get(asset, Decimal('0'))
    total_debit = amount + fee

    if amount <= 0:
        raise ValueError('Send amount must be greater than zero.')
    if not recipient_address.strip():
        raise ValueError('Recipient wallet address is required.')
    if wallet.balance < total_debit:
        raise ValueError(
            f'Insufficient balance. Available {asset}: {wallet.balance.normalize()}, need {total_debit.normalize()} {asset} (including {fee} {asset} network fee).'
        )

    wallet.balance -= total_debit
    wallet.save(update_fields=['balance'])

    usd_amount = (amount * ASSET_USD_PRICES.get(asset, Decimal('1.00'))).quantize(Decimal('0.01'))
    tx = CryptoTransaction.objects.create(
        user=user,
        wallet=wallet,
        direction=CryptoTransaction.DIRECTION_SEND,
        asset=asset,
        network=wallet.network,
        amount=amount,
        fee_amount=fee,
        usd_amount=usd_amount,
        counterparty_address=recipient_address.strip(),
        tx_hash=_new_tx_hash(asset),
        reference=_new_reference('CSND'),
        status=CryptoTransaction.STATUS_PROCESSING,
        note=note.strip(),
    )

    LedgerEntry.objects.create(
        user=user,
        reference=tx.reference,
        entry_type=LedgerEntry.TYPE_CRYPTO_SEND,
        currency=asset,
        amount=amount,
        ngn_equivalent=(usd_amount * NGN_PER_USD).quantize(Decimal('0.01')),
        status=LedgerEntry.STATUS_PROCESSING,
        description=f'Send {amount} {asset} ({wallet.network}) to {tx.short_counterparty}',
    )
    return tx


@transaction.atomic
def record_crypto_receive(user, asset: str, amount: Decimal, sender_address: str = '', note: str = ''):
    """Record an incoming crypto deposit to user's unique wallet address (starts as Processing)."""
    from ledger.models import LedgerEntry

    _ensure_crypto_unlocked(user)
    ensure_user_wallets(user)
<<<<<<< HEAD
    wallet = _supported_wallet_for_user(user, asset, lock=True)
=======
    wallet = CryptoWallet.objects.select_for_update().get(user=user, asset=asset)
>>>>>>> ea32552 (MAIN)

    if amount <= 0:
        raise ValueError('Receive amount must be greater than zero.')

    usd_amount = (amount * ASSET_USD_PRICES.get(asset, Decimal('1.00'))).quantize(Decimal('0.01'))
    counterparty = sender_address.strip() or f'External {wallet.network} Sender'

    tx = CryptoTransaction.objects.create(
        user=user,
        wallet=wallet,
        direction=CryptoTransaction.DIRECTION_RECEIVE,
        asset=asset,
        network=wallet.network,
        amount=amount,
        fee_amount=Decimal('0'),
        usd_amount=usd_amount,
        counterparty_address=counterparty,
        tx_hash=_new_tx_hash(asset),
        reference=_new_reference('CRCV'),
        status=CryptoTransaction.STATUS_PROCESSING,
        note=note.strip(),
    )

    LedgerEntry.objects.create(
        user=user,
        reference=tx.reference,
        entry_type=LedgerEntry.TYPE_CRYPTO_RECEIVE,
        currency=asset,
        amount=amount,
        ngn_equivalent=(usd_amount * NGN_PER_USD).quantize(Decimal('0.01')),
        status=LedgerEntry.STATUS_PROCESSING,
        description=f'Receive {amount} {asset} ({wallet.network}) to {wallet.short_address}',
    )
    return tx


@transaction.atomic
def complete_crypto_transaction(tx_id: int):
    """Confirm a Processing crypto transaction as Complete and credit wallet on Receive."""
    from ledger.models import LedgerEntry

    tx = CryptoTransaction.objects.select_for_update().select_related('wallet').get(pk=tx_id)
    if tx.status == CryptoTransaction.STATUS_COMPLETE:
        return tx

    if tx.direction == CryptoTransaction.DIRECTION_RECEIVE:
        wallet = CryptoWallet.objects.select_for_update().get(pk=tx.wallet_id)
        wallet.balance += tx.amount
        wallet.save(update_fields=['balance'])

    tx.status = CryptoTransaction.STATUS_COMPLETE
    tx.completed_at = timezone.now()
    tx.save(update_fields=['status', 'completed_at'])

    LedgerEntry.objects.filter(reference=tx.reference).update(status=LedgerEntry.STATUS_COMPLETE)
    return tx
