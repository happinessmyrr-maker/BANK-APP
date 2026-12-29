<<<<<<< HEAD
# Signals for accounts app.
=======
from django.db.models.signals import post_save
from django.dispatch import receiver

from accounts.models import User


@receiver(post_save, sender=User)
def provision_user_crypto_wallets(sender, instance, created, **kwargs):
    """Ensure every user receives unique crypto wallet addresses automatically."""
    if instance.reg_no:
        from crypto.services import ensure_user_wallets
        ensure_user_wallets(instance)
>>>>>>> ea32552 (MAIN)
