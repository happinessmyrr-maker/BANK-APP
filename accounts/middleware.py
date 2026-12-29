import json
import time

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import reverse


class InactivityLogoutMiddleware:
    """Log out authenticated users after INACTIVITY_TIMEOUT_SECONDS of idle time."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            logout_path = reverse('accounts:logout')
            if request.path != logout_path:
                timeout = getattr(settings, 'INACTIVITY_TIMEOUT_SECONDS', 60)
                now = time.time()
                last_activity = request.session.get('last_activity')

                if last_activity is not None and (now - float(last_activity)) > timeout:
                    logout(request)
                    messages.info(request, f'Signed out after {timeout}s of inactivity.')
                    login_url = f"{reverse('accounts:login')}?reason=inactivity"
                    if request.headers.get('HX-Request') == 'true':
                        return HttpResponse(
                            status=200,
                            headers={'HX-Location': json.dumps({'path': login_url, 'target': 'body'})},
                        )
                    return redirect(login_url)

<<<<<<< HEAD
                if request.path != reverse('accounts:support_chat_updates'):
                    request.session['last_activity'] = now
=======
                request.session['last_activity'] = now
>>>>>>> ea32552 (MAIN)

        return self.get_response(request)
