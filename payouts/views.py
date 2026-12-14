from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Max, Q, Sum
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import KYCProfile, SupportMessage, User
from crypto.models import CryptoTransaction, CryptoWallet
from crypto.services import complete_crypto_transaction
from investments.models import InvestmentTransfer, UserInvestment
from investments.services import complete_investment_transfer


@login_required
def admin_operations_view(request):
    if not request.user.is_operations_staff:
        return HttpResponseForbidden('Staff access required.')

    if request.method == 'POST':
        action = request.POST.get('action')
        target_id = request.POST.get('target_id')

        if action == 'approve_kyc':
            kyc = get_object_or_404(KYCProfile, pk=target_id)
            kyc.user.kyc_status = User.KYC_VERIFIED
            kyc.user.save(update_fields=['kyc_status'])
            kyc.reviewed_by = request.user
            kyc.reviewed_at = timezone.now()
            kyc.save(update_fields=['reviewed_by', 'reviewed_at'])
            messages.success(request, f'KYC approved for {kyc.user.reg_no}.')

        elif action == 'reject_kyc':
            kyc = get_object_or_404(KYCProfile, pk=target_id)
            kyc.user.kyc_status = User.KYC_REJECTED
            kyc.user.save(update_fields=['kyc_status'])
            kyc.reviewed_by = request.user
            kyc.reviewed_at = timezone.now()
            kyc.save(update_fields=['reviewed_by', 'reviewed_at'])
            messages.warning(request, f'KYC rejected for {kyc.user.reg_no}.')

        elif action == 'complete_transfer':
            transfer = get_object_or_404(InvestmentTransfer, pk=target_id)
            transfer = complete_investment_transfer(transfer.pk)
            messages.success(request, f'Investment transfer {transfer.reference} marked Complete.')

        elif action == 'complete_crypto':
            tx = complete_crypto_transaction(int(target_id))
            messages.success(request, f'Crypto transaction {tx.reference} marked Complete.')

        elif action == 'reply_support_chat':
            chat_user = get_object_or_404(User, pk=target_id)
            reply_text = request.POST.get('reply_message', '').strip()
            if not reply_text:
                messages.error(request, 'Please enter a reply message before sending.')
            else:
                SupportMessage.objects.create(
                    user=chat_user,
                    sender_type=SupportMessage.SENDER_ADMIN,
                    sender_admin=request.user,
                    message=reply_text,
                    is_read_by_admin=True,
                )
                SupportMessage.objects.filter(
                    user=chat_user,
                    sender_type=SupportMessage.SENDER_USER,
                    is_read_by_admin=False,
                ).update(is_read_by_admin=True)
                messages.success(request, f'Reply sent to {chat_user.reg_no}.')
            return redirect(f"{request.path}?queue=chats&chat_user={chat_user.pk}")

        return redirect('payouts:manage')

    pending_kycs = KYCProfile.objects.filter(
        user__kyc_status__in=[User.KYC_PENDING, User.KYC_UNDER_REVIEW]
    ).select_related('user')

    pending_deposits = InvestmentTransfer.objects.filter(
        transfer_type=InvestmentTransfer.TYPE_DEPOSIT,
        status=InvestmentTransfer.STATUS_PROCESSING,
    ).select_related('user', 'investment')

    pending_withdrawals = InvestmentTransfer.objects.filter(
        transfer_type=InvestmentTransfer.TYPE_WITHDRAWAL,
        status=InvestmentTransfer.STATUS_PROCESSING,
    ).select_related('user', 'investment')

    pending_crypto = CryptoTransaction.objects.filter(
        status=CryptoTransaction.STATUS_PROCESSING
    ).select_related('user', 'wallet')

    users = User.objects.prefetch_related('crypto_wallets', 'investments').order_by('-date_joined')[:50]

    chat_threads = list(
        User.objects.filter(support_messages__isnull=False)
        .annotate(
            last_msg_at=Max('support_messages__created_at'),
            msg_count=Count('support_messages'),
            unread_count=Count(
                'support_messages',
                filter=Q(
                    support_messages__sender_type=SupportMessage.SENDER_USER,
                    support_messages__is_read_by_admin=False,
                ),
            ),
        )
        .order_by('-last_msg_at')
    )
    selected_chat_user_id = request.GET.get('chat_user')
    selected_chat_user = None
    if selected_chat_user_id and selected_chat_user_id.isdigit():
        selected_chat_user = next((u for u in chat_threads if u.pk == int(selected_chat_user_id)), None)
    if selected_chat_user is None and chat_threads:
        selected_chat_user = chat_threads[0]

    selected_chat_messages = []
    if selected_chat_user:
        selected_chat_messages = list(
            SupportMessage.objects.filter(user=selected_chat_user).order_by('created_at', 'id')
        )
        if request.GET.get('queue') == 'chats':
            SupportMessage.objects.filter(
                user=selected_chat_user,
                sender_type=SupportMessage.SENDER_USER,
                is_read_by_admin=False,
            ).update(is_read_by_admin=True)

    total_users = User.objects.count()
    total_savings = UserInvestment.objects.aggregate(total=Sum('principal'))['total'] or Decimal('0.00')
    total_crypto_usd = sum(
        (w.usd_balance for w in CryptoWallet.objects.all()),
        Decimal('0.00'),
    )
    unread_chat_count = SupportMessage.objects.filter(
        sender_type=SupportMessage.SENDER_USER,
        is_read_by_admin=False,
    ).count()

    active_queue = request.GET.get('queue', 'payments')
    if active_queue not in {'payments', 'crypto', 'kyc', 'withdrawals', 'users', 'chats'}:
        active_queue = 'payments'

    context = {
        'pending_kycs': pending_kycs,
        'pending_deposits': pending_deposits,
        'pending_withdrawals': pending_withdrawals,
        'pending_crypto': pending_crypto,
        'users': users,
        'chat_threads': chat_threads,
        'selected_chat_user': selected_chat_user,
        'selected_chat_messages': selected_chat_messages,
        'unread_chat_count': unread_chat_count,
        'active_queue': active_queue,
        'total_users': total_users,
        'total_savings': total_savings,
        'total_crypto_usd': total_crypto_usd,
        'pending_kyc_count': pending_kycs.count(),
        'pending_deposit_count': pending_deposits.count(),
        'pending_withdrawal_count': pending_withdrawals.count(),
        'pending_crypto_count': pending_crypto.count(),
    }
    return render(request, 'admin_panel.html', context)
