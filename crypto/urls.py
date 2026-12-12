from django.urls import path

from crypto import views

app_name = 'crypto'

urlpatterns = [
    path('', views.crypto_wallet_view, name='wallet'),
    path('wallets/', views.wallet_addresses_json, name='wallets_json'),
    path('send/', views.send_crypto_view, name='send'),
    path('receive/', views.receive_crypto_view, name='receive'),
]
