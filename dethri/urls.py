"""Root URL configuration for DeThri."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('investments.urls')),
    path('accounts/', include('accounts.urls')),
    path('plans/', include('plans.urls')),
<<<<<<< HEAD
=======
    path('crypto/', include('crypto.urls')),
    path('payments/', include('payments.urls')),
>>>>>>> ea32552 (MAIN)
    path('manage/', include('payouts.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
