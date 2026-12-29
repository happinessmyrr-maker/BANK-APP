from django.urls import path

from accounts import views

app_name = 'accounts'

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('confirm-email/', views.confirm_email_view, name='confirm_email'),
    path('confirm-email/<str:token>/', views.confirm_email_token_view, name='confirm_email_token'),
    path('login/', views.login_view, name='login'),
<<<<<<< HEAD
    path('google/login/', views.google_login_view, name='google_login'),
    path('google/callback/', views.google_callback_view, name='google_callback'),
    path('password-reset/', views.password_reset_request_view, name='password_reset_request'),
    path('password-reset/<str:token>/', views.password_reset_confirm_view, name='password_reset_confirm'),
=======
>>>>>>> ea32552 (MAIN)
    path('verify-2fa/', views.verify_2fa_view, name='verify_2fa'),
    path('logout/', views.logout_view, name='logout'),
    path('ping/', views.ping_view, name='ping'),
    path('kyc/', views.kyc_view, name='kyc'),
    path('kyc/doc/<int:user_id>/<str:doc_field>/', views.kyc_document_view, name='kyc_document'),
    path('profile/', views.profile_view, name='profile'),
<<<<<<< HEAD
    path('support-chat/', views.support_chat_view, name='support_chat'),
    path('support-chat/updates/', views.support_chat_updates_view, name='support_chat_updates'),
    path('security-state/', views.security_state_view, name='security_state'),
    path('biometric-unlock/', views.biometric_unlock_view, name='biometric_unlock'),
=======
    path('security-state/', views.security_state_view, name='security_state'),
    path('biometric-unlock/', views.biometric_unlock_view, name='biometric_unlock'),
    path('support-chat/', views.support_chat_view, name='support_chat'),
>>>>>>> ea32552 (MAIN)
]
