from django.db.models.signals import post_save
from django.dispatch import receiver

from accounts.models import User


@receiver(post_save, sender=User)
def provision_user_crypto_wallets(sender, instance, created, **kwargs):
    """Provision deposit wallets only for users who chose crypto investing."""
    if instance.reg_no and instance.investment_type == User.INVESTMENT_CRYPTO:
        from crypto.services import ensure_user_wallets
        ensure_user_wallets(instance)
