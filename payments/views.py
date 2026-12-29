import hashlib
import hmac
import json

from django.conf import settings
from django.http import HttpResponseForbidden, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from investments.models import InvestmentTransfer
from investments.services import complete_investment_transfer


@csrf_exempt
@require_POST
def paystack_webhook_view(request):
    """Verify signed Paystack webhook and complete matching investment transfer."""
    secret = settings.PAYSTACK_SECRET_KEY
    signature = request.headers.get('X-Paystack-Signature', '')
    if secret:
        computed = hmac.new(secret.encode('utf-8'), request.body, hashlib.sha512).hexdigest()
        if not hmac.compare_digest(computed, signature):
            return HttpResponseForbidden('Invalid Paystack signature.')

    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'status': 'invalid_json'}, status=400)

    event = payload.get('event')
    data = payload.get('data') or {}
    reference = data.get('reference', '')

    if event == 'charge.success' and reference:
        transfer = InvestmentTransfer.objects.filter(
            reference=reference,
            transfer_type=InvestmentTransfer.TYPE_DEPOSIT,
        ).first()
        if transfer:
            amount_kobo = int(data.get('amount') or 0)
            if amount_kobo == int(transfer.amount * 100):
                complete_investment_transfer(transfer.pk)
                return JsonResponse({'status': 'complete'})
            return JsonResponse({'status': 'processing_manual_review'})

    return JsonResponse({'status': 'ignored'})
