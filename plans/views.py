from decimal import Decimal
<<<<<<< HEAD

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import redirect, render
=======
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render
>>>>>>> ea32552 (MAIN)

from investments.models import UserInvestment
from plans.management.commands.seed_plans import ensure_default_plans


@login_required
def plans_list_view(request):
    plans = ensure_default_plans()
    plan_type = request.GET.get('type', 'all').lower()

    user_investments = UserInvestment.objects.filter(user=request.user)
    active_total = user_investments.aggregate(total=Sum('principal'))['total'] or Decimal('0.00')
    accrued_total = user_investments.aggregate(total=Sum('accrued_interest'))['total'] or Decimal('0.00')

    by_slug = {}
    for inv in user_investments.select_related('plan'):
        by_slug.setdefault(inv.plan.slug, Decimal('0.00'))
        by_slug[inv.plan.slug] += inv.principal

    return render(
        request,
        'savings_plans.html',
        {
            'plans': plans,
            'active_filter': plan_type,
            'active_total': active_total + accrued_total,
            'by_slug': by_slug,
        },
    )
