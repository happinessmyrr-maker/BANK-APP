from django.urls import path

from payments import views

app_name = 'payments'

urlpatterns = [
    path('webhook/paystack/', views.paystack_webhook_view, name='paystack_webhook'),
]
